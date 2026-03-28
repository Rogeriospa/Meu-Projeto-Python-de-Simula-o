def generate_report(data):
    """Gera estatísticas da perfuração"""

    if not data:
        return None

    pressures = [d["pressure"] for d in data]
    temps = [d["temperature"] for d in data]
    flows = [d["flow_rate"] for d in data]
    depths = [d["depth"] for d in data]

    report = {
        "max_depth": max(depths),
        "avg_pressure": sum(pressures) / len(pressures),
        "max_pressure": max(pressures),
        "min_pressure": min(pressures),
        "avg_temp": sum(temps) / len(temps),
        "avg_flow": sum(flows) / len(flows),
        "total_points": len(data)
    }

    return report