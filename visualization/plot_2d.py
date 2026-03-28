# Responsável por criar gráficos em tempo real

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class LivePlotCanvas(FigureCanvas):
    def __init__(self):
        self.fig = Figure(figsize=(6, 6))
        
        self.ax1 = self.fig.add_subplot(311)
        self.ax2 = self.fig.add_subplot(312)
        self.ax3 = self.fig.add_subplot(313)

        self.fig.patch.set_facecolor('#121212') # fundo escuro

        #for ax in [self.ax1, self.ax2, self.ax3]:
            #ax.set_facecolor('#111')

        self.fig.subplots_adjust(hspace=0.4) # espaço entre gráficos

        #self.fig = Figure(...)

        super().__init__(self.fig)

    def update_plot(self, data):
        depth = [d["depth"] for d in data]
        pressure = [d["pressure"] for d in data]
        temperature = [d["temperature"] for d in data]
        flow = [d["flow_rate"] for d in data]

        self.ax1.clear()
        self.ax2.clear()
        self.ax3.clear()

        # cores técnicas para visualização
        self.ax1.plot(depth, pressure, color= 'cyan')
        self.ax2.plot(depth, temperature, color= 'orange')
        self.ax3.plot(depth, flow, color='lime')

        # títulos
        self.ax1.set_title("Pressure", color='white')
        self.ax2.set_title("Temperature", color='white')
        self.ax3.set_title("Flow Rate", color='white')

        # eixos claros
        for ax in [self.ax1, self.ax2, self.ax3]:
            ax.tick_params(colors='white')
            ax.spines['bottom'].set_color('white')
            ax.spines['top'].set_color('white') 
            ax.spines['right'].set_color('white')
            ax.spines['left'].set_color('white')

        self.fig.tight_layout(pad=1.5) # resolve sobreposição

        for ax in [self.ax1, self.ax2, self.ax3]:
            ax.set_facecolor('#111')
            ax.grid(True, linestyle='--', alpha=0.3)  # grade sutil

        self.draw()