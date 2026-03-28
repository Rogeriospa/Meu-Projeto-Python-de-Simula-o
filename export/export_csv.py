"""
Exportação de dados da simulação para CSV.
"""

import pandas as pd

def export_simulation(data):
    """
    Converte lista de dados em CSV.
    """
    
    df = pd.DataFrame(data)
    df.to_csv("simulation_export.csv", index=False)