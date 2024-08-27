import os

from PySide2.QtGui import QIcon
from PySide2.QtWidgets import QLabel, QLineEdit, QMainWindow, QPushButton, QWidget, QHBoxLayout, QFrame, QVBoxLayout, QGroupBox, QTabWidget, QGridLayout, QComboBox, QCheckBox
from PySide2.QtCore import QSize
from schemas import DecisionDbSchema, ChildData, SchoolData, SchoolDBSchema, PersonalData
from tests.fixtures import decision_data as decission_fixture
from widget.actions import generate_and_save_decision
from constants.common import SchoolTypes
from db.queries import filter_schools_by_type, get_school_by_name


class LabeledInputComponent(QFrame):
    def __init__(self, text, parent, min_length: int | None=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        label = QLabel(text=text, parent=self)
        self.line_edit = QLineEdit(self)
        if min_length:
            self.line_edit.setMinimumWidth(min_length)
        layout.addWidget(label)
        layout.addWidget(self.line_edit)

    @property
    def text(self) -> str:
        return self.line_edit.text()

    def clear(self) -> None:
        self.line_edit.clear()


class SidebarMenuContainer(QFrame):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        search_child_btn = QPushButton("Wyszukaj dziecko", self)
        layout.addWidget(search_child_btn)
        create_documents_btn = QPushButton("Utwórz dokument", self)
        layout.addWidget(create_documents_btn)
        settings_btn = QPushButton("Ustawienia", self)
        layout.addWidget(settings_btn)


class SidebarMenu(QFrame):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        main_container = SidebarMenuContainer(self)
        layout.addWidget(main_container)


class ChildDataGroupContainer(QGroupBox):
    def __init__(self, parent):
        super().__init__(title="Uczeń", parent=parent)
        layout = QGridLayout(self)
        self.child_name_nom = LabeledInputComponent("Imię i nazwisko", self, 200)
        self.child_name_gen = LabeledInputComponent("Imię i nazwisko (dopełniacz)", self, 200)
        layout.addWidget(self.child_name_nom, 0, 0)
        layout.addWidget(self.child_name_gen, 0, 1)

        self.birth_place = LabeledInputComponent("Miejsce urodzenia", self)
        self.pesel = LabeledInputComponent("PESEL", self)
        layout.addWidget(self.birth_place, 1, 0)
        layout.addWidget(self.pesel, 1, 1)

        self.address = LabeledInputComponent("Adres", self)
        self.town = LabeledInputComponent("Miejscowość", self)
        layout.addWidget(self.address, 2, 0)
        layout.addWidget(self.town, 2, 1)

        self.postal_code = LabeledInputComponent("Kod pocztowy", self)
        self.post = LabeledInputComponent("Poczta", self)
        layout.addWidget(self.postal_code, 3, 0)
        layout.addWidget(self.post, 3, 1)



class SchoolDataGroupContainer(QGroupBox):
    def __init__(self, parent):
        super().__init__(title="Szkoła", parent=parent)
        layout = QVBoxLayout(self)
        school_type_frame = QFrame(self)
        school_type_frame_layout = QVBoxLayout(school_type_frame)
        
        school_type_label = QLabel("Rodzaj Szkoły", school_type_frame)
        self.school_type = QComboBox(school_type_frame)
        self.school_type.setMinimumWidth(300)
        self.school_type.addItems(SchoolTypes.values())
        self.school_type.currentTextChanged.connect(self.populate_school_cb)
        school_type_frame_layout.addWidget(school_type_label)
        school_type_frame_layout.addWidget(self.school_type)

        school_frame = QFrame(self)
        school_frame_layout = QVBoxLayout(school_frame)
        school_label = QLabel("Szkoła", school_frame)
        self.school = QComboBox(school_frame)
        school_frame_layout.addWidget(school_label)
        school_frame_layout.addWidget(self.school)

        school_klass_profession_frame = QFrame(self)
        school_klass_profession_frame_layout = QHBoxLayout(school_klass_profession_frame)
        school_klass_profession_frame_layout.setContentsMargins(0,0,0,0)

        self.student_frame = QFrame(school_klass_profession_frame)
        self.student_frame_layout = QVBoxLayout(self.student_frame)
        self.student_label = QLabel("Uczeń", self.student_frame)
        self.student_checkbox = QCheckBox(self.student_frame)
        self.student_frame_layout.addWidget(self.student_label)
        self.student_frame_layout.addWidget(self.student_checkbox)
        
        self.school_klass = LabeledInputComponent("Klasa", school_klass_profession_frame)
        self.school_profession = LabeledInputComponent("Zawód", school_klass_profession_frame)

        school_klass_profession_frame_layout.addWidget(self.student_frame)
        school_klass_profession_frame_layout.addWidget(self.school_klass)
        school_klass_profession_frame_layout.addWidget(self.school_profession)

        layout.addWidget(school_type_frame)
        layout.addWidget(school_frame)
        layout.addWidget(school_klass_profession_frame)

    def populate_school_cb(self):
        """On change selected school type we should clean item of school dropdown"""
        selected_school_type = self.school_type.currentText()
        self.school.clear()
        schools = filter_schools_by_type(selected_school_type)
        self.school.addItems([school.school_name for school in schools])


class ChildDataTabContainer(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self.child_data_group = ChildDataGroupContainer(self)
        self.school_data_group = SchoolDataGroupContainer(self)

        layout.addWidget(self.child_data_group)
        layout.addWidget(self.school_data_group)

    @property
    def child_data(self) -> ChildData:
        return ChildData(
            pesel=self.child_data_group.pesel.text,
            address=self.child_data_group.address.text,
            town=self.child_data_group.town.text,
            post=self.child_data_group.post.text,
            postal_code=self.child_data_group.postal_code.text,
            full_name=self.child_data_group.child_name_nom.text,
            full_name_gen=self.child_data_group.child_name_gen.text,
            birth_place=self.child_data_group.birth_place.text,
            klass=self.school_data_group.school_klass.text,
            profession=self.school_data_group.school_profession.text,
            student=self.school_data_group.student_checkbox.isChecked()
        )

    @property
    def school_data(self) -> SchoolData:
        selected_school_name = self.school_data_group.school.currentText()
        school: SchoolDBSchema = get_school_by_name(selected_school_name)
        return SchoolData(
            address=school.school_address,
            town=school.school_town,
            postal_code=school.school_postal_code,
            post=school.school_post,
            school_name=school.school_name,
            school_type=school.school_type,
            parent_organisation=school.school_parent_organisation
        )

class ApplicantDataGroup(QGroupBox):
    def __init__(self, title: str, parent: QWidget, checkbox_description:str, initial_height: int):
        super().__init__(title=title, parent=parent)
        self.setFixedHeight(initial_height)
        layout = QGridLayout(self)
        self.full_name = LabeledInputComponent("Imię i nazwisko", self, 200)
        self.full_name_gen = LabeledInputComponent("Imię i nazwisko (dopełniacz)", self, 200)
        layout.addWidget(self.full_name, 0, 0)
        layout.addWidget(self.full_name_gen, 0, 1)

        address_checkbox_frame = QFrame(self)
        address_checkbox_frame_layout = QVBoxLayout(address_checkbox_frame)
        address_checkbox_frame_layout.setContentsMargins(0,0,0,0)
        address_checkbox_label = QLabel(checkbox_description, address_checkbox_frame)
        self.address_checkbox = QCheckBox(address_checkbox_frame)
        address_checkbox_frame_layout.addWidget(address_checkbox_label)
        address_checkbox_frame_layout.addWidget(self.address_checkbox)
        layout.addWidget(address_checkbox_frame, 1, 0)

        self.address = LabeledInputComponent("Adres", self)
        self.town = LabeledInputComponent("Miejscowość", self)
        layout.addWidget(self.address, 2, 0)
        layout.addWidget(self.town, 2, 1)

        self.postal_code = LabeledInputComponent("Kod pocztowy", self)
        self.post = LabeledInputComponent("Poczta", self)
        layout.addWidget(self.postal_code, 3, 0)
        layout.addWidget(self.post, 3, 1)

    def clear(self) -> None:
        self.full_name.clear()
        self.full_name_gen.clear()
        self.address_checkbox.setChecked(False)
        self.address.clear()
        self.town.clear()
        self.postal_code.clear()
        self.post.clear()


class ApplicantsTabContainer(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self.applicant_1_data_group = ApplicantDataGroup(
            title="Wnioskodawca 1",
            parent=self,
            checkbox_description="Adres taki sam jak dziecka",
            initial_height=280
        )
        self.applicant_2_data_group = ApplicantDataGroup(
            title="Wnioskodawca 2",
            parent=self,
            checkbox_description="Adres taki sam jak pierwszego rodzica",
            initial_height=0
        )
        add_remove_applicant_btn = QPushButton("Dodaj/usuń wnioskodawcę")
        add_remove_applicant_btn.clicked.connect(self.toggle_applicant_2_group)
        layout.addWidget(self.applicant_1_data_group)
        layout.addWidget(self.applicant_2_data_group)
        layout.addWidget(add_remove_applicant_btn)

    def toggle_applicant_2_group(self):
        if self.applicant_2_data_group.height():
            self.applicant_2_data_group.clear()
            self.applicant_2_data_group.checkable = False
            self.applicant_2_data_group.setFixedHeight(0)
        else:
            self.applicant_2_data_group.checkable = True
            self.applicant_2_data_group.setFixedHeight(280)

    @property
    def applicant_1_data(self) -> PersonalData:
        pass

    @property
    def applicant_2_data(self) -> PersonalData:
        pass

    @property
    def address_child_checkbox(self) -> bool:
        pass

    @property
    def address_first_parent_checkbox(self) -> bool:
        pass


class SummaryTabContainer(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        button = QPushButton("Utwórz dokumenty", self)
        # self.button.clicked.connect(self.click_me)
        input_line = QLineEdit("Mock first name", self)
        result = QLabel("Wait for result...", self)
        layout.addWidget(button)
        layout.addWidget(input_line)
        layout.addWidget(result)


class ApplicationContainer(QTabWidget):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        # self.setMaximumHeight(600)
        child_tab_container = ChildDataTabContainer(self)
        applicants_tab_container = ApplicantsTabContainer(self)
        # application_tab_container = ...
        # meeting_tab_container = ...
        summary_tab_container = SummaryTabContainer(self)
        self.addTab(child_tab_container, "Uczeń")
        self.addTab(applicants_tab_container, "Wnioskodawcy")
        # self.addTab(application_tab_container, "Wniosek")
        # self.addTab(meeting_tab_container, "Zespół")
        self.addTab(summary_tab_container, "Podsumowanie")


class HeaderContainer(QFrame):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        # self.setFixedHeight(60)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        header_content = QLabel("Exemplary header content", self)
        layout.addWidget(header_content)


class MainBodyContainer(QFrame):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        application_container = ApplicationContainer(self)
        layout.addWidget(application_container)


class FooterContainer(QFrame):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        # self.setFixedHeight(60)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        header_content = QLabel("Exemplary footer content", self)
        layout.addWidget(header_content)


class MainBody(QFrame):
    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        header_container = HeaderContainer(self)
        main_body_container = MainBodyContainer(self)
        footer_container = FooterContainer(self)
        layout.addWidget(header_container)
        layout.addWidget(main_body_container)
        layout.addWidget(footer_container)


class CentralWidget(QWidget):
    def __init__(self, parent: QMainWindow):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(9,9,9,9)
        side_bar = SidebarMenu(self)
        main_body = MainBody(self)
        layout.addWidget(side_bar)
        layout.addWidget(main_body)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        icon = QIcon()
        icon.addFile(os.path.join("statics", "alinka.svg"))
        self.setWindowTitle("My App")
        
        central_widget = CentralWidget(self)
        layout = QHBoxLayout(self)
        layout.addWidget(central_widget)
        # self.setGeometry(100, 100, 1200, 800)
        self.setWindowIcon(icon)
        # self.ui_components()
        self.show()

    # def ui_components(self):
    #     self.central_widget = CentralWidget(self)


    # def click_me(self):
    #     decission_data = DecisionDbSchema(**decission_fixture)
    #     decission_data.child_full_name = self.input_line.text()
    #     decission_data.id = None
    #     generate_and_save_decision(decission_data, generate=True)
    #     self.result.setText("SUCCESS")
