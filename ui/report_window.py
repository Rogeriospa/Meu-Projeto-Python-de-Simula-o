from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

print("🚀 REPORT WINDOW LIMPO CARREGADO")


class ReportWindow(QWidget):
    def __init__(self, report):
        super().__init__()

        print("📊 REPORT RECEBIDO:", report)

        # 🔥 FORÇA uma janela totalmente limpa
        self.setLayout(None)

        self.setWindowTitle("Relatório")
        self.resize(500, 400)

        self.setStyleSheet("""
                           background-color: white;
                           color: black;
                           """)  # Estilo claro para o relatório

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Título
        title = QLabel("📊 RELATÓRIO DA PERFURAÇÃO")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: black;")
        layout.addWidget(title)

        #self.setStyleSheet("background-color: yellow;")

        # Texto completo (SEM widgets extras)
        texto = f"""
Total: {report['total']}

Pressure:
Média: {report['pressure']['media']:.2f}
Max: {report['pressure']['max']:.2f}
Min: {report['pressure']['min']:.2f}

Temperature:
Média: {report['temperature']['media']:.2f}
Max: {report['temperature']['max']:.2f}
Min: {report['temperature']['min']:.2f}

Flow:
Média: {report['flow']['media']:.2f}
Max: {report['flow']['max']:.2f}
Min: {report['flow']['min']:.2f}

Profundidade final: {report['profundidade_final']:.2f}
"""

        label = QLabel(texto)
        label.setAlignment(Qt.AlignTop)
        layout.addWidget(label)