# metrics.py
# Helper module for advanced metric calculations (Optional utility)

def calculate_total_emissions(history):
    """
    Given a list of GridState history, calculates approximate CO2 emissions.
    Assume Thermal roughly outputs 1 ton CO2 per MWh.
    """
    total_thermal_mwh = sum(s.thermal_output_mw for s in history) * (5/60.0) # 5 min steps
    return total_thermal_mwh * 1.0 # 1 ton/MWh

def calculate_efficiency_score(history):
    clean_runs = sum(1 for s in history if s.renewable_share_pct > 80.0)
    return (clean_runs / len(history)) * 100.0 if history else 0.0
