from PySide6.QtWidgets import *

class ReportWindow(QWidget):
    def __init__(self, report):
        super().__init__()

        self.setWindowTitle("Relatório de Perfuração")

        layout = QVBoxLayout()

        for key, value in report.items():
            label = QLabel(f"{key}: {value:.2f}" if isinstance(value, float) else f"{key}: {value}")
            label.setStyleSheet("font-size: 16px; padding: 5px;")
            layout.addWidget(label)

        self.setLayout(layout)