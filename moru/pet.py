from __future__ import annotations

from . import i18n
from .i18n import tr
import math
from pathlib import Path

from PySide6.QtCore import QElapsedTimer, QPoint, QRect, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBitmap, QColor, QFont, QImage, QPainter, QPixmap, QPolygon, QRegion
from PySide6.QtWidgets import QApplication, QWidget

from . import maltese
from .coat import front_pose
from .dialogue import ACTIONS

PROPS = {9: "간식", 10: "물", 17: "✦", 20: "힘내!", 21: "●", 22: "▦", 23: "✿", 24: "○",
         29: "♫", 31: "▤", 32: "▤", 33: "▤", 34: "▤", 35: "▤", 36: "···", 38: "♥", 39: "▣", 40: "✧"}
STAGE = {"attention": "!", "search": "▦", "choice": "?", "copy": "▤",
         "copied": "▤", "answer": "▣", "path": "▱", "empty": "…", "idle": ""}

ACTION_DURATION = {2: 19, 3: 19, 8: 50, 12: 19, 13: 42, 17: 19, 24: 19, 25: 38, 38: 38}
ACTION_FRAMES = {3: 32, 8: 32, 13: 20, 25: 24, 26: 32, 38: 24}
# The 24-frame series holds the first and last poses longer than the middle frames.
CLASSIC_ACTIONS = range(41, 71)
ACTION_FRAMES.update(dict.fromkeys(CLASSIC_ACTIONS, 24))
ACTION_DURATION.update(dict.fromkeys(CLASSIC_ACTIONS, 34))
LANDING_FRAMES = 12
LANDING_TICKS_PER_FRAME = 2
LANDING_CONTACT_FRAME = 4
HAMMOCK_SEAT = 31

def action_target(sheet, action):
    """Match idle pixel scale and foot height, with room for the full animation."""
    import numpy as np

    image = sheet.toImage().convertToFormat(QImage.Format_RGBA8888)
    alpha = np.frombuffer(image.constBits(), np.uint8).reshape(-1, 112, 4, 128, 4)[..., 3]
    y, x = np.nonzero(alpha.any(axis=(0, 2)))
    floor = 104 if action in CLASSIC_ACTIONS else 102
    # Idle is drawn at 39/96, with its soles 6 source pixels above y=41.
    feet = 41 - 6 * 39 / 96
    scale = min(39 / 96, 21.3 / max(64 - int(x.min()), int(x.max()) - 63),
                (feet - .7) / max(1, floor - int(y.min())),
                (42.3 - feet) / max(1, int(y.max()) + 1 - floor))
    return QRectF(22 - 64 * scale, feet - floor * scale, 128 * scale, 112 * scale)


class IconGhost(QWidget):
    def __init__(self, icon, name, bounds):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint |
                         Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.icon, self.name = icon, name
        self.angle = 0
        self.anchor = bounds.center() - QPoint(37, 29)
        self.resize(74, 62)
        self.move(self.anchor)
        self.show()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setOpacity(0.85)
        painter.save()
        painter.translate(37, 17)
        painter.rotate(self.angle)
        self.icon.paint(painter, QRect(-17, -17, 34, 34))
        painter.restore()
        painter.setPen(QColor("#313749"))
        painter.setBrush(QColor("#e8e8f4"))
        painter.drawRoundedRect(1, 36, 71, 21, 6, 6)
        painter.setFont(QFont(QApplication.font().family(), 8))
        painter.drawText(QRect(4, 36, 65, 21), Qt.AlignCenter,
                         painter.fontMetrics().elidedText(self.name, Qt.ElideRight, 65))


class Pet(QWidget):
    context = Signal(QPoint)
    tapped = Signal()
    dropped = Signal(QPoint)
    moved = Signal(QPoint)
    files_dropped = Signal(object, QPoint)
    interacted = Signal()
    drag_started = Signal()
    leave_yard = Signal()
    walk_finished = Signal()
    auto_motion_finished = Signal()
    tower_rest_changed = Signal(str)

    def __init__(self, size=3, top=True):
        super().__init__()
        self.setObjectName("moruPet")
        self.setWindowTitle(tr("모루"))
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAcceptDrops(True)
        self.tower_rest = ""
        self.tower_wake_progress = 0.0
        self.tunnel_motion = ""
        self.tunnel_mouth_x = 0
        self.tunnel_progress = 0.0
        self.portal_motion = ""
        self.portal_progress = 0.0
        self.wheel_running = False
        self.hammock_rest = False
        self.hammock_angle = 0.0
        self.toy_moving = False
        self.feather_pose = ""
        self.feather_frame = 0
        self.icon_moving = ""
        self.tower_sleep = QTimer(self, interval=2800, singleShot=True, timerType=Qt.PreciseTimer,
                                  timeout=self.doze_on_tower)
        self.sprites = self.load_sprites()
        self.motions = self.load_motions()
        self.music_frame = None
        self.character = "moru"
        self.yard = 0
        self.waking = False
        self.action_sheets = self.load_action_sheets()
        self.action_targets = {n: action_target(sheet, n) for n, sheet in self.action_sheets.items()}
        motion_assets = Path(__file__).parent / "assets" / "motion"
        self.right_walk = QPixmap(str(motion_assets / "walk-right.png"))
        self.wall_climb = QPixmap(str(motion_assets / "wall-climb.png"))
        if self.right_walk.size().toTuple() != (512, 448) or self.wall_climb.size().toTuple() != (512, 224):
            raise RuntimeError("모루의 오른쪽 걷기 또는 벽타기 도트를 읽을 수 없습니다.")
        self.play_sheet = front_pose(QImage(str(motion_assets / "feather.png")))
        if self.play_sheet.size().toTuple() != (512, 2240):
            raise RuntimeError("모루 놀이 동작 시트를 읽을 수 없습니다.")
        self.held_sheet = front_pose(QImage(str(motion_assets / "held.png")))
        if self.held_sheet.size().toTuple() != (512, 224):
            raise RuntimeError("모루 드래그 자세 시트를 읽을 수 없습니다.")
        self.landing_sheet = front_pose(QImage(str(motion_assets / "landing.png")))
        if self.landing_sheet.size().toTuple() != (512, 336):
            raise RuntimeError("모루 착지 자세 시트를 읽을 수 없습니다.")
        self.apply_window(size, top)
        self.origin = None
        self.dragged = False
        self.drag_sway = 0.0
        self.drag_ticks = 0
        self.landing_tick = None
        self.landing_sway = 0.0
        self.stage = "idle"
        self.action = 0
        self.frame = 0
        self.blink_clock = 10
        self.duration = 0
        self.queue = []
        self.ghost = None
        self.file_play = False
        self.reward_hat = False
        self.returning = False
        self.subframe = 0
        self.direction = -1
        self.roam_phase = ""
        self.roam_clock = QElapsedTimer()
        self.roam_time = 0.0
        self.roam_distance = 0.0
        self.roam_origin = QPoint()
        self.roam_duration = 0.0
        self.wall_height = 0
        self.auto_action = False
        self.timer = QTimer(self, interval=16, timerType=Qt.PreciseTimer, timeout=self.refresh)
        self.timer.start()

    def set_character(self, character):
        self.character = character
        self.waking = False
        self.yard = 0
        self.music_frame = None
        self.landing_tick = None
        self.play(())
        self.update()

    def apply_window(self, size, top):
        shown = self.isVisible()
        flags = Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
        self.setWindowFlags(flags | (Qt.WindowStaysOnTopHint if top else Qt.WindowType(0)))
        self.scale = size
        self.setFixedSize(size * 44, size * 43)
        if shown:
            self.show()

    @property
    def hat(self):
        return self.reward_hat and self.action == 40

    def play(self, actions, *, reward_hat=False, autonomous=False):
        if self.yard and actions:
            self.leave_yard.emit()
        self.stop_roaming()
        self.auto_action = autonomous
        if self.file_play and 35 not in actions:
            self.clear_icon()
        self.reward_hat = reward_hat
        self.queue = list(actions)
        self.advance()

    def advance(self):
        self.action = self.queue.pop(0) if self.queue else 0
        if not self.action:
            self.reward_hat = False
            if self.auto_action:
                self.auto_action = False
                self.auto_motion_finished.emit()
        self.frame = 0
        self.subframe = 0
        self.duration = ACTION_DURATION.get(self.action, 25) if self.action else 0
        if self.character in maltese.NAMES and self.action:
            self.duration = maltese.duration(self.action, self.character)
        if self.action == 35 and self.ghost:
            self.return_icon(keep_queue=True)
        if self.action:
            self.setToolTip(tr(maltese.clips(self.character)[self.action]["title"] if self.character in maltese.NAMES else ACTIONS[self.action - 1]))
        else:
            self.setToolTip(tr(maltese.NAMES.get(self.character, "모루")) + " · " + tr("우클릭 메뉴"))

    def set_stage(self, stage, frames=0):
        if stage != "idle":
            if self.yard:
                self.leave_yard.emit()
            self.stop_roaming()
        self.stage = stage
        self.stage_frame = 0
        self.stage_duration = frames
        self.update()

    def set_tower_rest(self, resting):
        self.tower_sleep.stop()
        self.set_tower_pose("rest" if resting else "")
        if resting:
            self.tower_sleep.start()

    def set_tower_pose(self, pose):
        if self.tower_rest != pose:
            self.tower_rest = pose
            self.tower_rest_changed.emit(pose)
            self.update()

    def doze_on_tower(self):
        if self.tower_rest == "rest":
            self.set_tower_pose("sleep")

    def attach_icon(self, icon, name, bounds):
        if self.ghost:
            return
        self.ghost = IconGhost(icon, name, bounds)
        self.play((31, 32))

    def attach_file(self, icon, name, point):
        self.stop_roaming()
        self.clear_icon()
        self.reward_hat = False
        self.ghost = IconGhost(icon, name, QRect(point, point))
        self.file_play = True
        self.queue = [31, 21, 32, 35]
        self.advance()
        self.position_file_icon()

    def clear_icon(self):
        if self.ghost:
            self.ghost.close()
            self.ghost.deleteLater()
            self.ghost = None
        self.returning = False
        self.file_play = False

    def position_file_icon(self):
        ghost = self.ghost
        floor = self.geometry().bottom() - self.scale * 2
        center = self.geometry().center().x()
        screen = QApplication.screenAt(self.geometry().center())
        bounds = (screen or QApplication.primaryScreen()).availableGeometry()
        right_room = bounds.right() - self.geometry().right()
        left_room = self.geometry().left() - bounds.left()
        side = 1 if right_room >= left_room else -1
        progress = min(1, self.frame / max(1, self.duration))
        if self.action == 31:
            x = center + side * self.width() * (.43 + .12 * progress)
            y = floor - 34 - 10 * math.sin(math.pi * progress)
        elif self.action == 21:
            distance = min(145, max(35, max(right_room, left_room) - 20))
            x = center + side * (self.width() * .45 + distance * math.sin(math.pi * progress))
            y = floor - 34
            ghost.angle = side * round(145 * math.sin(math.pi * progress))
        else:
            x = center + side * self.width() * .45 * (1 - progress)
            y = floor - 34 - self.height() * .77 * math.sin(math.pi * progress / 2)
            ghost.angle = round(10 * math.sin(progress * math.tau))
        x = min(bounds.right() - 36, max(bounds.left() + 36, x))
        ghost.move(round(x - 37), max(bounds.top(), round(y)))
        ghost.update()

    def return_icon(self, keep_queue=False):
        if not self.ghost:
            return False
        if not keep_queue:
            self.queue.clear()
            self.action = 0
        self.returning = True
        return True

    def tick(self):
        self.frame += 1
        self.blink_clock = (self.blink_clock + 1) % 79
        if self.waking and self.yard and self.frame >= maltese.duration(self.yard, self.character):
            self.leave_yard.emit()
        if self.duration and self.frame >= self.duration and not self.returning:
            self.advance()
        if self.stage != "idle":
            self.stage_frame += 1
            if self.stage_duration and self.stage_frame >= self.stage_duration:
                self.stage = "idle"
        if self.ghost:
            if self.returning:
                delta = self.ghost.anchor - self.ghost.pos()
                if delta.manhattanLength() <= 8:
                    self.clear_icon()
                    self.advance()
                else:
                    self.ghost.move(self.ghost.pos() + QPoint(round(delta.x() * .32), round(delta.y() * .32)))
            elif self.file_play:
                self.position_file_icon()
            else:
                self.ghost.move(self.pos() + QPoint(self.width() // 2 + self.scale, 4))
        self.update()

    def refresh(self):
        if self.roam_phase:
            self.step_roaming()
        if self.dragged:
            self.drag_ticks += 1
            self.drag_sway *= .88
            self.update()
        if self.landing_tick is not None:
            self.landing_tick += 1
            if self.landing_tick >= LANDING_FRAMES * LANDING_TICKS_PER_FRAME:
                self.landing_tick = None
            self.update()
        self.subframe = (self.subframe + 1) % 4
        if self.subframe == 0:
            self.tick()
        elif self.action or self.character in maltese.NAMES or self.wheel_running or self.icon_moving or self.toy_moving:
            self.update()

    def start_roaming(self, duration=4.5):
        self.roam_phase = "walk"
        self.roam_origin = self.pos()
        self.roam_time = 0.0
        self.roam_distance = 0.0
        self.roam_duration = duration
        self.roam_clock.start()
        self.update()

    def stop_roaming(self):
        self.roam_phase = ""
        if self.auto_action:
            self.auto_action = False
            self.action = self.duration = 0
            self.queue.clear()
        self.update()

    def step_roaming(self):
        elapsed = min(self.roam_clock.restart() / 1000, .08)
        self.roam_time += elapsed
        screen = QApplication.screenAt(self.geometry().center()) or QApplication.primaryScreen()
        bounds = screen.availableGeometry()
        if self.roam_phase == "walk":
            left = bounds.left()
            right = max(left, bounds.right() - self.width() + 1)
            self.roam_distance += elapsed * max(36, self.scale * 14)
            destination = round(self.roam_origin.x() + self.direction * self.roam_distance)
            self.move(max(left, min(right, destination)), self.y())
            reached_wall = destination <= left if self.direction < 0 else destination >= right
            if reached_wall:
                self.wall_height = min(self.scale * 43, self.y() - bounds.top() - 8)
                if self.wall_height >= 18:
                    self.roam_phase = "climb"
                    self.roam_origin = self.pos()
                    self.roam_time = 0.0
                    self.roam_duration = 2.8
                else:
                    self.direction *= -1
                    self.end_roam_segment()
            elif self.roam_time >= self.roam_duration:
                self.end_roam_segment()
        else:
            progress = min(1, self.roam_time / self.roam_duration)
            rise = self.wall_height * math.sin(math.pi * progress) ** 1.25
            self.move(self.roam_origin.x(), self.roam_origin.y() - round(rise))
            if progress >= 1:
                self.direction *= -1
                self.end_roam_segment()
        self.update()

    def end_roam_segment(self):
        self.roam_phase = ""
        self.walk_finished.emit()

    def paintEvent(self, event):
        painter = QPainter(self)
        self.draw(painter)
    @staticmethod
    def load_sprites():
        atlas = QImage(str(Path(__file__).parent / "assets" / "moru-a-atlas.png"))
        if atlas.isNull():
            raise RuntimeError("모루 A 캐릭터 리소스를 읽을 수 없습니다.")
        atlas = front_pose(atlas, atlas=True).toImage()
        sprites = []
        for row in range(3):
            for column in range(3):
                left, right = column * atlas.width() // 3, (column + 1) * atlas.width() // 3
                top, bottom = row * atlas.height() // 3, (row + 1) * atlas.height() // 3
                cell = atlas.copy(left, top, right - left, bottom - top)
                bounds = QRegion(QBitmap.fromImage(cell.createAlphaMask())).boundingRect()
                sprites.append(QPixmap.fromImage(cell.copy(bounds)))
        return sprites

    @staticmethod
    def load_motions():
        motions = {}
        for name, count in {"idle": 4, "idle-blink": 4, "read": 4, "carry": 4, "sleep": 4,
                            "search": 4, "copy": 4, "tower-wake": 6}.items():
            sheet = QImage(str(Path(__file__).parent / "assets" / "motion" / (name + ".png")))
            if sheet.isNull() or sheet.width() != 96 * count or sheet.height() != 96:
                raise RuntimeError(f"모루 {name} 모션 시트 형식이 올바르지 않습니다.")
            if name in {"idle", "idle-blink", "read", "search", "copy"}:
                sheet = front_pose(sheet).toImage()
            motions[name] = [QPixmap.fromImage(sheet.copy(index * 96, 0, 96, 96)) for index in range(count)]
        return motions

    @staticmethod
    def load_action_sheets():
        directory = Path(__file__).parent / "assets" / "actions"
        sheets = {}
        for action, name in enumerate(ACTIONS, 1):
            pixmap = QPixmap(str(directory / f"{action:02}.png"))
            height = 112 * ACTION_FRAMES.get(action, 16) // 4
            if pixmap.width() != 512 or pixmap.height() != height:
                raise RuntimeError(f"모루 '{name}' 동작 시트 형식이 올바르지 않습니다.")
            if action <= 40 and action not in (1, 2, 5, 23, 27):
                pixmap = front_pose(pixmap.toImage())
            sheets[action] = pixmap
        return sheets

    def draw(self, painter):
        painter.save()
        painter.setRenderHint(QPainter.SmoothPixmapTransform, False)
        painter.scale(self.scale, self.scale)
        if self.character in maltese.NAMES:
            maltese.draw(self, painter)
            painter.restore()
            return
        if self.roam_phase and not self.dragged and self.landing_tick is None:
            self.draw_roaming(painter)
            painter.restore()
            return
        if self.dragged or self.landing_tick is not None:
            frame = (self.drag_ticks // 6) % 8
            sheet = self.held_sheet
            sway = self.drag_sway
            if not self.dragged:
                frame = self.landing_tick // LANDING_TICKS_PER_FRAME
                if frame:
                    sheet = self.landing_sheet
                else:
                    frame = (self.drag_ticks // 6) % 8
                contact_tick = LANDING_CONTACT_FRAME * LANDING_TICKS_PER_FRAME
                sway = self.landing_sway * max(0, 1 - self.landing_tick / contact_tick)
            cell = QRect(frame % 4 * 128, frame // 4 * 112, 128, 112)
            painter.translate(22, 10)
            painter.rotate(sway)
            painter.translate(-22, -10)
            painter.drawPixmap(QRect(0, 1, 44, 39), sheet, cell)
            if self.hat:
                painter.fillRect(19, 8, 7, 1, QColor("#655091"))
                painter.fillRect(20, 6, 5, 2, QColor("#a995cd"))
            painter.restore()
            return
        if self.file_play:
            painter.restore()
            self.draw_file_play(painter)
            return
        if self.portal_motion:
            self.draw_portal_motion(painter)
            painter.restore()
            return
        if self.tunnel_motion:
            self.draw_tunnel_motion(painter)
            painter.restore()
            return
        if self.tower_rest in ("wake", "dismount"):
            self.draw_tower_wake(painter)
            painter.restore()
            return
        if self.tower_rest and not self.action and self.stage == "idle":
            motion = "sleep" if self.tower_rest == "sleep" else "idle"
            sprite = self.motions[motion][(self.frame // 5) % 4]
            size = 39 if motion == "sleep" else 36
            # Use the existing upright baseline for both poses.
            painter.drawPixmap(QRect((44 - size) // 2, 41 - size, size, size), sprite)
            painter.restore()
            return
        if self.hammock_rest:
            self.draw_hammock_rest(painter)
            painter.restore()
            return
        if self.wheel_running:
            frame = (self.frame * 2 + self.subframe // 2) % 16
            source = QRect(frame % 4 * 128, frame // 4 * 112, 128, 112)
            painter.drawPixmap(QRect(1, 4, 42, 39), self.action_sheets[2], source)
            painter.restore()
            return
        if self.feather_pose:
            self.draw_feather_pose(painter)
            painter.restore()
            return
        if self.toy_moving or self.icon_moving:
            frame = self.frame % 16
            source = QRect(frame % 4 * 128, frame // 4 * 112, 128, 112)
            sheet = self.right_walk if self.direction > 0 else self.action_sheets[1]
            painter.drawPixmap(self.action_targets[1], sheet, QRectF(source))
            painter.restore()
            return
        if self.music_frame and not self.action and self.stage == "idle":
            painter.drawPixmap(QRect(0, 4, 44, 39), *self.music_frame)
            painter.restore()
            return
        if self.action and self.stage == "idle":
            elapsed = self.frame + self.subframe / 4
            count = ACTION_FRAMES.get(self.action, 16)
            if self.action in CLASSIC_ACTIONS:
                # Four 16 ms timer ticks per logical frame. Preview timing: 150 / 72 / 460 ms.
                index = min(count - 1, max(0, 1 + int((elapsed * 64 - 150) // 72)))
            else:
                index = min(count - 1, int(count * elapsed / max(1, self.duration)))
            source = QRect((index % 4) * 128, (index // 4) * 112, 128, 112)
            sprites = self.right_walk if self.action == 1 and self.direction > 0 else self.action_sheets[self.action]
            if self.action == 2 and self.direction > 0:
                painter.translate(44, 0)
                painter.scale(-1, 1)
            painter.drawPixmap(self.action_targets[self.action], sprites, QRectF(source))
            if self.hat:
                painter.fillRect(19, 14, 7, 1, QColor("#655091"))
                painter.fillRect(20, 12, 5, 2, QColor("#a995cd"))
            painter.restore()
            return
        pulse = math.sin(self.frame * math.tau / 24)
        sprite_index = 0
        dx, lift = 0, 0
        if self.action in (1, 2, 23, 25, 27):
            sprite_index = 3 + (self.frame // 4) % 2
            dx = round(pulse * 2)
            lift = (self.frame // 4) % 2
        if self.stage == "attention":
            sprite_index = 2
            lift = round(abs(pulse))
        if self.action in (5, 7):
            sprite_index = 6
        elif self.action == 39 or self.stage in ("answer", "search", "copy"):
            sprite_index = 7
        elif self.action == 19 or self.stage == "choice":
            sprite_index = 8
        elif self.action in (12, 20, 37):
            sprite_index = 2
        if self.stage == "copied":
            sprite_index = 5
            dx = round(math.sin(self.stage_frame * .24) * 3)
            lift = (self.frame // 4) % 2
        if self.action in (3, 26, 28, 40):
            lift = round(abs(pulse) * (6 if self.action == 3 else 2))
            dx = round(pulse * 2)
        motion = None
        if sprite_index == 0:
            motion = "idle-blink" if self.blink_clock < 2 else "idle"
        if self.action == 5:
            motion = "sleep"
        if self.action == 39 or self.stage == "answer":
            motion = "read"
        if self.stage == "search":
            motion = "search"
        elif self.stage == "copy":
            motion = "copy"
        elif self.stage == "copied":
            motion = "carry"
        sprite = self.motions[motion][(self.frame // 3) % 4] if motion else self.sprites[sprite_index]
        width = 36
        if motion:
            width = 39
        height = width * sprite.height() / sprite.width()
        painter.translate((44 - width) / 2 + dx, 41 - height - lift)
        if self.action in (13, 27):
            painter.translate(width, 0)
            painter.scale(-1, 1)
        if self.action in (18, 30):
            painter.translate(width / 2, height)
            painter.rotate(pulse * 5)
            painter.translate(-width / 2, -height)
        painter.drawPixmap(QRect(0, 0, width, round(height)), sprite)
        if self.hat:
            painter.fillRect(13, 1, 10, 2, QColor("#655091"))
            painter.fillRect(15, -2, 6, 3, QColor("#a995cd"))
        painter.restore()
        prop = STAGE[self.stage] if self.stage != "idle" else PROPS.get(self.action, "")
        if prop and not motion and sprite_index not in (5, 7):
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor("#eee9ff"))
            box = QRect(self.scale * 25, self.scale, self.scale * 16, self.scale * 9)
            painter.drawRoundedRect(box, 7, 7)
            painter.setPen(QColor("#5c4a81"))
            painter.setFont(QFont(QApplication.font().family(), max(7, self.scale * 3), QFont.Bold))
            painter.drawText(box, Qt.AlignCenter, prop)

    def feather_contact(self):
        return QPoint((39 if self.direction > 0 else 5) * self.scale, 28 * self.scale)

    def show_feather_pose(self, pose, progress=0):
        self.feather_pose = pose
        self.feather_frame = max(0, min(15, int(progress * 16)))
        self.update()

    def draw_feather_pose(self, painter):
        # Ground paws and reaching paws share one drawing per pose.
        phase = ("windup", "pounce", "catch", "proud", "swat").index(self.feather_pose)
        frame = phase * 16 + self.feather_frame
        if self.direction < 0:
            painter.translate(44, 0)
            painter.scale(-1, 1)
        cell = QRect(frame % 4 * 128, frame // 4 * 112, 128, 112)
        painter.drawPixmap(QRect(0, 4, 44, 39), self.play_sheet, cell)

    def draw_file_play(self, painter):
        painter.save()
        painter.setRenderHint(QPainter.SmoothPixmapTransform, False)
        index = {31: 2, 32: 8, 35: 0}.get(self.action, 3 + self.frame // 4 % 2)
        sprite = self.sprites[index]
        width = 36 * self.scale
        height = round(width * sprite.height() / sprite.width())
        rise = round(self.scale * abs(math.sin(self.frame * .27))) if self.action == 21 else 0
        if self.action == 21 and self.ghost.geometry().center().x() > self.geometry().center().x():
            painter.translate(self.width(), 0)
            painter.scale(-1, 1)
        painter.drawPixmap(QRect((self.width() - width) // 2, 41 * self.scale - height - rise,
                                 width, height), sprite)
        painter.restore()

    @staticmethod
    def local_drop_files(event):
        return tuple(Path(url.toLocalFile()) for url in event.mimeData().urls()
                     if url.isLocalFile() and url.toLocalFile())

    def dragEnterEvent(self, event):
        if event.possibleActions() & Qt.CopyAction and self.local_drop_files(event):
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = self.local_drop_files(event)
        if not files or not (event.possibleActions() & Qt.CopyAction):
            event.ignore()
            return
        event.setDropAction(Qt.CopyAction)
        event.accept()
        self.files_dropped.emit(files, self.mapToGlobal(event.position().toPoint()))

    def show_tunnel_motion(self, motion, progress=0.0, mouth_x=0):
        self.tunnel_motion = motion
        self.tunnel_progress = progress
        self.tunnel_mouth_x = mouth_x
        self.update()

    def draw_tunnel_motion(self, painter):
        motion = self.tunnel_motion
        if motion == "inside":
            return
        if motion in ("enter", "peek", "exit"):
            cut = max(0, min(44, (self.tunnel_mouth_x - self.x()) / self.scale))
            keep_left = (self.direction > 0) == (motion == "enter")
            if (cut <= 0 and keep_left) or (cut >= 44 and not keep_left):
                return
            painter.setClipRect(QRectF(0, 0, cut, 43) if keep_left else QRectF(cut, 0, 44 - cut, 43))
        progress = self.tunnel_progress
        if motion == "sniff":
            cycle = math.sin(progress * math.tau * 2)
            frame = 0 if cycle <= 0 else 1
            painter.translate(round(cycle * self.direction * 2), round(cycle))
        elif motion == "peek":
            frame = 0
            painter.translate(0, -round(math.sin(progress * math.pi) * 2))
        else:
            frame = self.frame % 16
        self.draw_walk_frame(painter, frame)
        if motion == "sniff" and cycle > .45:
            color = QColor("#d9c2be")
            tip = 41 if self.direction > 0 else 3
            painter.fillRect(tip, 21, 2, 1, color)
            painter.fillRect(tip - self.direction * 2, 18, 2, 1, color)

    def draw_walk_frame(self, painter, frame):
        if self.character in maltese.NAMES:
            maltese.walk(self, painter)
            return
        sheet = self.right_walk if self.direction > 0 else self.action_sheets[1]
        source = QRect(frame % 4 * 128, frame // 4 * 112, 128, 112)
        painter.drawPixmap(QRect(0, 4, 44, 39), sheet, source)

    def show_portal_motion(self, motion, progress=0.0):
        self.portal_motion = motion
        self.portal_progress = progress
        self.update()

    def draw_portal_motion(self, painter):
        if self.portal_motion == "inside":
            return
        if self.portal_motion in ("enter", "exit"):
            progress = self.portal_progress
            depth = progress if self.portal_motion == "enter" else 1 - progress
            shrink = depth * depth * (3 - 2 * depth)
            size = 1 - .72 * shrink
            painter.setOpacity(1 - shrink)
            painter.translate(22, 28 - 5 * shrink)
            painter.scale(size, size)
            painter.translate(-22, -28)
        self.draw_walk_frame(painter, self.frame % 16)

    def draw_hammock_rest(self, painter):
        painter.translate(22, HAMMOCK_SEAT)
        painter.rotate(self.hammock_angle)
        painter.translate(-22, -HAMMOCK_SEAT)
        painter.save()
        painter.translate(26, 28)
        painter.rotate(self.hammock_angle * .42)
        painter.setPen(Qt.NoPen)
        for points, color in (
            ([(0, 0), (6, 0), (9, 4), (9, 9), (8, 12), (5, 14), (2, 14), (0, 12),
              (0, 10), (3, 9), (4, 7), (3, 4), (0, 3)], "#3b2b31"),
            ([(2, 1), (6, 2), (7, 5), (7, 10), (6, 12), (3, 13), (1, 12),
              (1, 11), (4, 10), (5, 8), (4, 4)], "#9b8587"),
        ):
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))
        painter.fillRect(5, 5, 2, 3, QColor("#b9a5a4"))
        painter.restore()
        sprite = self.motions["sleep"][(self.frame // 5) % 4]
        painter.drawPixmap(QRect(4, -2, 36, 36), sprite)

    def draw_tower_wake(self, painter):
        progress = self.tower_wake_progress
        if self.tower_rest == "wake":
            sprites = self.motions["tower-wake"]
            index = min(len(sprites) - 1, int(progress * len(sprites)))
            painter.drawPixmap(QRect(2, 2, 39, 39), sprites[index])
            return
        if progress < .30:
            sheet = self.right_walk if self.direction > 0 else self.action_sheets[1]
            index = min(4, int(progress / .30 * 5))
        else:
            sheet = self.action_sheets[3]
            index = min(24, 8 + int((progress - .30) / .70 * 17))
            if self.direction < 0:
                painter.translate(44, 0)
                painter.scale(-1, 1)
        source = QRect(index % 4 * 128, index // 4 * 112, 128, 112)
        painter.drawPixmap(QRect(0, 1, 44, 39), sheet, source)

    def draw_roaming(self, painter):
        if self.roam_phase == "climb":
            progress = self.roam_time / self.roam_duration
            # Retrace the same pose at the apex even if the climb duration changes.
            frame = int(min(progress, 1 - progress) * self.roam_duration * 9) % 8
            if self.direction < 0:
                painter.translate(44, 0)
                painter.scale(-1, 1)
            turn = max(0.0, 1 - min(progress, 1 - progress) * 7)
            turn = turn * turn * (3 - 2 * turn)
            painter.translate(34.5 - 12.5 * turn, 24 + 5 * turn)
            painter.rotate(90 * turn)
            painter.translate(-33.5, -24)
            sheet = self.wall_climb
        else:
            frame = int(self.roam_time * 12) % 16
            sheet = self.right_walk if self.direction > 0 else self.action_sheets[1]
        cell = QRect((frame % 4) * 128, (frame // 4) * 112, 128, 112)
        target = QRectF(0, 4, 44, 39) if self.roam_phase == "climb" else self.action_targets[1]
        painter.drawPixmap(target, sheet, QRectF(cell))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.interacted.emit()
            self.origin = event.globalPosition().toPoint()
            self.offset = self.origin - self.pos()
            self.dragged = False
            self.drag_sway = 0
            self.drag_ticks = 0
            self.landing_tick = None
            event.accept()
        elif event.button() == Qt.RightButton:
            self.interacted.emit()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.origin is None or not event.buttons() & Qt.LeftButton:
            return
        point = event.globalPosition().toPoint()
        if not self.dragged and (point - self.origin).manhattanLength() >= QApplication.startDragDistance():
            self.dragged = True
            if self.tower_rest:
                self.set_tower_rest(False)
            self.drag_started.emit()
        if self.dragged:
            target = point - self.offset
            horizontal = (target.x() - self.x()) / self.scale
            self.drag_sway = max(-7, min(7, self.drag_sway * .58 + horizontal))
            self.move(target)
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.RightButton:
            self.context.emit(event.globalPosition().toPoint())
            return
        if event.button() != Qt.LeftButton or self.origin is None:
            return
        self.origin = None
        was_dragged = self.dragged
        self.dragged = False
        if was_dragged:
            self.landing_tick = 0
            self.landing_sway = self.drag_sway
        self.update()
        if was_dragged:
            self.dropped.emit(event.globalPosition().toPoint())
            self.moved.emit(self.pos())
        elif not self.return_icon():
            self.tapped.emit()


def desktop_icon_at(x=None, y=None, *, name=None, stem=None):
    """Read the Explorer desktop grid through UI Automation in physical screen coordinates."""
    import json
    import subprocess

    import os
    script = """
    param()
    Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
    $root = [Windows.Automation.AutomationElement]::RootElement
    $scope = [Windows.Automation.TreeScope]::Children
    $winProperty = [Windows.Automation.AutomationElement]::ClassNameProperty
    $condition = [Windows.Automation.OrCondition]::new(
        [Windows.Automation.PropertyCondition]::new($winProperty, 'Progman'),
        [Windows.Automation.PropertyCondition]::new($winProperty, 'WorkerW'))
    $listCondition = [Windows.Automation.PropertyCondition]::new($winProperty, 'SysListView32')
    $matches = @()
    foreach ($window in $root.FindAll($scope, $condition)) {
        $list = $window.FindFirst([Windows.Automation.TreeScope]::Descendants, $listCondition)
        if ($null -eq $list) { continue }
        $items = $list.FindAll($scope, [Windows.Automation.Condition]::TrueCondition)
        foreach ($item in $items) {
            $r = $item.Current.BoundingRectangle
            $name = $item.Current.Name
            $hit = if ($env:MORU_ICON_NAME) {
                $name -eq $env:MORU_ICON_NAME -or $name -eq $env:MORU_ICON_STEM
            } else { $r.Contains([double]$env:MORU_ICON_X, [double]$env:MORU_ICON_Y) }
            if ($r.Width -gt 0 -and $r.Height -gt 0 -and $hit) {
                $matches += @{ name = $name; x = $r.X; y = $r.Y; w = $r.Width; h = $r.Height }
            }
        }
    }
    if ($matches.Count -eq 1) {
        [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
        $matches[0] | ConvertTo-Json -Compress
    }
    """
    result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                            capture_output=True, timeout=5, encoding="utf-8", errors="replace",
                            env={**os.environ, "MORU_ICON_NAME": name or "", "MORU_ICON_STEM": stem or "",
                                 "MORU_ICON_X": str(x or 0), "MORU_ICON_Y": str(y or 0)},
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return json.loads(result.stdout) if result.returncode == 0 and result.stdout.strip() else None

