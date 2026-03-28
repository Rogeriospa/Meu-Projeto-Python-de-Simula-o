"""
Simulador de perfuração de poço.

Responsável por gerar dados em tempo real:
- profundidade
- pressão
- temperatura
- vazão
"""

import random

class DrillingSimulator:
    
    def __init__(self, max_depth=1000):

        # Profundidade atual
        self.depth = 0

        # Profundidade máxima definida pelo usuário
        self.max_depth = max_depth

    def step(self):
        """
        Executa um passo da simulação.
        Retorna dados do estado atual do poço.
        """
        # Verifica se já atingiu o limite
        if self.depth >= self.max_depth:
            return None
        
        # Incrementa profundidade
        self.depth += random.uniform(5, 10)

        # Simulações físicas simplificadas
        pressure = 1000 + self.depth * 0.9 + random.uniform(-30, 30)
        temperature = 80 + self.depth * 0.03 + random.uniform(-3, 3)
        flow_rate = 200 + random.uniform(-15, 15)

        # Retorna dados estruturados
        return {
            "depth": self.depth,
            "pressure": pressure,
            "temperature": temperature,
            "flow_rate": flow_rate
        }    