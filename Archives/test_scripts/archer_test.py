import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt6.QtCore import Qt

class ArcherTestGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('ARCHER SWARM 2.0 - Test')
        self.setGeometry(100, 100, 800, 600)
        
        central = QWidget()
        layout = QVBoxLayout()
        
        label = QLabel('ARCHER is Running!\n\nServices Connected:\n? Backend (8000)\n? ChromaDB (8001)\n? Ollama')
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet('font-size: 24px; padding: 50px;')
        
        layout.addWidget(label)
        central.setLayout(layout)
        self.setCentralWidget(central)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ArcherTestGUI()
    window.show()
    sys.exit(app.exec())
