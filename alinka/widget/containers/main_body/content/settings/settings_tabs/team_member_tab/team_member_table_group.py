from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QGroupBox,
    QHeaderView,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy import delete

from alinka.db.connection import db_session
from alinka.db.models import TeamMember
from alinka.db.queries import get_team_members, upsert_team_members
from alinka.schemas import TeamMemberDbSchema


class TeamMemberTableModel(QAbstractTableModel):
    def __init__(self):
        self.insert_row = None
        super().__init__()

    def columnCount(self, parent=QModelIndex()):
        return len(TeamMember.__table__.columns)

    def data(self, index, role=Qt.DisplayRole):
        """Return the data for the given index."""
        if not index.isValid():
            return None
        if role == Qt.DisplayRole:
            if self.insert_row is not None and index.row() + 1 == self.rowCount():
                return self.insert_row.get(TeamMember.__table__.columns.keys()[index.column()], "")
            return getattr(
                get_team_members()[index.row()],
                TeamMember.__table__.columns.keys()[index.column()],
            )
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return TeamMember.__table__.columns.keys()[section]
            if orientation == Qt.Vertical:
                return section + 1
        return None

    def rowCount(self, parent=QModelIndex()):
        return len(get_team_members()) + (1 if self.insert_row is not None else 0)

    def flags(self, index):
        """Set flags for each cell."""
        if not index.isValid():
            return Qt.NoItemFlags

        return Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsUserCheckable

    def setData(self, index, value, role=Qt.EditRole):
        if not index.isValid():
            return False
        if self.insert_row is not None and index.row() + 1 == self.rowCount():
            self.insert_row[TeamMember.__table__.columns.keys()[index.column()]] = value
            tm_dict = {
                k: self.data(index.siblingAtColumn(i)) for i, k in enumerate(TeamMember.__table__.columns.keys())
            }
            # this is quasi validation - we need to figure out better approach here:
            del tm_dict["id"]
            if all(v for k, v in tm_dict.items()):
                with db_session() as db:
                    tm = TeamMember(**tm_dict)
                    db.add(tm)
                    db.commit()
                self.insert_row = None
                self.dataChanged.emit(index, index)
                return True
            return False

        tm_dict = {k: self.data(index.siblingAtColumn(i)) for i, k in enumerate(TeamMember.__table__.columns.keys())}
        tm_dict[TeamMember.__table__.columns.keys()[index.column()]] = value
        tm = TeamMemberDbSchema.model_validate(tm_dict)
        upsert_team_members([tm])

        self.dataChanged.emit(index, index)
        return True

    def removeRow(self, row):
        if self.insert_row is not None and row + 1 == self.rowCount():
            self.insert_row = None
        else:
            db_id = self.data(self.createIndex(row, 0))
            with db_session() as db:
                stmt = delete(TeamMember).where(TeamMember.id == db_id)
                db.execute(stmt)
                db.commit()

        self.layoutChanged.emit()
        return True

    def insertRow(self, row):
        self.insert_row = {}
        self.layoutChanged.emit()
        return True


class TeamMemberTableGroup(QGroupBox):
    def __init__(self, parent: QWidget):
        super().__init__(title="Członkowie zespołu orzekającego", parent=parent)
        self.team_member_tab_container = parent
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)

        self.table_model = TeamMemberTableModel()

        self.table = QTableView()
        self.table.clicked.connect(self.row_selected_event)
        self.table.setModel(self.table_model)
        self.table.resizeColumnsToContents()
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.hideColumn(0)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)

        layout.addWidget(self.table)

    def row_selected_event(self, item, **kwargs):
        footer_container = (
            self.team_member_tab_container.settings_container.content_container.main_body_container.footer_container
        )
        footer_container.settings_footer_container.footer_team_members_container.remove_selected_member_btn.setEnabled(
            True
        )
