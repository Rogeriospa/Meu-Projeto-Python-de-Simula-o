"""
Interface gráfica principal (Dashboard).
"""

#from playsound import playsound
from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer, Qt
from report.report_generator import generate_report
from ui.report_window import ReportWindow

# Importações dos módulos do sistema
from simulation.drilling_simulator import DrillingSimulator
from visualization.plot_2d import LivePlotCanvas
from visualization.well_view import get_well_visual
from ml.kick_detection import KickDetector
from database.db import create_db, insert_data


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        # Título da janela
        self.setWindowTitle("Drilling Simulator PRO")

        # Cria banco de dados (caso não exista)
        create_db()

        # =========================
        # LAYOUT PRINCIPAL (HORIZONTAL)
        # =========================
        layout = QHBoxLayout()
        self.setLayout(layout)

        # =========================
        # SIDEBAR (ESQUERDA)
        # =========================
        sidebar = QVBoxLayout()
        sidebar.setSpacing(10)

        # STATUS (inicial)
        self.status = QLabel("Status: Parado")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("""
            background-color: #1E1E1E;
            color: red;
            padding: 20px;
            border-radius: 10px;
            font-size: 20px;
            font-weight: bold;
        """)
        sidebar.addWidget(self.status)

        # INPUT DE PROFUNDIDADE
        self.depth_input = QLineEdit()
        self.depth_input.setPlaceholderText("Profundidade final")
        sidebar.addWidget(self.depth_input)

        # BOTÃO INICIAR
        btn_start = QPushButton("Iniciar")
        btn_start.clicked.connect(self.start)
        btn_start.setFixedHeight(35)
        sidebar.addWidget(btn_start)

        # BOTÃO PARAR
        btn_stop = QPushButton("Parar")
        btn_stop.clicked.connect(self.stop)
        btn_stop.setFixedHeight(35)
        sidebar.addWidget(btn_stop)

        # BOTÃO RESET
        btn_reset = QPushButton("Reiniciar")
        btn_reset.clicked.connect(self.reset)
        btn_reset.setFixedHeight(35)
        sidebar.addWidget(btn_reset)

        btn_report = QPushButton("Relatório")
        btn_report.clicked.connect(self.show_report)
        sidebar.addWidget(btn_report)

        # ALERTA DE KICK / STATUS DO SISTEMA
        self.alert = QLabel("Sistema OK")
        self.alert.setAlignment(Qt.AlignCenter)
        self.alert.setStyleSheet("""
            background-color: #222;
            color: white;
            padding: 12px;
            border-radius: 8px;
            font-size: 20px;
            font-weight: bold;
        """)
        sidebar.addWidget(self.alert)

        # Widget da sidebar
        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        sidebar_widget.setFixedWidth(250)

        layout.addWidget(sidebar_widget)

        # =========================
        # ÁREA CENTRAL
        # =========================
        center_layout = QVBoxLayout()

        # ===== CARDS (PRESSURE, TEMP, FLOW) =====
        cards_layout = QHBoxLayout()

        self.card_pressure = QLabel("Pressure\n0")
        self.card_temperature = QLabel("Temperature\n0")
        self.card_flow = QLabel("Flow\n0")

        for card in [self.card_pressure, self.card_temperature, self.card_flow]:
            card.setAlignment(Qt.AlignCenter)

            card.setStyleSheet("""
                background-color: #1A1A1A;
                padding: 20px;
                border-radius: 10px;
                font-size: 26px;
                font-weight: bold;
                border: 2px solid #00FFAA;
            """)

            cards_layout.addWidget(card)

        center_layout.addLayout(cards_layout)

        # ===== CONTEÚDO (GRÁFICO + POÇO) =====
        main_content = QHBoxLayout()

        # GRÁFICO (lado esquerdo)
        self.canvas = LivePlotCanvas()
        left_layout = QVBoxLayout()
        left_layout.addWidget(self.canvas)

        # POÇO (lado direito)
        right_layout = QVBoxLayout()
        self.well = QLabel("")
        self.well.setAlignment(Qt.AlignCenter)
        self.well.setStyleSheet("font-size: 16px;")
        right_layout.addWidget(self.well)

        # Distribuição proporcional
        main_content.addLayout(left_layout, 3)
        main_content.addLayout(right_layout, 1)

        center_layout.addLayout(main_content)

        # ===== LOG DE EVENTOS =====
        self.log = QTextEdit()
        self.log.setStyleSheet("""
                               background-color: black;
                               color: #00FF00;
                               font-family: Consolas;
                               font-size: 12px;
                               """)
        self.log.setReadOnly(True)
        self.log.setFixedHeight(120)
        center_layout.addWidget(self.log)

        layout.addLayout(center_layout)

        # =========================
        # LÓGICA DO SISTEMA
        # =========================
        self.sim = None
        self.data = []
        self.ml = KickDetector()

        # Timer que roda a simulação
        self.timer = QTimer()
        self.timer.timeout.connect(self.loop)

        # Timer para alerta piscando
        self.blink = False  # para efeito de alerta piscante
        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.blink_alert)

        # =========================
        # TEMA ESCURO GLOBAL
        # =========================
        self.setStyleSheet("""
            QWidget {
                background-color: #121212;
                color: #E0E0E0;
                font-size: 12px;
            }

            QPushButton {
                background-color: #1E88E5;
                color: white;
                border-radius: 5px;
                padding: 5px;
            }

            QPushButton:hover {
                background-color: #1565C0;
            }

            QLineEdit {
                background-color: #1E1E1E;
                border: 1px solid #333;
                padding: 5px;
            }
        """)
    
    def blink_alert(self):
        if self.blink_state:
            self.alert.setStyleSheet("""
                                     blackground-color: red;
                                     color: white;
                                     font-size: 22px;
                                     font-weight: bold;
                                     padding: 12px;
                                     """)
        else:
            self.alert.setStyleSheet("""
                                     background-color: #222;
                                     color: red;
                                     font-size: 22px;
                                     font-weight: bold;
                                     padding: 12px;
                                     """)
            self.blink_state = not self.blink_state

    # =========================
    # FUNÇÃO DE STATUS (PADRONIZAÇÃO)
    # =========================
    def update_status(self, text, color):
        """Atualiza texto e cor do status"""
        self.status.setText(text)

       #self.status.setStyleSheet(f"""
            #background-color: #1E1E1E;
            #color: {color};
            #padding: 20px;
            #border-radius: 10px;
            #font-size: 20px;
            #font-weight: bold;
        #""")

    # =========================
    # CONTROLES
    # =========================

    def start(self):
        max_depth = float(self.depth_input.text() or 1000)

        if self.sim is None:
            self.sim = DrillingSimulator(max_depth)

        self.timer.start(500)

        self.status.setText("Status: Rodando")
        self.status.setStyleSheet("""
            background-color: #1E1E1E;
            color: green;
            padding: 20px;
            border-radius: 10px;
            font-size: 20px;
            font-weight: bold;
        """)

    def stop(self):
        self.timer.stop()

        self.status.setText("Status: Parado")
        self.status.setStyleSheet("""
            background-color: #1E1E1E;
            color: red;
            padding: 20px;
            border-radius: 10px;
            font-size: 20px;
            font-weight: bold;
        """)

    def reset(self):
        """Reseta TODA a aplicação para estado inicial"""

        # para execução
        self.timer.stop()

        # limpa lógica
        self.sim = None
        self.data = []

        # limpa gráfico
        self.canvas.update_plot([])

        # limpa poço
        self.well.setText("")

        # limpa log
        self.log.clear()

        # reseta cards
        self.card_pressure.setText("Pressure\n0")
        self.card_temperature.setText("Temperature\n0")
        self.card_flow.setText("Flow\n0")

        # reseta status
        self.status.setText("Status: Parado")
        self.status.setStyleSheet("""
            background-color: #1E1E1E;
            color: red;
            padding: 20px;
            border-radius: 10px;
            font-size: 20px;
            font-weight: bold;
        """)

        # reseta alerta
        self.alert.setText("Sistema OK")
        self.alert.setStyleSheet("""
            background-color: #222;
            color: white;
            padding: 12px;
            border-radius: 8px;
            font-size: 20px;
            font-weight: bold;
        """)

    # =========================
    # LOOP PRINCIPAL (SIMULAÇÃO)
    # =========================
    def loop(self):
        if self.sim is None:
            return

        step = self.sim.step()

        if step is None:
            self.stop()
            return

        # Guarda dados
        self.data.append(step)

        # Salva no banco
        insert_data(step)

        # Atualiza gráfico
        self.canvas.update_plot(self.data)

        # Atualiza visual do poço
        self.well.setText(get_well_visual(step["depth"], self.sim.max_depth))

        # Atualiza cards
        self.card_pressure.setText(f"Pressure\n{step['pressure']:.2f}")

        if step['pressure'] > 1200:
            self.card_pressure.setStyleSheet("""
                                             background-color: #2a0000;
                                             color: red;
                                             font-size: 26px;
                                             font-weight: bold;
                                             """)
            
        self.card_temperature.setText(f"Temperature\n{step['temperature']:.2f}")
        self.card_flow.setText(f"Flow\n{step['flow_rate']:.2f}")

        # Machine Learning (detecção de kick)
        self.ml.train(self.data)
        result = self.ml.predict(step)

        if result.lower() == "kick":
            #playsound("alarm.mp3") # toca som de alerta
            self.blink_timer.start(300)  # inicia efeito de piscar
            self.add_log(f"⚠️ Kick detectado na profundidade {step['depth']}")

            self.alert.setText("⚠️ ALERTA: Possível Kick Detectado!")
            self.alert.setStyleSheet("""
                background-color: #222;
                color: red;
                padding: 12px;
                border-radius: 8px;
                font-size: 20px;
                font-weight: bold;
            """)

        elif result.lower() == "normal":
            self.blink_timer.stop()  # para efeito de piscar
            self.alert.setText("✔️ Operação Normal")
            self.alert.setStyleSheet("""
                background-color: #222;
                color: green;
                padding: 12px;
                border-radius: 8px;
                font-size: 20px;
                font-weight: bold;
            """)

        else:
            self.alert.setText("Monitorando...")
            self.alert.setStyleSheet("""
                background-color: #222;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 20px;
                font-weight: bold;
            """)

    # =========================
    # LOG DE EVENTOS
    # =========================
    def add_log(self, message):
        """Adiciona mensagem no log"""
        self.log.append(message)

    def show_report(self):
        if not self.data:
            self.add_log("⚠️ Nenhum dado coletado ainda!")
            return

        report = generate_report(self.data)

        self.report_window = ReportWindow(report)
        self.report_window.show()