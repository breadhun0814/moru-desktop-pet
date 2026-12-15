"""Connect to the separately packaged Windows notification listener."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from threading import Thread

from PySide6.QtCore import QObject, QTimer, QUrl, Qt, Signal
from PySide6.QtGui import QDesktopServices


class WindowsNotifications(QObject):
    status_changed = Signal()
    received = Signal(dict, list)
    _response = Signal(object, bytes)
    _disconnected = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.status = "off"
        self.enabled = False
        self.selected = set()
        self.pending = ""
        self.prompt = False
        self.process = None
        self._response.connect(self._read, Qt.QueuedConnection)
        self._disconnected.connect(self._failed, Qt.QueuedConnection)
        self.timer = QTimer(self, interval=2000, timeout=self.poll)
        self.timeout = QTimer(self, singleShot=True, timeout=self._timeout)

    def _status(self, status):
        if status != self.status:
            self.status = status
            self.status_changed.emit()

    def configure(self, enabled, apps):
        selected = {key for key, checked in apps.items() if checked is True}
        changed = selected != self.selected
        self.selected = selected
        self.enabled = enabled
        if not enabled:
            self.stop()
        elif self.process is None:
            folder = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps"
            alias = folder / "MoruNotificationBridge.exe"
            if os.name != "nt" or not os.path.lexists(alias):
                self._status("missing")
                return
            self._status("starting")
            try:
                # The Windows app alias requires ordinary inherited console pipes.
                self.process = subprocess.Popen(
                    [str(alias)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW,
                )
            except OSError:
                self._status("error")
                return
            Thread(target=self._reader, args=(self.process,), daemon=True).start()
            self.timer.start()
            self.poll()
        elif changed:
            self.poll()

    def stop(self):
        self.enabled = False
        self.timer.stop()
        self.timeout.stop()
        self.pending = ""
        self.prompt = False
        self._close_process()
        self._status("off")

    def request_access(self):
        if self.status in ("denied", "allowed"):
            QDesktopServices.openUrl(QUrl("ms-settings:privacy-notifications"))
        elif self.status == "needed":
            self.prompt = True
            self.poll()

    def poll(self):
        if not self.enabled or self.pending or self.process is None:
            return
        self.pending = "permission" if self.prompt else "poll"
        self.prompt = False
        request = {"command": self.pending, "apps": sorted(self.selected)}
        try:
            self.process.stdin.write(json.dumps(request, ensure_ascii=True).encode("ascii") + b"\n")
            self.process.stdin.flush()
        except OSError:
            self._failed(self.process)
            return
        self.timeout.start(300_000 if self.pending == "permission" else 12_000)

    def _close_process(self):
        process, self.process = self.process, None
        if process is None:
            return
        try:
            process.stdin.close()
        except OSError:
            pass
        try:
            process.wait(timeout=0.25)
        except subprocess.TimeoutExpired:
            process.kill()

    def _reader(self, process):
        try:
            with process.stdout as output:
                for line in iter(lambda: output.readline(2_000_001), b""):
                    if len(line) > 2_000_000:
                        break
                    self._response.emit(process, line)
        finally:
            self._disconnected.emit(process)

    def _failed(self, process):
        if process is self.process and self.enabled:
            self.timer.stop()
            self.timeout.stop()
            self.pending = ""
            self._close_process()
            self._status("error")

    def _timeout(self):
        self._failed(self.process)

    def _read(self, process, line):
        if process is not self.process or not self.enabled:
            return
        self.timeout.stop()
        self.pending = ""
        try:
            row = json.loads(line)
            state = row["status"]
            apps = row.get("apps", {})
            notices = [(item["id"], item["name"], item["text"]) for item in row.get("notices", ())]
        except (TypeError, ValueError, KeyError, AttributeError):
            self._failed(process)
            return
        self._status(state)
        if state == "allowed":
            self.received.emit(apps, notices)
        if self.prompt:
            self.poll()
