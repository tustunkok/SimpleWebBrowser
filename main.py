import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QToolBar, QLineEdit, QTabWidget, QWidget, QVBoxLayout, QFileDialog, QProgressDialog
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QAction
from PySide6.QtCore import QUrl


class CustomWebEngineView(QWebEngineView):
    def __init__(self, parent=None, tab_widget=None):
        super().__init__(parent)
        self.tab_widget = tab_widget

    def createWindow(self, _type):
        # Create a new tab with a new browser view
        new_browser = CustomWebEngineView(tab_widget=self.tab_widget)
        idx = self.tab_widget.addTab(new_browser, "New Tab")
        self.tab_widget.setCurrentIndex(idx)
        return new_browser

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini Python Browser")
        self.resize(1000, 700)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.setCentralWidget(self.tabs)

        self.add_new_tab(QUrl("https://www.google.com"), "Home")

        # Toolbar
        toolbar = QToolBar()
        self.addToolBar(toolbar)

        back_btn = QAction("Back", self)
        back_btn.triggered.connect(lambda: self.current_browser().back())
        toolbar.addAction(back_btn)

        forward_btn = QAction("Forward", self)
        forward_btn.triggered.connect(lambda: self.current_browser().forward())
        toolbar.addAction(forward_btn)

        reload_btn = QAction("Reload", self)
        reload_btn.triggered.connect(lambda: self.current_browser().reload())
        toolbar.addAction(reload_btn)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.load_url)
        toolbar.addWidget(self.url_bar)

        self.tabs.currentChanged.connect(self.update_url_bar_from_tab)

    def add_new_tab(self, qurl=None, label="New Tab"):
        browser = CustomWebEngineView(tab_widget=self.tabs)
        browser.setUrl(qurl or QUrl("https://www.google.com"))
        browser.urlChanged.connect(self.update_url_bar)
        browser.page().profile().downloadRequested.connect(self.handle_download)
        idx = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(idx)

    def current_browser(self):
        return self.tabs.currentWidget()

    def load_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "http://" + url
        self.current_browser().setUrl(QUrl(url))

    def update_url_bar(self, qurl):
        self.url_bar.setText(qurl.toString())
        self.tabs.setTabText(self.tabs.currentIndex(), qurl.host() or "New Tab")

    def update_url_bar_from_tab(self, idx):
        browser = self.tabs.widget(idx)
        if browser:
            self.url_bar.setText(browser.url().toString())

    def close_tab(self, idx):
        if self.tabs.count() > 1:
            self.tabs.removeTab(idx)

    def handle_download(self, download):
        suggested_name = download.downloadFileName()
        path, _ = QFileDialog.getSaveFileName(self, "Save File", suggested_name)
        if path:
            from os.path import dirname, basename
            download.setDownloadDirectory(dirname(path))
            download.setDownloadFileName(basename(path))
            download.accept()

            # Show progress dialog
            progress = QProgressDialog(f"Downloading {suggested_name}...", "Cancel", 0, 100, self)
            progress.setWindowTitle("Download Progress")
            progress.setValue(0)
            progress.setAutoClose(True)
            progress.setAutoReset(True)
            progress.show()

            def update_progress():
                total = download.totalBytes()
                received = download.receivedBytes()
                percent = int(received * 100 / total) if total > 0 else 0
                progress.setValue(percent)
                QApplication.processEvents()

            # Use the signals for bytes changed
            download.receivedBytesChanged.connect(update_progress)
            download.totalBytesChanged.connect(update_progress)
            download.finished.connect(progress.close)
            progress.canceled.connect(download.cancel)

app = QApplication(sys.argv)
window = Browser()
window.show()
sys.exit(app.exec())