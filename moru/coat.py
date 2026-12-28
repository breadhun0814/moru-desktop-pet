"""Front-facing coat detail, applied once when caching Moru's sprites."""
from PySide6.QtGui import QImage, QPainter, QPixmap


def front_pose(sheet, *, atlas=False):
    """Cover only the narrow ear-coloured spur inside the gray forehead."""
    import numpy as np

    if sheet.isNull():
        return QPixmap()
    image = sheet.convertToFormat(QImage.Format_RGBA8888)
    pixels = np.frombuffer(image.constBits(), dtype=np.uint8).reshape(image.height(), image.width(), 4)
    red, green, _, alpha = pixels.transpose(2, 0, 1)
    pix = QPixmap.fromImage(image)
    brush = QPainter(pix)
    if atlas:
        # Original atlas coordinates, before cropping each of the nine poses.
        for x, y, top in ((234, 153, 140), (643, 157, 140), (1053, 151, 134), (641, 980, 965), (1030, 971, 954)):
            ink = image.pixelColor(x - 7, y + 2)
            for dy in range(y - top + 1):
                for dx in range(-3, 13):
                    if red[y - dy, x + dx] < 151:
                        brush.fillRect(x + dx, y - dy, 1, 1, ink)
    else:
        # A narrow dark tip with solid fur on both sides and a highlight above.
        # Match it per frame so it stays aligned through breathing and landing.
        width, height = (96, 96) if image.height() == 96 else (128, 112)
        fur = (red >= 145) & (red <= 173) & (green > 124) & (green < 158) & (alpha >= 225)
        dark = (red >= 67) & (red <= 130) & (green > 48) & (green < 120) & (alpha >= 225)
        tip = (dark[1:-1, 2:-2] & dark[:-2, 2:-2] & fur[1:-1, :-4] & fur[1:-1, 4:]
               & fur[2:, 2:-2] & fur[2:, 1:-3] & fur[2:, 3:-1])
        done = set()
        for row, col in zip(*np.nonzero(tip)):
            x, y = int(col) + 2, int(row) + 1
            frame = x // width, y // height
            if frame in done or not width * .41 <= x % width <= width * .65 or not 16 <= y % height <= 68:
                continue
            if y + 7 >= image.height() or not fur[y+7, x] or fur[y+1:y+5, x-5:x+5].sum() < 34:
                continue
            if not (green[y-8:y-2, x-11:x+1] >= 166).any():
                continue
            done.add(frame)
            ink = image.pixelColor(x - 2, y)
            for dy in range(4 if red[y, x] == 120 else 3):
                for dx in range(-1, 4):
                    if dark[y-dy, x+dx]:
                        brush.fillRect(x+dx, y-dy, 1, 1, ink)
    brush.end()
    return pix

