"""Custom QTabBar widgets for validation highlighting and steppers."""

from PySide6.QtCore import QPoint, QPointF, QRect, QSize, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QTabBar


class ValidationTabBar(QTabBar):
    """Custom QTabBar with validation highlighting for invalid tabs."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._invalid_tabs = []

    def set_invalid_tabs(self, invalid_indices: list[int]) -> None:
        """Set which tab indices should be painted as invalid."""
        self._invalid_tabs = invalid_indices
        self.update()

    def paintEvent(self, event):
        """Override paint to draw validation indicators for invalid tabs."""
        super().paintEvent(event)

        if not self._invalid_tabs:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        for index in self._invalid_tabs:
            tab_rect = self.tabRect(index)

            painter.save()

            indicator_color = QColor("#d32f2f")
            icon_color = QColor("#d32f2f")
            indicator_width = 4

            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(indicator_color))
            indicator_rect = QRect(tab_rect.left() + 2, tab_rect.top() + 4, indicator_width, tab_rect.height() - 8)
            painter.drawRoundedRect(indicator_rect, 2, 2)

            icon_font = QFont()
            icon_font.setPointSize(11)
            icon_font.setBold(True)
            painter.setFont(icon_font)
            painter.setPen(icon_color)

            font_metrics = painter.fontMetrics()
            icon_x = tab_rect.right() - 20
            icon_y = tab_rect.center().y() + (font_metrics.ascent() // 2)
            painter.drawText(QPoint(icon_x, icon_y), "⚠")

            painter.restore()


class StepperTabBar(QTabBar):
    """Tab bar that renders a linear stepper with validation indicators."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._invalid_tabs = []
        self._circle_diameter = 40
        self._label_spacing = 6
        self._vertical_padding = 8
        self.setExpanding(False)
        self.setDrawBase(False)
        self.setUsesScrollButtons(False)
        self.setElideMode(Qt.ElideRight)
        self.setFixedHeight(self._circle_diameter + self._label_spacing + 24)

    def set_invalid_tabs(self, invalid_indices: list[int]) -> None:
        """Set which tab indices should be painted as invalid."""
        self._invalid_tabs = invalid_indices
        self.update()

    def tabSizeHint(self, index: int) -> QSize:
        base = super().tabSizeHint(index)
        height = max(base.height(), self._circle_diameter + self._label_spacing + 24)
        width = max(base.width(), 250)
        return QSize(width, height)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        background = QColor("#ffffff")
        painter.fillRect(self.rect(), background)

        if self.count() == 0:
            return

        current = self.currentIndex()
        radius = self._circle_diameter // 2

        centers: list[QPoint] = []
        for index in range(self.count()):
            rect = self.tabRect(index)
            center_y = rect.top() + self._vertical_padding + radius
            centers.append(QPoint(rect.center().x(), center_y))

        # Draw connectors between steps
        for index in range(self.count() - 1):
            start = centers[index]
            end = centers[index + 1]
            is_completed = index < current
            line_color = QColor("#B1B1B1") if is_completed else QColor("#B1B1B1")
            painter.setPen(QPen(line_color, 2))
            painter.drawLine(
                QPoint(start.x() + radius, start.y()),
                QPoint(end.x() - radius, end.y()),
            )

        # Draw step circles and labels
        for index in range(self.count()):
            is_active = index == current
            is_completed = index < current
            is_invalid = index in self._invalid_tabs

            circle_fill = QColor("#14b8a6") if (is_active or is_completed) else QColor("#ffffff")
            circle_border = QColor("#ef4444") if is_invalid else (
                QColor("#14b8a6") if (is_active or is_completed) else QColor("#cbd5e1")
            )
            text_color = QColor("#ffffff") if (is_active or is_completed) else QColor("#64748b")
            label_color = QColor("#111827") if is_active else QColor("#64748b")

            center = centers[index]
            painter.setBrush(QBrush(circle_fill))
            painter.setPen(QPen(circle_border, 2))
            painter.drawEllipse(QPointF(center), radius, radius)

            # Step number or completion marker
            step_text = "v" if is_completed and not is_active else str(index + 1)
            step_font = QFont()
            step_font.setBold(True)
            step_font.setPointSize(10)
            painter.setFont(step_font)
            painter.setPen(text_color)
            text_rect = QRect(
                center.x() - radius,
                center.y() - radius,
                self._circle_diameter,
                self._circle_diameter,
            )
            painter.drawText(text_rect, Qt.AlignCenter, step_text)

            if is_invalid:
                dot_radius = 4
                dot_center = QPoint(center.x() + radius - 2, center.y() - radius + 2)
                painter.setBrush(QBrush(QColor("#ef4444")))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(dot_center, dot_radius, dot_radius)

            # Label under the circle
            label_rect = QRect(
                self.tabRect(index).left(),
                center.y() + radius + self._label_spacing,
                self.tabRect(index).width(),
                18,
            )
            label_font = QFont()
            label_font.setPointSize(9)
            label_font.setBold(is_active)
            painter.setFont(label_font)
            painter.setPen(label_color)
            painter.drawText(label_rect, Qt.AlignHCenter | Qt.AlignTop, self.tabText(index))
