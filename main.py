"""
Arquivo principal do aplicativo.
Responsável por iniciar a interface gráfica(Qt).
"""

import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow

# Cria aplicação Qt
app = QApplication(sys.argv)

# Estilo visual (dark mode profissional)
app.setStyleSheet("""
                  QWidget { background:#lelele; color:white; }
                  QPushButton { background:#444; padding:8px; border-radius:5px; }
                  QPushButton:hover { background:#666; }
                  QLineEdit {background:#2a2a2a; padding:5px; }
                  QLabel { font_size:12px; }
                  """)

# Cria e exibe janela principal
window = MainWindow()
window.show()

# Loop principal da aplicação
sys.exit(app.exec())