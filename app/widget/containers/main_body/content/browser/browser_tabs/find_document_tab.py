from PySide2.QtWidgets import QVBoxLayout, QWidget
from PySide2.QtCore import QAbstractTableModel
from widget.components import LabeledInputComponent
# from schemas import PersonalData
# from widget.containers.main_body.content.application.application_tabs.applicants_tab.applicant_data_group import (
#     ApplicantDataGroup,
# )

# class (Q)


class FindDocumentTabContainer(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        pass
        # self.find_by_input = LabeledInputComponent("Szukaj", self)

        # self.table_model = QSqlTableModel()
        # self.table_model.setTable("decision")

        # layout.addWidget(self.find_by_input)
