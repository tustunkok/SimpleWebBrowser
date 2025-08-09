import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QToolBar, QLineEdit
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QAction

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini Python Browser")
        self.resize(1000, 700)

        self.browser = QWebEngineView()
        self.browser.setUrl("https://www.google.com")
        self.setCentralWidget(self.browser)

        # Toolbar
        toolbar = QToolBar()
        self.addToolBar(toolbar)

        back_btn = QAction("Back", self)
        back_btn.triggered.connect(self.browser.back)
        toolbar.addAction(back_btn)

        forward_btn = QAction("Forward", self)
        forward_btn.triggered.connect(self.browser.forward)
        toolbar.addAction(forward_btn)

        reload_btn = QAction("Reload", self)
        reload_btn.triggered.connect(self.browser.reload)
        toolbar.addAction(reload_btn)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.load_url)
        toolbar.addWidget(self.url_bar)

        self.browser.urlChanged.connect(self.update_url_bar)

    def load_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "http://" + url
        self.browser.setUrl(url)

    def update_url_bar(self, qurl):
        self.url_bar.setText(qurl.toString())

app = QApplication(sys.argv)
window = Browser()
window.show()
sys.exit(app.exec_())
