from . import i18n
from .i18n import tr
from pathlib import Path
from time import monotonic
import random

from PySide6.QtCore import QObject, QTimer, Qt, QRect, QPoint
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QGridLayout,
    QHBoxLayout, QLabel, QPushButton, QTabWidget, QVBoxLayout, QWidget, QProgressBar)

from . import maltese
from .music_audio import APPS, Monitor, Track

NAMES = "헤드폰 꺼내기|양손으로 착용|눈 감고 감상|고개 끄덕|좌우 살랑|꼬리 지휘자|앞발 톡톡|양손 번쩍|통통 점프|헤드폰 고쳐 쓰기|멈칫 갸웃|헤드폰 정리|어깨 들썩|엇박 두 번 톡|좌우 스텝|앞발 교차|한 손 디제잉|박수 짝짝|웨이브|한쪽 귀로 듣기|드럼 솔로|디스코 콕콕|빙글 헤드롤|두 박자 쭉".split("|")
GROUPS = {"잔잔하게": (73,75,76,89,90,93), "리듬 타기": (74,77,83,84,85,86,88),
          "신나게": (78,79,87,91,92,94), "착용과 정리": (71,72,80,81,82)}
RHYTHM = sum(list(GROUPS.values())[:3], ())
COLORS = {"보라": ("#8970c4","#54456f","#d4bfff"), "검정": ("#514d5a","#36343d","#b1abba"),
          "분홍": ("#e083a0","#9a5169","#ffcad7"), "하늘": ("#62b6d2","#365e86","#beedfa")}
DEFAULT = dict(enabled=True, auto=False, sync=True, adaptive=True, notes=True, title=False,
               apps=["spotify","youtube"], color="보라", beats=8, delay=10, bpm=120, off=[])
BASE = Path(__file__).parent / "assets/music"


def settings(raw):
    cfg = DEFAULT.copy()
    for k, default in DEFAULT.items():
        if type(raw.get(k)) is type(default):
            cfg[k] = raw[k]
    for k, choices in (("color",COLORS), ("beats",(4,8,16)), ("delay",(5,10,15,30)), ("bpm",(60,80,100,120,140,160,180))):
        if cfg[k] not in choices:
            cfg[k] = DEFAULT[k]
    if not cfg["enabled"]:
        cfg["auto"] = False
    cfg["apps"] = [k for k in APPS if k in cfg["apps"]]
    cfg["off"] = [i for i in range(71,95) if i in cfg["off"]]
    return cfg


def sheet(n, color, notes, character="moru"):
    directory = maltese.directory(character) / "music" if character in maltese.NAMES else BASE
    image = QImage(str(directory / f"{n}.png"))
    if color != "보라":
        # Replace exact palette entries on a lossless indexed sheet.
        for source, target in zip(COLORS["보라"], COLORS[color]):
            if QColor(source).rgba() in image.colorTable():
                image.setColor(image.colorTable().index(QColor(source).rgba()), QColor(target).rgba())
    pix = QPixmap.fromImage(image)
    if notes and (directory / f"{n}-notes.png").exists():
        from PySide6.QtGui import QPainter
        painter = QPainter(pix)
        painter.drawPixmap(0, 0, QPixmap(str(directory / f"{n}-notes.png")))
        painter.end()
    return pix


def cell(frame):
    return QRect(frame%4*128, frame//4*112, 128,112)


class Music(QObject):
    def __init__(self, owner):
        super().__init__(owner)
        self.c = owner
        self.pet = owner.pet
        self.cfg = settings(owner.cfg["music"])
        self.monitor = None
        self.active = self.manual = self.blocked = False
        self.detected = self.paused = self.track_key = None
        self.n = self.position = 0
        self.last = monotonic()
        self.estimated = False
        self.tempo = self.cfg["bpm"]
        self.queue = []
        self.cache = {}
        self.popup = None
        self.timer = QTimer(self, interval=250, timeout=self.tick)
        self.timer.start()
        owner.app.aboutToQuit.connect(self.close)

    def close(self):
        self.timer.stop()
        if self.monitor:
            self.monitor.close()

    def menu(self, parent):
        menu = parent.addMenu(tr("음악 감상"))
        self.toggle = menu.addAction(tr("음악 모션 사용"))
        self.toggle.setCheckable(True)
        self.toggle.setChecked(self.cfg["enabled"])
        self.toggle.triggered.connect(lambda state:self.apply(dict(self.cfg,enabled=state)))
        self.start_button = menu.addAction(tr("음악 감상 시작"), self.start)
        self.stop_button = menu.addAction(tr("음악 감상 중지"), self.stop)
        menu.addSeparator()
        menu.addAction(tr("음악 모션 보기"), lambda:self.edit(True))
        menu.addAction(tr("음악 감상 설정"), lambda:self.edit())
        menu.aboutToShow.connect(self.buttons)

    def buttons(self):
        self.start_button.setEnabled(self.cfg["enabled"] and not self.active and bool(self.pool()))
        self.stop_button.setEnabled(self.active)

    def apply(self, raw):
        self.cfg = settings(raw)
        self.blocked = False
        self.track_key = self.paused = None
        self.toggle.setChecked(self.cfg["enabled"])
        self.c.cfg["music"] = self.cfg
        self.c.save()
        self.cache.clear()
        self.detected = None
        if not self.cfg["enabled"] or not self.pool() or (not self.manual and not self.cfg["auto"]):
            self.finish()
        elif self.active:
            self.queue.clear()
            self.pick()
            self.paint()
        self.tick()

    def pool(self):
        return [n for n in RHYTHM if n not in self.cfg["off"]]

    def busy(self):
        c,p = self.c,self.pet
        return (not p.isVisible() or p.yard or p.dragged or p.landing_tick is not None or c.furniture_in_use()
                or c.toy_follow.isActive() or c.ball_timer.isActive() or c.icon_trip or c.portal_trip
                or c.tunnel_trip or p.ghost or c.manual_walk or p.stage != "idle" or (p.action and not p.auto_action))

    def start(self, checked=False, *, auto=False):
        if not self.cfg["enabled"] or self.active or not self.pool():
            return
        if self.busy():
            if not auto:
                self.c.tray.showMessage(tr("음악 감상"), tr("모루가 쉬거나 다른 행동을 끝내면 다시 시작해 주세요."))
            return
        self.c.record_pet_activity()
        self.c.random_timer.stop()
        if not self.monitor:
            self.monitor = Monitor()
        self.active = True
        self.manual = not auto
        self.blocked = False
        self.paused = None
        track = self.monitor.track if self.monitor else Track()
        self.track_key = (track.app,track.title,track.artist) if track.playing else None
        self.queue = [71,72]
        self.last = monotonic()
        self.pick()
        self.timer.start(25)
        self.paint()

    def stop(self, checked=False):
        if self.active:
            self.blocked = True
            self.end()

    def end(self):
        self.queue.clear()
        if 82 in self.cfg["off"]:
            self.finish()
        else:
            self.n,self.position = 82,0

    def finish(self):
        if self.popup:
            self.popup.hide()
        if self.monitor:
            self.monitor.request = (tuple(self.cfg["apps"]) if self.cfg["enabled"] and self.cfg["auto"] and self.pool() else (),False)
        if self.active:
            self.active = self.manual = False
            self.n = 0
            self.queue.clear()
            self.pet.music_frame = None
            self.pet.update()
            self.timer.start(250)
            self.c.schedule_random()

    def pick(self, energy=0):
        while self.queue:
            n = self.queue.pop(0)
            if n not in self.cfg["off"]:
                self.n,self.position = n,0
                return
        pool = self.pool()
        if self.cfg["adaptive"] or self.c.focus_until:
            index = 0 if self.c.focus_until or self.tempo<95 else 2 if self.tempo>=135 or energy>.018 else 1
            choices = [n for n in list(GROUPS.values())[index] if n in pool]
            if self.c.focus_until and not choices:
                self.finish()
                return
            pool = choices or pool
        self.n = random.choice([n for n in pool if n!=self.n] or pool)
        self.position = 0

    def paint(self):
        if not self.active:
            return
        if self.n not in self.cache:
            if len(self.cache)>=5:
                self.cache.pop(next(iter(self.cache)))
            self.cache[self.n] = sheet(self.n,self.cfg["color"],self.cfg["notes"],self.pet.character)
        self.pet.music_frame = (self.cache[self.n],cell(int(self.position*8)%32))
        self.pet.update()

    def tick(self):
        now = monotonic()
        dt,self.last = min(.15,now-self.last),now
        cfg = self.cfg
        if not cfg["enabled"] or not self.pool():
            return
        if self.busy():
            if self.monitor:
                self.monitor.request = ((),False)
            self.detected = None
            if self.active:
                self.pet.music_frame = None
                self.pet.update()
                if not self.pet.isVisible() or self.c.furniture_in_use() or self.c.manual_walk:
                    self.finish()
            return
        if cfg["auto"] or self.active:
            if not self.monitor:
                self.monitor = Monitor()
            self.monitor.request = (tuple(cfg["apps"]), cfg["sync"] and self.active and self.n!=82)
        track = self.monitor.track if self.monitor else Track()
        if not track.playing:
            self.detected = None
            self.blocked = False
        elif not self.detected or self.detected[0]!=track.app:
            self.detected = (track.app,now)
        if not self.active:
            if cfg["auto"] and not self.blocked and self.detected and now-self.detected[1]>=5:
                self.start(auto=True)
            return
        if self.popup and self.popup.isVisible() and now >= getattr(self, "refresh_at", 0):
            self.refresh_at = now + .25
            self.refresh_player(track)
        output = self.monitor.output
        bpm,anchor,energy = output.beat.result if output and now-output.last<1 and cfg["sync"] else (0,0,0)
        self.estimated = bool(bpm)
        self.tempo = bpm or cfg["bpm"]
        if self.n!=82:
            if track.playing:
                key = (track.app,track.title,track.artist)
                if self.track_key and key!=self.track_key and 80 not in cfg["off"]:
                    self.queue.clear()
                    self.n,self.position = 80,0
                self.track_key = key
                if self.paused:
                    self.paused = None
                    self.pick(energy)
            elif not self.manual or self.track_key:
                if not self.paused:
                    self.paused = now
                    self.queue.clear()
                    if 81 not in cfg["off"]:
                        self.n,self.position = 81,0
                if now-self.paused>=cfg["delay"]:
                    self.end()
                elif self.n!=81 or self.position>=3.9:
                    self.paint()
                    return
        if not self.active:
            return
        if self.c.focus_until and self.n in RHYTHM and self.n not in GROUPS["잔잔하게"]:
            self.pick()
            if not self.active:
                return
        speed = self.tempo/60 if self.n in RHYTHM else 2
        if bpm and self.n in RHYTHM:
            drift = ((now-anchor)*speed-self.position+.5)%1-.5
            speed *= 1+drift*.6
        self.position += dt*speed
        length = cfg["beats"] if self.n in RHYTHM else 4
        if self.position>=length:
            if self.n==82:
                self.finish()
                return
            if self.n==81:
                self.position = 3.95
            else:
                remainder = self.position-length
                self.pick(energy)
                self.position = remainder
        self.paint()


    def tap(self):
        if not self.active:
            self.pet.play((37,))
            return
        if self.popup and self.popup.isVisible():
            self.popup.hide()
            return
        if not self.popup:
            self.popup = QDialog(self.pet,Qt.Tool | Qt.WindowStaysOnTopHint)
            self.popup.setWindowTitle(tr("모루 · 음악 감상"))
            self.popup.setFixedWidth(300)
            layout = QVBoxLayout(self.popup)
            self.track_label = QLabel()
            self.track_label.setTextFormat(Qt.PlainText)
            self.track_label.setWordWrap(True)
            layout.addWidget(self.track_label)
            self.bar = QProgressBar()
            layout.addWidget(self.bar)
            row = QHBoxLayout()
            layout.addLayout(row)
            self.controls = {}
            for cmd,label in (("previous",tr("이전 곡")),("toggle",tr("재생")),("next",tr("다음 곡"))):
                btn = QPushButton(label)
                self.controls[cmd] = btn
                btn.clicked.connect(lambda _,k=cmd:self.monitor.commands.put((self.monitor.track,k)))
                row.addWidget(btn)
        self.refresh_player(self.monitor.track if self.monitor else Track())
        self.popup.adjustSize()
        pos = self.pet.frameGeometry()
        area = self.pet.screen().availableGeometry()
        self.popup.move(max(area.left(),min(area.right()-300,pos.center().x()-150)),
                        max(area.top(),pos.top()-self.popup.height()-40))
        self.popup.show()

    def refresh_player(self, track):
        summary = (tr("감지") + " " if self.estimated else tr("기본") + " ") + f"{self.tempo} BPM · {tr(NAMES[self.n-71])}"
        if self.cfg["title"] and track.title:
            summary = (track.title+"  "+track.artist)[:90]+"\n"+summary
        elif not track.app:
            summary += "\n" + tr("선택한 앱의 재생 정보가 없어요.")
        problem = track.error or getattr(self.monitor,"audio_error","")
        self.track_label.setText(summary+("\n"+tr(problem) if problem else ""))
        self.bar.setVisible(track.length>0)
        if track.length>0:
            self.bar.setRange(0,max(1,int(track.length)))
            self.bar.setValue(int(max(0,min(track.position,track.length))))
            self.bar.setFormat(f"{int(track.position)//60}:{int(track.position)%60:02} / {int(track.length)//60}:{int(track.length)%60:02}")
        for cmd,btn in self.controls.items():
            btn.setEnabled(cmd in track.controls)
        self.controls["toggle"].setText(tr("일시정지") if track.playing else tr("재생"))

    def edit(self, motions=False, parent=None):
        d = QDialog(parent or self.pet)
        d.setWindowTitle(tr("모루 · 음악 감상 설정"))
        layout = QVBoxLayout(d)
        layout.setSpacing(12)
        cfg = self.cfg
        def check(label, value):
            w = QCheckBox(label)
            w.setChecked(value)
            return w
        enabled = check(tr("음악 모션 사용"), cfg["enabled"])
        enabled.setObjectName("musicEnabled")
        layout.addWidget(enabled)
        tabs = QTabWidget()
        layout.addWidget(tabs)
        page = QWidget()
        tabs.addTab(page,tr("감상 설정"))
        form = QVBoxLayout(page)
        form.setSpacing(12)
        options = {}
        for key,label in (("auto",tr("선택한 앱이 5초간 재생되면 자동 시작")),("sync",tr("스피커 출력으로 박자 추정")),
                          ("adaptive",tr("빠르기와 강도에 맞춰 동작 선택")),("notes",tr("음표 효과")),("title",tr("미니 플레이어에 곡명과 가수 표시"))):
            options[key] = check(label,cfg[key])
            form.addWidget(options[key])
        auto = options["auto"]
        auto.setObjectName("musicAuto")
        auto.toggled.connect(lambda on: enabled.setChecked(True) if on else None)
        enabled.toggled.connect(lambda on: auto.setChecked(False) if not on else None)
        form.addWidget(QLabel(tr("감지할 앱")))
        apps = {}
        grid = QGridLayout()
        form.addLayout(grid)
        for i,(k,label) in enumerate(APPS.items()):
            apps[k] = check(tr(label),k in cfg["apps"])
            grid.addWidget(apps[k],i//2,i%2)
        note = QLabel(tr("브라우저에서 YouTube Music이 별도 앱으로 표시되지 않으면 해당 브라우저를 선택하세요. 일반 영상도 감지될 수 있어요. 박자 분석에는 다른 앱의 소리도 섞일 수 있으며 소리를 저장하거나 전송하지 않아요."))
        note.setWordWrap(True)
        note.setStyleSheet("color:#6c617c; font-size:12px")
        form.addWidget(note)
        fields = {}
        grid = QGridLayout()
        form.addLayout(grid)
        for i,(k,title,items,unit) in enumerate((
                ("color",tr("헤드폰"),COLORS,""),("beats",tr("동작 변경"),(4,8,16),tr("박자")),
                ("delay",tr("정지 후 대기"),(5,10,15,30),tr("초")),("bpm",tr("기본 빠르기"),(60,80,100,120,140,160,180)," BPM"))):
            box = QComboBox()
            for v in items:
                box.addItem(tr(str(v)) + ((" " if i18n.language == "en" else "") + unit if unit == tr("초") else unit), v)
            box.setCurrentIndex(box.findData(cfg[k]))
            fields[k] = box
            grid.addWidget(QLabel(title),i,0)
            grid.addWidget(box,i,1)
        form.addStretch()
        page = QWidget()
        tabs.addTab(page,tr("모션 선택 · 24개"))
        column = QVBoxLayout(page)
        row = QHBoxLayout()
        column.addLayout(row)
        view = QLabel()
        view.setFixedSize(192,168)
        row.addWidget(view)
        side = QVBoxLayout()
        row.addLayout(side)
        name = QLabel()
        side.addWidget(name)
        checks = {}
        for state,label in [(True,tr("모두 켜기")),(False,tr("모두 끄기"))]:
            button = QPushButton(label)
            button.clicked.connect(lambda _,s=state:[w.setChecked(s) for w in checks.values()])
            side.addWidget(button)
        selected = [74,monotonic()]
        def preview(n):
            selected[:] = [n,monotonic()]
        for title,numbers in GROUPS.items():
            grid = QGridLayout()
            column.addLayout(grid)
            heading = QLabel(tr(title))
            heading.setStyleSheet("font-weight:bold;color:#70549b")
            grid.addWidget(heading,0,0,1,3)
            for j,n in enumerate(numbers):
                w = check(tr(NAMES[n-71]), n not in cfg["off"])
                w.setObjectName(f"motion{n}")
                w.clicked.connect(lambda _,v=n:preview(v))
                checks[n] = w
                grid.addWidget(w,1+j//3,j%3)
        column.addWidget(QLabel(tr("체크하면 사용하고, 해제하면 건너뛰어요. 클릭한 동작은 위에서 미리 볼 수 있어요.")))
        status = QLabel()
        layout.addWidget(status)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText(tr("저장"))
        buttons.button(QDialogButtonBox.Cancel).setText(tr("취소"))
        buttons.accepted.connect(d.accept)
        buttons.rejected.connect(d.reject)
        layout.addWidget(buttons)
        last = [None,None]
        def update():
            count = sum(checks[n].isChecked() for n in RHYTHM)
            if not enabled.isChecked():
                status.setText(tr("음악 모션이 꺼져 있어요. 자동 시작을 선택하면 함께 켜져요."))
            elif not count:
                status.setText(tr("리듬 동작을 하나 이상 선택해야 감상을 시작할 수 있어요."))
            elif auto.isChecked() and not any(w.isChecked() for w in apps.values()):
                status.setText(tr("자동 시작할 앱을 선택하세요. 유튜브는 사용 중인 브라우저도 체크하세요."))
            else:
                mode = tr("자동 시작 켜짐") if auto.isChecked() else tr("수동 시작")
                status.setText(f"{mode}   ·   {tr('리듬 동작')} {count} / 19")
            if tabs.currentIndex()!=1:
                return
            n,start = selected
            key = (n,fields["color"].currentData(),options["notes"].isChecked())
            if key!=last[0]:
                last[:] = [key,sheet(*key,character=self.pet.character)]
            name.setText(f"{n}   {tr(NAMES[n-71])}")
            idx = int((monotonic()-start)*fields["bpm"].currentData()*8/60)%32
            view.setPixmap(last[1].copy(cell(idx)).scaled(view.size()))
        tabs.setCurrentIndex(int(motions))
        timer = QTimer(d,interval=50,timeout=update)
        timer.start()
        update()
        d.resize(536,610)
        if d.exec():
            values = {k:w.isChecked() for k,w in options.items()}
            values.update({k:w.currentData() for k,w in fields.items()})
            values.update(enabled=enabled.isChecked(),apps=[k for k,w in apps.items() if w.isChecked()],
                          off=[n for n,w in checks.items() if not w.isChecked()])
            self.apply(values)
        timer.stop()
        d.deleteLater()
