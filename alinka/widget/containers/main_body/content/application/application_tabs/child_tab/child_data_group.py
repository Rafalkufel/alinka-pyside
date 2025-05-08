from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QGroupBox

from alinka.schemas import DocumentData
from alinka.widget.components import LabeledInputComponent


class ChildDataGroupContainer(QGroupBox):
    def __init__(self, parent):
        super().__init__(title="Uczeń", parent=parent)
        layout = QGridLayout(self)
        layout.setAlignment(Qt.AlignTop)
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

    def clear(self) -> None:
        self.child_name_nom.clear()
        self.child_name_gen.clear()
        self.birth_place.clear()
        self.pesel.clear()
        self.address.clear()
        self.town.clear()
        self.postal_code.clear()
        self.post.clear()

    def populate_data(self, document_data: DocumentData) -> None:
        child = document_data.child
        self.child_name_nom.text = child.full_name
        self.child_name_gen.text = child.full_name_gen
        self.birth_place.text = child.birth_place
        self.pesel.text = child.pesel
        self.address.text = child.address
        self.town.text = child.town
        self.postal_code.text = child.postal_code
        self.post.text = child.post
