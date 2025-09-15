"""
Flatline Dixie Mark I - Qt GUI
A simple PyQt5-based GUI for interacting with the Flatline Dixie security assistant.
"""
import sys
import os
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel
from PyQt5.QtCore import Qt
# Import the package module. When this file is executed directly (python flatline_dixie/gui.py)
# Python may not treat the project root as a package path, causing ModuleNotFoundError.
# Try a normal absolute import first, otherwise prepend the parent directory to sys.path
try:
    from flatline_dixie import chat
except ModuleNotFoundError:
    pkg_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if pkg_root not in sys.path:
        sys.path.insert(0, pkg_root)
    from flatline_dixie import chat

class FlatlineDixieGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Flatline Dixie Mark I - Security Assistant")
        self.resize(600, 400)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.title = QLabel("<b>Flatline Dixie Mark I</b>")
        self.layout.addWidget(self.title)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.layout.addWidget(self.output)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type a command (e.g., help, check_init)...")
        self.layout.addWidget(self.input)

        self.send_btn = QPushButton("Send")
        self.layout.addWidget(self.send_btn)

        self.input.returnPressed.connect(self.handle_input)
        self.send_btn.clicked.connect(self.handle_input)

        self.output.append("Welcome to Flatline Dixie Mark I! Type 'help' for commands.")

    def handle_input(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.output.append(f"<span style='color:blue;'>[You] &gt; {user_text}</span>")
        if user_text.lower() in ("exit", "quit"):
            self.output.append("Goodbye.")
            QApplication.quit()
            return
        response = chat.handle_input(user_text)
        self.output.append(f"<span style='color:green;'>[Dixie] &gt; {response}</span>")
        self.input.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = FlatlineDixieGUI()
    gui.show()
    sys.exit(app.exec_())
