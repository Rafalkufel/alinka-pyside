from PySide6.QtWidgets import QHBoxLayout, QStackedWidget, QVBoxLayout, QWidget

from alinka.constants.common import INVALID_FORM_MESSAGE, INVALID_TAB_TOOLTIP_MESSAGE
from alinka.db.queries import get_support_center_data
from alinka.schemas import DocumentData, SupportCenterData
from alinka.widget.components import ValidationMixin
from alinka.widget.custom_tabbar import StepperTabBar, ValidationTabBar
from alinka.widget.toast import show_validation_error

from .application_tabs import (
    ApplicantsTabContainer,
    ApplicationTabContainer,
    ChildDataTabContainer,
    MeetingTabContainer,
    SchoolTabContainer,
)


class ApplicationContainer(ValidationMixin, QWidget):
    def __init__(self, parent: QWidget, content_container, visible: bool = False):
        super().__init__(parent)
        self.content_container = content_container
        self.id = None
        self._stepper = StepperTabBar(self)
        self._stack = QStackedWidget(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        stepper_row = QHBoxLayout()
        stepper_row.setContentsMargins(0, 0, 0, 0)
        stepper_row.addStretch(1)
        stepper_row.addWidget(self._stepper)
        stepper_row.addStretch(1)

        layout.addLayout(stepper_row)
        layout.addWidget(self._stack)

        # Track invalid tabs persistently
        self._invalid_tabs = set()

        # Track which tabs have been visited/interacted with
        # Only validate tabs that have been visited to avoid errors on pristine tabs
        self._visited_tabs = set()

        self.child_tab_container = ChildDataTabContainer(self)
        self.school_tab_container = SchoolTabContainer(self)
        self.applicants_tab_container = ApplicantsTabContainer(self)
        self.application_tab_container = ApplicationTabContainer(self)
        self.meeting_tab_container = MeetingTabContainer(self)

        self._add_step("Uczeń", self.child_tab_container)
        self._add_step("Szkoła", self.school_tab_container)
        self._add_step("Wnioskodawcy", self.applicants_tab_container)
        self._add_step("Wniosek", self.application_tab_container)
        self._add_step("Zespół", self.meeting_tab_container)
        self.setCurrentIndex(0)

        # Mark the first tab as visited since user starts there
        self._visited_tabs.add(0)

        self.previous_tab_index = self.currentIndex()
        self._stepper.currentChanged.connect(self._sync_stack)
        self._stepper.currentChanged.connect(self.validate_previous_tab)
        self._stepper.currentChanged.connect(self.update_breadcrumb)
        self.setVisible(visible)

        self.containers = [
            self.child_tab_container,
            self.school_tab_container,
            self.applicants_tab_container,
            self.application_tab_container,
            self.meeting_tab_container,
        ]

        self._update_stepper_width()

    def _add_step(self, label: str, widget: QWidget) -> None:
        self._stepper.addTab(label)
        self._stack.addWidget(widget)

    def _update_stepper_width(self) -> None:
        total_width = 0
        for index in range(self._stepper.count()):
            total_width += self._stepper.tabSizeHint(index).width()
        self._stepper.setFixedWidth(total_width)

    def _sync_stack(self, index: int) -> None:
        self._stack.setCurrentIndex(index)

    def count(self) -> int:
        return self._stack.count()

    def currentIndex(self) -> int:
        return self._stack.currentIndex()

    def setCurrentIndex(self, index: int) -> None:
        self._stack.setCurrentIndex(index)
        self._stepper.setCurrentIndex(index)

    def tabText(self, index: int) -> str:
        return self._stepper.tabText(index)

    @property
    def is_valid(self) -> bool:
        return all(tab.is_valid for tab in self.containers)

    @property
    def error_message(self) -> str | None:
        if not all(tab.is_valid for tab in self.containers):
            return INVALID_FORM_MESSAGE
        else:
            return None

    def clear_validation_state(self) -> None:
        """Clear validation error messages and field highlighting.

        Note: This does not clear tab-level validation state (red tabs with icon).
        Tab validation state is only cleared when tabs actually become valid
        or when the form is reset.
        """
        header_container = self.content_container.main_body_container.header_container
        header_container.clear_message()
        # Don't clear invalid tab styling here - let validate() handle it

        for c in self.containers:
            c.clear_validation_state()

    def update_breadcrumb(self, index: int):
        """Update breadcrumb when tab changes"""
        header_container = self.content_container.main_body_container.header_container
        tab_name = self.tabText(index)
        header_container.set_breadcrumb(f"Utwórz dokument > {tab_name}")

    def validate_previous_tab(self, new_index: int) -> None:
        """Validate the previous tab when switching tabs.

        Only validates tabs that have been visited. This prevents showing
        validation errors on tabs the user hasn't interacted with yet.
        """
        # Mark the new tab as visited
        self._visited_tabs.add(new_index)

        # Only validate the previous tab if it has been visited
        if self.previous_tab_index in self._visited_tabs:
            previous_tab = self._stack.widget(self.previous_tab_index)

            if not previous_tab.validate():
                tab_name = self.tabText(self.previous_tab_index)
                self._invalid_tabs.add(self.previous_tab_index)
                self._update_invalid_tabs_display()

                show_validation_error(self, INVALID_FORM_MESSAGE, tab_names=[tab_name])
            else:
                self._invalid_tabs.discard(self.previous_tab_index)
                self._update_invalid_tabs_display()

                if not self._invalid_tabs:
                    header_container = self.content_container.main_body_container.header_container
                    header_container.clear_message()

        # Don't validate the new tab automatically - let the user fill it first
        # Validation will occur when they try to move to another tab or submit

        self.previous_tab_index = new_index

    def _update_invalid_tabs_display(self) -> None:
        """Update the visual display of invalid tabs"""
        invalid_list = sorted(list(self._invalid_tabs))

        custom_tab_bar = self._stepper
        if isinstance(custom_tab_bar, (ValidationTabBar, StepperTabBar)):
            custom_tab_bar.set_invalid_tabs(invalid_list)

        # Update tooltips
        for index in range(self.count()):
            if index in self._invalid_tabs:
                tooltip = INVALID_TAB_TOOLTIP_MESSAGE
                custom_tab_bar.setTabToolTip(index, tooltip)
            else:
                custom_tab_bar.setTabToolTip(index, "")

    def finish_application_flow(self) -> None:
        """
        When application flow is finished (either by generating documents or cancelling)
        we should prepare the form for a new application.
        """
        self.clear()
        self.setCurrentIndex(0)
        self.clear_validation_state()

    def mark_invalid_tabs(self, invalid_indices: list[int]) -> None:
        """Mark tabs as invalid using custom tab bar painting"""
        self._invalid_tabs = set(invalid_indices)
        self._update_invalid_tabs_display()

    def clear_invalid_tabs(self) -> None:
        """Clear invalid state from all tabs"""
        self._invalid_tabs.clear()
        self._update_invalid_tabs_display()

    def validate(self) -> bool:
        # First validate all tabs
        validation_results = [tab.validate() for tab in self.containers]

        if not all(validation_results):
            # Collect all invalid tab names and indices
            invalid_tabs = []
            invalid_indices = []
            for index, (_, is_valid) in enumerate(zip(self.containers, validation_results)):
                if not is_valid:
                    tab_name = self.tabText(index)
                    invalid_tabs.append(tab_name)
                    invalid_indices.append(index)

            self.mark_invalid_tabs(invalid_indices)

            show_validation_error(self, self.error_message, tab_names=invalid_tabs)
            return False
        else:
            self.clear_invalid_tabs()
            return True

    @property
    def document_data(self) -> DocumentData:
        support_center_data = get_support_center_data()
        support_center_data = SupportCenterData(**support_center_data.model_dump())

        return DocumentData(
            id=1,
            file_no=self.child_tab_container.general_data_group.file_no.text,
            decision_no=self.child_tab_container.general_data_group.decision_no.text,
            child=self.child_tab_container.child_data,
            school=self.school_tab_container.school_data,
            applicants=self.applicants_tab_container.applicants,
            is_first_parent_address_different=self.applicants_tab_container.is_first_parent_address_different,
            is_second_parent_address_different=self.applicants_tab_container.is_second_parent_address_different,
            issue=self.application_tab_container.issue,
            period=self.application_tab_container.period,
            reasons=self.application_tab_container.reasons,
            activity_form=self.application_tab_container.activity_form,
            application_no=self.child_tab_container.general_data_group.decision_no.text,
            application_date=self.application_tab_container.application_date.date_input.date().toPython(),
            meeting_data=self.meeting_tab_container.meeting_data,
            support_center=support_center_data,
        )

    def populate_application_form(self, document_data: DocumentData) -> None:
        self.child_tab_container.populate_data(document_data)
        self.applicants_tab_container.populate_data(document_data)

    def clear(self):
        self.child_tab_container.clear()
        self.school_tab_container.clear()
        self.applicants_tab_container.clear()
        self.application_tab_container.clear()
        self.meeting_tab_container.clear()
        self.id = None
        self.clear_invalid_tabs()
        # Reset visited tabs - only first tab (index 0) is visited initially
        self._visited_tabs = {0}
