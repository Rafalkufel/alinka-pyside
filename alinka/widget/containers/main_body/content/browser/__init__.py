from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QTableView,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from alinka.db.queries import filter_decisions_by_pesel_child_name
from alinka.widget.components import LabeledInputComponent


class DecisionsTableModel(QAbstractTableModel):
    filter_by: str | None
    columns_mapping = {"id": "id", "child_full_name": "Imię i nazwisko dziecka", "child_pesel": "PESEL dziecka"}

    def __init__(self, parent=None):
        super().__init__(parent)
        self.filter_by = None

    @property
    def _data(self):
        decisions = filter_decisions_by_pesel_child_name(self.filter_by)
        return [list(decision.model_dump(include=self.columns_mapping.keys()).values()) for decision in decisions]

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._data)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._data[0])

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if role == Qt.DisplayRole:
            return self._data[index.row()][index.column()]

    @property
    def header_names(self):
        return list(self.columns_mapping.values())

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole):
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return self.header_names[section]
            else:
                return section + 1


class BrowseDecisionContainer(QWidget):
    _selected_decision_id: int | None

    def __init__(self, parent: QWidget):
        self.browser_container = parent
        super().__init__(parent)
        self._selected_decision_id = None
        layout = QVBoxLayout(self)
        browse_input = LabeledInputComponent("Szukaj", self)
        browse_input.line_edit.textChanged.connect(self.entered_filter_by)

        self.table_model = DecisionsTableModel()
        self.decision_table = QTableView(self)
        self.decision_table.clicked.connect(self.decision_selected_event)
        self.decision_table.setModel(self.table_model)
        self.decision_table.hideColumn(0)
        self.decision_table.resizeColumnsToContents()
        self.decision_table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout.addWidget(browse_input)
        layout.addWidget(self.decision_table)

    def entered_filter_by(self, text):
        if self.table_model.filter_by != text:
            self.table_model.filter_by = text
            self.table_model.beginResetModel()
            self.table_model.endResetModel()

    def showEvent(self, event):
        # this refreshes browser whenever tab is shown:
        self.table_model.beginResetModel()
        self.table_model.endResetModel()
        return super().showEvent(event)

    def decision_selected_event(self, index: QModelIndex):
        self._selected_decision_id = index.siblingAtColumn(0).data()
        footer_container = self.browser_container.content_container.main_body_container.footer_container
        footer_container.browser_footer_container.create_new_btn.setEnabled(True)

    @property
    def selected_decision_id(self) -> int | None:
        return self._selected_decision_id


class BrowserContainer(QTabWidget):
    def __init__(self, parent: QWidget, visible: bool = False):
        super().__init__(parent)
        self.content_container = parent
        self.browse_decision_container = BrowseDecisionContainer(self)
        self.addTab(self.browse_decision_container, "Wyszukaj dokument")

        if not visible:
            self.setVisible(visible)
