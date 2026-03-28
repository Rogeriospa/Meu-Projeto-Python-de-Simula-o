"""
Módulo de Machine Learning para detectar anomalias (kick).
"""

from sklearn.ensemble import IsolationForest
import numpy as np


class KickDetector:

    def __init__(self):
        # Modelo de detecção de anomalias
        self.model = IsolationForest(contamination=0.1)

        # Indica se já foi treinado
        self.trained = False

    def train(self, data):
        """
        Treina modelo com dados históricos.
        """

        X = np.array([
            [d["pressure"], d["flow_rate"], d["temperature"]]
            for d in data
        ])

        # Treina apenas se tiver dados suficientes
        if len(X) > 10:
            self.model.fit(X)
            self.trained = True

    def predict(self, step):
        """
        Detecta anomalia no novo dado.
        """

        if not self.trained:
            return "Treinando modelo..."

        X = np.array([[step["pressure"], step["flow_rate"], step["temperature"]]])

        pred = self.model.predict(X)

        return "⚠️ Anomalia" if pred[0] == -1 else "Normal"