"""
Interface gráfica principal (Dashboard).
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QFont # 👈 ADICIONE ISSO

# Relatório
from report.report_generator import generate_report
from ui.report_window import ReportWindow

# Módulos do sistema
from simulation.drilling_simulator import DrillingSimulator
from visualization.plot_2d import LivePlotCanvas
from visualization.well_view import get_well_visual
from ml.kick_detection import KickDetector
from database.db import create_db, insert_data


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        # =========================
        # CONFIG INICIAL
        # =========================
        self.setWindowTitle("RELATÓRIO TESTE 123")
        create_db()

        # =========================
        # LAYOUT PRINCIPAL
        # =========================
        layout = QHBoxLayout()
        self.setLayout(layout)

        # =========================
        # SIDEBAR
        # =========================
        sidebar = QVBoxLayout()

        # STATUS
        self.status = QLabel()
        self.status.setAlignment(Qt.AlignCenter)
        self.set_status_style("parado")
        sidebar.addWidget(self.status)

        # INPUT
        self.depth_input = QLineEdit()

        #Centralizar o texto
        self.depth_input.setAlignment(Qt.AlignCenter)

        # Placeholder 
        self.depth_input.setPlaceholderText("Profundidade final")

        # 🔥 AUMENTA FONTE (forma correta)
        font = QFont()
        font.setPointSize(16) # aumenta aqui (16, 18, 20...)
        font.setBold(True)
        self.depth_input.setFont(font)

        #self.depth_input.setAlignment(Qt.AlignCenter)

        # Estilo (fonte maior + visual melhor)
        self.depth_input.setStyleSheet("""
                                       background-color: #1E!E!E;
                                       border: 1px solid #333;
                                       padding: 8px;
                                       fonte-size: 24px;
                                       fonte-weight: bold;
                                       color: white;
                                       """)

        sidebar.addWidget(self.depth_input)

        # BOTÕES
        btn_start = QPushButton("Iniciar")
        btn_start.clicked.connect(self.start)
        sidebar.addWidget(btn_start)

        btn_stop = QPushButton("Parar")
        btn_stop.clicked.connect(self.stop)
        sidebar.addWidget(btn_stop)

        btn_reset = QPushButton("Reiniciar")
        btn_reset.clicked.connect(self.reset)
        sidebar.addWidget(btn_reset)

        btn_report = QPushButton("Relatório")
        btn_report.clicked.connect(self.show_report)
        sidebar.addWidget(btn_report)

        # ALERTA
        self.alert = QLabel("Sistema OK")
        self.alert.setAlignment(Qt.AlignCenter)
        self.alert.setStyleSheet(self.get_alert_style("normal"))
        sidebar.addWidget(self.alert)

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        sidebar_widget.setFixedWidth(250)

        layout.addWidget(sidebar_widget)

        # =========================
        # ÁREA CENTRAL
        # =========================
        center_layout = QVBoxLayout()

        # ===== CARDS =====
        cards_layout = QHBoxLayout()

        self.card_pressure = QLabel("Pressure\n0")
        self.card_temperature = QLabel("Temperature\n0")
        self.card_flow = QLabel("Flow\n0")

        for card in [self.card_pressure, self.card_temperature, self.card_flow]:
            card.setAlignment(Qt.AlignCenter)
            card.setStyleSheet(self.get_card_style())
            cards_layout.addWidget(card)

        center_layout.addLayout(cards_layout)

        # ===== GRÁFICO + POÇO =====
        main_content = QHBoxLayout()

        self.canvas = LivePlotCanvas()
        left_layout = QVBoxLayout()
        left_layout.addWidget(self.canvas)

        self.well = QLabel("")
        self.well.setAlignment(Qt.AlignCenter)

        right_layout = QVBoxLayout()
        right_layout.addWidget(self.well)

        main_content.addLayout(left_layout, 3)
        main_content.addLayout(right_layout, 1)

        center_layout.addLayout(main_content)

        # ===== LOG =====
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        center_layout.addWidget(self.log)

        layout.addLayout(center_layout)

        # =========================
        # LÓGICA
        # =========================
        self.sim = None
        self.data = []
        self.ml = KickDetector()

        self.timer = QTimer()
        self.timer.timeout.connect(self.loop)

        # ALERTA PISCANTE
        self.blink = False
        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.blink_alert)

        # =========================
        # TEMA GLOBAL
        # =========================
        self.setStyleSheet("""
            QWidget {
                background-color: #121212;
                color: #E0E0E0;
            }

            QPushButton {
                background-color: #1E88E5;
                color: white;
                padding: 6px;
            }

            QPushButton:hover {
                background-color: #1565C0;
            }
        """)

    # =========================
    # ESTILOS
    # =========================

    def get_card_style(self):
        return """
            background-color: #1E1E1E;
            padding: 20px;
            border-radius: 10px;
            font-size: 26px;
            font-weight: bold;
            border: 2px solid #00C853;
            color: white;
        """

    def get_alert_style(self, status):
        if status == "normal":
            return "background-color:#222;color:green;font-size:18px;font-weight:bold;"
        elif status == "alert":
            return "background-color:#222;color:red;font-size:18px;font-weight:bold;"
        else:
            return "background-color:#222;color:white;font-size:18px;font-weight:bold;"

    # =========================
    # STATUS
    # =========================

    def set_status_style(self, status):
        if status == "rodando":
            self.status.setText("Status: Rodando")
            self.status.setStyleSheet("background:#1E1E1E;color:#00E676;font-size:18px;")
        else:
            self.status.setText("Status: Parado")
            self.status.setStyleSheet("background:#1E1E1E;color:red;font-size:18px;")

    # =========================
    # CONTROLES
    # =========================

    def start(self):
        # 🔥 pega o valor do input
        depth_text = self.depth_input.text().strip()

        # ❌ se estiver vazio
        if not depth_text:
            QMessageBox.warning(
                self,
                "Campo obrigatório",
                "⚠️ Informe a profundidade para iniciar a simulação!"
            )
            return # 🔥 PARA AQUI
            
            # ❌ inválido
        try:
                max_depth = float(depth_text)
        except ValueError:
                QMessageBox.Warning(
                    self,
                    "valor inválido",
                    "⚠️ Digite apenas números (ex: 1000)"
                )
                return # 🔥 PARA AQUI
            
        # ✔ só chega aqui se estiver tudo certo   
        print("MAX_DEPTH:", max_depth) # DEBUG

        #max_depth = float(self.depth_input.text() or 1000)
        if self.sim is None:
            self.sim = DrillingSimulator(max_depth) 
        
        # iniciar timer
        self.timer.start(500)

        # atualizar status
        self.set_status_style("rodando")

    def stop(self):
        self.timer.stop()
        self.set_status_style("parado")

    def reset(self):
        self.timer.stop()

        if self.data:
            report = generate_report(self.data)
            print("Relatório final:", report)
 
        # AGORA LIMPA TUDO
        self.sim = None
        self.data = []

        self.canvas.update_plot([])
        self.well.setText("")
        self.log.clear()

        self.reset_cards()
        self.set_status_style("parado")

        self.blink_timer.stop()
        self.alert.setText("Sistema resetado")

    # =========================
    # LOOP
    # =========================

    def loop(self):
        if self.sim is None:
            return

        step = self.sim.step()

        if step is None:
            self.stop()
            return

        self.data.append(step)
        insert_data(step)

        self.canvas.update_plot(self.data)
        self.well.setText(get_well_visual(step["depth"], self.sim.max_depth))

        # CARDS
        self.card_pressure.setText(f"Pressure\n{step['pressure']:.2f}")
        self.card_temperature.setText(f"Temperature\n{step['temperature']:.2f}")
        self.card_flow.setText(f"Flow\n{step['flow_rate']:.2f}")

        if step["pressure"] > 1200:
            self.card_pressure.setStyleSheet("background:#2a0000;color:red;font-size:26px;")
        else:
            self.card_pressure.setStyleSheet(self.get_card_style())

        # ML
        self.ml.train(self.data)
        result = self.ml.predict(step)

        if result.lower() == "kick":
            if not self.blink_timer.isActive():
                self.blink_timer.start(300)

            self.alert.setText("⚠️ ALERTA: Kick Detectado!")
            self.add_log(f"⚠️ Kick em {step['depth']:.2f}")

        elif result.lower() == "normal":
            self.blink_timer.stop()
            self.alert.setText("✔️ Operação Normal")
            self.alert.setStyleSheet(self.get_alert_style("normal"))

        else:
            self.alert.setText("Monitorando...")
            self.alert.setStyleSheet(self.get_alert_style("idle"))

    # =========================
    # ALERTA PISCANTE
    # =========================

    def blink_alert(self):
        self.blink = not self.blink

        if self.blink:
            self.alert.setStyleSheet("background:red;color:white;font-size:18px;")
        else:
            self.alert.setStyleSheet("background:#222;color:red;font-size:18px;")

    # =========================
    # UTIL
    # =========================

    def reset_cards(self):
        for card in [self.card_pressure, self.card_temperature, self.card_flow]:
            card.setStyleSheet(self.get_card_style())

        self.card_pressure.setText("Pressure\n0")
        self.card_temperature.setText("Temperature\n0")
        self.card_flow.setText("Flow\n0")

    def add_log(self, msg):
        self.log.append(msg)

    def show_report(self):
        print(">>> ABRINDO RELATÓRIO") # DEBUG

        if not self.data:
            self.add_log("⚠️ Sem dados!")
            return

        report = generate_report(self.data)

        print("RELATÓRIO GERADO:", report) # DEBUG

        #if not report:
            #self.add_log("Erro ao gerar relatório")
            #return

        self.report_window = ReportWindow(report)
        self.report_window.show()