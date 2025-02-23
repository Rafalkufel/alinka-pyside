from PySide2.QtWidgets import QTabWidget, QWidget
from widget.containers.main_body.content.browser.browser_tabs import FindDocumentTabContainer


class BrowserContainer(QTabWidget):
    def __init__(self, parent: QWidget, visible: bool = False):
        super().__init__(parent)
        self.find_document_container = FindDocumentTabContainer(self)

        self.addTab(self.find_document_container, "Szukaj dokumentu")


        if not visible:
            self.setVisible(visible)
