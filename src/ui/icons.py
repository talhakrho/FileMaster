"""Lightweight line icons drawn with QPainter, so the UI needs no image pack."""

import math
from functools import lru_cache

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap


GRID = 24.0
STROKE = 1.7
_cache = {}


def _stroke(painter, color):
    pen = QPen(QColor(color))
    pen.setWidthF(STROKE)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)


def _dot(painter, point, radius):
    color = painter.pen().color()
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    painter.drawEllipse(point, radius, radius)
    painter.restore()


def _draw(painter, name, color):
    _stroke(painter, color)

    if name == "home":
        roof = QPainterPath()
        roof.moveTo(3.4, 10.4)
        roof.lineTo(12.0, 3.6)
        roof.lineTo(20.6, 10.4)
        painter.drawPath(roof)

        body = QPainterPath()
        body.moveTo(5.9, 9.0)
        body.lineTo(5.9, 18.4)
        body.quadTo(5.9, 20.2, 7.7, 20.2)
        body.lineTo(16.3, 20.2)
        body.quadTo(18.1, 20.2, 18.1, 18.4)
        body.lineTo(18.1, 9.0)
        painter.drawPath(body)

        door = QPainterPath()
        door.moveTo(10.1, 20.2)
        door.lineTo(10.1, 15.6)
        door.quadTo(10.1, 14.2, 11.5, 14.2)
        door.lineTo(12.5, 14.2)
        door.quadTo(13.9, 14.2, 13.9, 15.6)
        door.lineTo(13.9, 20.2)
        painter.drawPath(door)

    elif name == "folder":
        path = QPainterPath()
        path.moveTo(3.5, 18.3)
        path.lineTo(3.5, 7.5)
        path.quadTo(3.5, 5.7, 5.3, 5.7)
        path.lineTo(9.1, 5.7)
        path.lineTo(11.3, 8.4)
        path.lineTo(18.7, 8.4)
        path.quadTo(20.5, 8.4, 20.5, 10.2)
        path.lineTo(20.5, 18.3)
        path.quadTo(20.5, 20.1, 18.7, 20.1)
        path.lineTo(5.3, 20.1)
        path.quadTo(3.5, 20.1, 3.5, 18.3)
        path.closeSubpath()
        painter.drawPath(path)

    elif name == "file":
        painter.drawRoundedRect(QRectF(5.6, 3.5, 12.8, 17.0), 2.4, 2.4)
        fold = QPainterPath()
        fold.moveTo(13.8, 3.5)
        fold.lineTo(13.8, 8.5)
        fold.lineTo(18.2, 8.5)
        painter.drawPath(fold)

    elif name == "box":
        cube = QPainterPath()
        cube.moveTo(12.0, 3.4)
        cube.lineTo(20.4, 7.6)
        cube.lineTo(20.4, 16.4)
        cube.lineTo(12.0, 20.6)
        cube.lineTo(3.6, 16.4)
        cube.lineTo(3.6, 7.6)
        cube.closeSubpath()
        painter.drawPath(cube)
        lines = QPainterPath()
        lines.moveTo(3.6, 7.6)
        lines.lineTo(12.0, 11.8)
        lines.lineTo(20.4, 7.6)
        lines.moveTo(12.0, 11.8)
        lines.lineTo(12.0, 20.6)
        painter.drawPath(lines)

    elif name == "copy":
        painter.drawRoundedRect(QRectF(8.6, 8.6, 11.4, 11.4), 2.4, 2.4)
        back = QPainterPath()
        back.moveTo(15.3, 5.4)
        back.lineTo(7.3, 5.4)
        back.quadTo(5.3, 5.4, 5.3, 7.4)
        back.lineTo(5.3, 15.4)
        painter.drawPath(back)

    elif name == "drive":
        painter.drawRoundedRect(QRectF(3.4, 5.8, 17.2, 12.4), 2.6, 2.6)
        painter.drawLine(QPointF(3.4, 13.0), QPointF(20.6, 13.0))
        _dot(painter, QPointF(16.9, 16.4), 0.9)

    elif name == "search":
        painter.drawEllipse(QRectF(3.9, 3.9, 12.0, 12.0))
        painter.drawLine(QPointF(15.2, 15.2), QPointF(20.4, 20.4))

    elif name == "gear":
        painter.drawEllipse(QRectF(8.0, 8.0, 8.0, 8.0))
        for step in range(8):
            angle = math.radians(step * 45)
            cos_value = math.cos(angle)
            sin_value = math.sin(angle)
            painter.drawLine(
                QPointF(12 + 5.4 * cos_value, 12 + 5.4 * sin_value),
                QPointF(12 + 8.4 * cos_value, 12 + 8.4 * sin_value),
            )

    elif name == "contrast":
        painter.drawEllipse(QRectF(3.5, 3.5, 17.0, 17.0))
        half = QPainterPath()
        half.moveTo(12.0, 3.5)
        half.arcTo(QRectF(3.5, 3.5, 17.0, 17.0), 90, 180)
        half.closeSubpath()
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color))
        painter.drawPath(half)
        painter.restore()

    elif name == "chart":
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color))
        for x, y, height in ((4.8, 13.0, 7.2), (10.5, 9.0, 11.2), (16.2, 4.8, 15.4)):
            painter.drawRoundedRect(QRectF(x, y, 3.0, height), 1.5, 1.5)
        painter.restore()

    elif name == "sparkle":
        star = QPainterPath()
        star.moveTo(12.0, 3.2)
        star.quadTo(13.0, 10.0, 20.8, 12.0)
        star.quadTo(13.0, 14.0, 12.0, 20.8)
        star.quadTo(11.0, 14.0, 3.2, 12.0)
        star.quadTo(11.0, 10.0, 12.0, 3.2)
        star.closeSubpath()
        painter.drawPath(star)

    elif name == "cpu":
        painter.drawRoundedRect(QRectF(6.4, 6.4, 11.2, 11.2), 2.4, 2.4)
        painter.drawRoundedRect(QRectF(10.2, 10.2, 3.6, 3.6), 1.0, 1.0)
        for offset in (9.2, 12.0, 14.8):
            painter.drawLine(QPointF(offset, 3.4), QPointF(offset, 6.4))
            painter.drawLine(QPointF(offset, 17.6), QPointF(offset, 20.6))
            painter.drawLine(QPointF(3.4, offset), QPointF(6.4, offset))
            painter.drawLine(QPointF(17.6, offset), QPointF(20.6, offset))

    elif name == "bolt":
        bolt = QPainterPath()
        bolt.moveTo(13.4, 2.6)
        bolt.lineTo(5.2, 13.8)
        bolt.lineTo(11.2, 13.8)
        bolt.lineTo(10.6, 21.4)
        bolt.lineTo(18.8, 10.2)
        bolt.lineTo(12.8, 10.2)
        bolt.closeSubpath()
        painter.drawPath(bolt)

    elif name == "activity":
        line = QPainterPath()
        line.moveTo(3.4, 12.8)
        line.lineTo(7.2, 12.8)
        line.lineTo(9.4, 6.6)
        line.lineTo(12.4, 17.4)
        line.lineTo(14.6, 11.0)
        line.lineTo(16.4, 12.8)
        line.lineTo(20.6, 12.8)
        painter.drawPath(line)

    elif name == "refresh":
        rect = QRectF(4.4, 4.4, 15.2, 15.2)
        arc = QPainterPath()
        arc.arcMoveTo(rect, 55)
        arc.arcTo(rect, 55, -290)
        painter.drawPath(arc)

        angle = math.radians(55)
        tip = QPointF(
            rect.center().x() + rect.width() / 2 * math.cos(angle),
            rect.center().y() - rect.height() / 2 * math.sin(angle),
        )
        painter.drawLine(tip, QPointF(tip.x() - 2.7, tip.y() + 0.4))
        painter.drawLine(tip, QPointF(tip.x() + 0.4, tip.y() + 2.7))

    elif name == "chevron_right":
        path = QPainterPath()
        path.moveTo(9.0, 5.0)
        path.lineTo(16.0, 12.0)
        path.lineTo(9.0, 19.0)
        painter.drawPath(path)


def pixmap(name, color, size=20, dpr=1.0):
    key = (name, color, size, dpr)

    cached = _cache.get(key)

    if cached is not None:
        return cached

    pixel_size = max(1, round(size * dpr))
    image = QPixmap(pixel_size, pixel_size)
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.scale(pixel_size / GRID, pixel_size / GRID)
    _draw(painter, name, color)
    painter.end()

    image.setDevicePixelRatio(dpr)
    _cache[key] = image

    return image


def qicon(name, color, sizes=(18, 20, 24, 40)):
    icon = QIcon()

    for size in sizes:
        icon.addPixmap(pixmap(name, color, size))

    return icon
