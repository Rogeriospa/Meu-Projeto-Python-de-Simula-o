"""
Geração de relatório da perfuração
"""

def generate_report(data):
    if not data:
        return None

    pressures = [d["pressure"] for d in data]
    temps = [d["temperature"] for d in data]
    flows = [d["flow_rate"] for d in data]
    depths = [d["depth"] for d in data]

    return {
        "total": len(data),
        "pressure": {
            "media": sum(pressures)/len(pressures),
            "max": max(pressures),
            "min": min(pressures),
        },
        "temperature": {
            "media": sum(temps)/len(temps),
            "max": max(temps),
            "min": min(temps),
        },
        "flow": {
            "media": sum(flows)/len(flows),
            "max": max(flows),
            "min": min(flows),
        },
        "profundidade_final": max(depths)
    }