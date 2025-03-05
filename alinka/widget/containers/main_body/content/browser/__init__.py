from PySide2.QtWidgets import QTabWidget, QWidget, QVBoxLayout, QTableView
from PySide2.QtCore import Qt, QAbstractItemModel, QModelIndex, QAbstractTableModel

from alinka.db.queries import get_support_center_data
from alinka.schemas import DocumentData, SupportCenterData
from alinka.widget.components import LabeledInputComponent

class StudentTableModel(QAbstractTableModel):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self._data = data

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._data)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._data[0])

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if role == Qt.DisplayRole:
            return self._data[index.row()][index.column()]

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole):
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return f"Column {section}"
            else:
                return f"Row {section}"


class BrowseChildContainer(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        browse_imput = LabeledInputComponent("Dane ucznia", self)

        table_model = StudentTableModel([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        student_table = QTableView(self)
        student_table.setModel(table_model)
        student_table.resizeColumnsToContents()

        layout.addWidget(browse_imput)
        layout.addWidget(student_table)


class BrowserContainer(QTabWidget):
    def __init__(self, parent: QWidget, visible: bool = False):
        super().__init__(parent)
        browse_child_container = BrowseChildContainer(self)
        self.addTab(browse_child_container, "Szukaj ucznia")

        if not visible:
            self.setVisible(visible)
