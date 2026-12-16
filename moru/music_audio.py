"""Windows media sessions and local WASAPI output beat estimation."""
from collections import deque
from dataclasses import dataclass
from queue import SimpleQueue
from threading import Event, Thread
from time import monotonic

APPS = {"spotify": "Spotify", "youtube": "YouTube Music", "chrome": "Chrome", "edge": "Edge",
        "other": "기타 음악 플레이어"}


def category(app):
    name = app.lower().replace(" ", "")
    for key in ("spotify", "youtube", "chrome", "edge"):
        if ("youtubemusic" if key == "youtube" else key) in name:
            return key
    return "other"


@dataclass(frozen=True)
class Track:
    app: str = ""
    playing: bool = False
    title: str = ""
    artist: str = ""
    position: float = 0
    length: float = 0
    controls: tuple = ()
    error: str = ""


class Beat:
    """Estimate period from 20 ms spectral flux. Keep envelope values only."""
    def __init__(self):
        import numpy as np
        self.np = np
        self.history = deque(maxlen=400)
        self.window = self.last = None
        self.count = 0
        self.result = (0, 0, 0)

    def feed(self, samples, now):
        np = self.np
        if self.window is None or len(self.window) != len(samples):
            self.window = np.hanning(len(samples))
            self.last = 0
        mag = np.abs(np.fft.rfft(samples * self.window))[:100] / len(samples)
        mag[:5] *= 2
        flux = float(np.maximum(mag - self.last, 0).sum())
        self.last = mag
        self.history.append(flux)
        self.count += 1
        if self.count % 10 or len(self.history) < 120:
            return
        env = np.array(self.history)
        env = np.maximum(0, env - env.mean())
        if env[-60:].max() < .00025:
            self.result = (0, 0, 0)
            return
        corr = np.correlate(env, env, 'full')[len(env)-1:]
        lag = int(np.argmax(corr[17:51])) + 17
        if corr[lag] < .14 * corr[0]:
            self.result = (0, 0, 0)
            return
        phase = np.bincount(np.arange(len(env)) % lag, weights=env[::-1])
        self.result = (round(3000/lag), now - int(phase.argmax())*.02, float(env[-100:].mean()))


class Output:
    def __init__(self):
        self.beat = Beat()
        self.last = 0
        self.stream = None

    def start(self):
        import soundcard as sc
        speaker = sc.default_speaker()
        loop = next(m for m in sc.all_microphones(include_loopback=True)
                    if m.isloopback and m.id == speaker.id)
        stream = loop.recorder(samplerate=48000, channels=min(2,loop.channels), blocksize=960)
        self.reader = stream.__enter__()
        self.stream = stream
        self.device = speaker.id
        self.check = monotonic()+4

    def read(self):
        if monotonic()>self.check:
            import soundcard as sc
            if sc.default_speaker().id != self.device:
                raise RuntimeError("Output changed")
            self.check = monotonic()+4
        samples = self.reader.record(numframes=960).mean(axis=1)
        self.last = monotonic()
        self.beat.feed(samples, self.last)

    def close(self):
        if self.stream:
            self.stream.__exit__(None,None,None)
            self.stream = None


def choose(manager, apps, preferred):
    from winrt.windows.media import MediaPlaybackType
    from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionPlaybackStatus as Status
    candidates = []
    for session in manager.get_sessions():
        app = session.source_app_user_model_id
        key = category(app)
        if key not in apps:
            continue
        info = session.get_playback_info()
        if not info:
            continue
        meta = session.try_get_media_properties_async().get()
        kind = (meta and meta.playback_type) or info.playback_type
        if key == "other" and kind != MediaPlaybackType.MUSIC:
            continue
        active = info.playback_status == Status.PLAYING
        candidates.append(((active, app == preferred), session, info, meta))
    if not candidates:
        return None, Track()
    (active, _), session, info, meta = max(candidates, key=lambda c:c[0])
    ctrl = info.controls
    commands = tuple(name for name, valid in (
        ("previous", ctrl.is_previous_enabled), ("next", ctrl.is_next_enabled),
        ("toggle", ctrl.is_play_pause_toggle_enabled or (ctrl.is_pause_enabled if active else ctrl.is_play_enabled))
    ) if valid)
    tl = session.get_timeline_properties()
    return session, Track(session.source_app_user_model_id, active, meta.title if meta else "",
                          meta.artist if meta else "", tl.position.total_seconds() if tl else 0,
                          tl.end_time.total_seconds() if tl else 0, commands)


class Monitor:
    def __init__(self):
        self.request = ((), False)
        self.track = Track()
        self.output = None
        self.commands = SimpleQueue()
        self.stop = Event()
        self.thread = Thread(target=self.run, daemon=True, name='MoruMusic')
        self.thread.start()

    def close(self):
        self.stop.set()
        self.thread.join(1)

    def run(self):
        manager = session = None
        retry = poll = 0
        error = ""
        runtime = None
        try:
            while not self.stop.wait(0 if self.output else .12):
                apps, sync = self.request
                now = monotonic()
                if self.track.app and category(self.track.app) not in apps:
                    session, self.track, poll = None, Track(), 0
                if not apps:
                    self.track = Track()
                    session = None
                    poll = 0
                try:
                    if apps and now >= poll:
                        poll = now + .75
                        if not manager:
                            if not runtime:
                                # SoundCard expects the first COM initialization on this worker.
                                try:
                                    import soundcard
                                except (ImportError, OSError, RuntimeError):
                                    pass
                                import winrt.runtime as rt
                                rt.init_apartment(rt.MTA)
                                runtime = rt
                            from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager
                            manager = GlobalSystemMediaTransportControlsSessionManager.request_async().get()
                        session, self.track = choose(manager, apps, self.track.app)
                    while not self.commands.empty():
                        target, cmd = self.commands.get()
                        if not session or (target.app,target.title) != (self.track.app,self.track.title) or cmd not in self.track.controls:
                            continue
                        fn = {"previous": session.try_skip_previous_async, "next": session.try_skip_next_async,
                              "toggle": session.try_toggle_play_pause_async}[cmd]
                        if cmd == "toggle" and not session.get_playback_info().controls.is_play_pause_toggle_enabled:
                            fn = session.try_pause_async if self.track.playing else session.try_play_async
                        fn().get()
                        poll = 0
                except Exception:
                    manager = session = None
                    self.track = Track(error="Windows 미디어 연결 재시도 중")
                    poll = now + 3
                listen = sync and self.track.playing and self.request == (apps, sync)
                if self.output and not listen:
                    self.output.close()
                    self.output = None
                if listen and not self.output and now >= retry:
                    output = None
                    try:
                        output = Output()
                        output.start()
                        self.output = output
                        error = ""
                    except Exception:
                        if output:
                            output.close()
                        retry = now + 10
                        error = "출력 감지 실패 · 기본 박자 사용"
                if self.output:
                    try:
                        self.output.read()
                    except Exception:
                        self.output.close()
                        self.output = None
                        retry = now + 2
                        error = "출력 재연결 중"
                self.audio_error = error if listen else ""
        finally:
            if self.output:
                self.output.close()
            if runtime:
                runtime.uninit_apartment()
