import pandas as pd
import numpy as np

class GridState:
    def __init__(self, step, hour):
        self.step = step
        self.hour = hour
        self.wind_output_mw = 0.0
        self.solar_output_mw = 0.0
        self.thermal_output_mw = 0.0
        self.hydro_output_mw = 0.0
        self.total_generation_mw = 0.0
        self.total_load_mw = 0.0
        self.mismatch_mw = 0.0
        self.frequency_hz = 50.0
        self.renewable_share_pct = 0.0
        self.load_shed_mw = 0.0
        self.actions = []

    def compute_derived(self):
        self.total_generation_mw = (
            self.wind_output_mw + self.solar_output_mw + 
            self.thermal_output_mw + self.hydro_output_mw
        )
        self.mismatch_mw = self.total_generation_mw - self.total_load_mw
        
        # Simple frequency model: 50 Hz base, drops if load > gen
        inertia = 1000.0
        delta_f = (self.mismatch_mw / inertia) * 50.0
        self.frequency_hz = 50.0 + delta_f
        
        renewable = self.wind_output_mw + self.solar_output_mw + self.hydro_output_mw
        if self.total_generation_mw > 0:
            self.renewable_share_pct = (renewable / self.total_generation_mw) * 100
        else:
            self.renewable_share_pct = 0.0

class GridOperatorAgent:
    def __init__(self):
        self.name = "Grid Operator"

    def evaluate(self, state, thermal_gens, hydro_gens):
        actions = []
        mismatch = state.mismatch_mw
        
        RESERVE_THRESHOLD_HZ = 49.95
        RESERVE_DEADBAND_MW = -5.0
        EMERGENCY_THRESHOLD_HZ = 49.2
        
        if mismatch < RESERVE_DEADBAND_MW: # Undersupply
            shortfall = -mismatch
            # Ramp up hydro first (fast)
            for gen in hydro_gens:
                if shortfall <= 0: break
                headroom = gen.capacity_mw - gen.output_mw
                if headroom > 0:
                    increase = min(headroom, shortfall)
                    gen.set_output(gen.output_mw + increase)
                    shortfall -= increase
                    actions.append(f"GridOp: Increased Hydro ({gen.name}) by {increase:.1f}MW")
            
            # Then thermal (slower/more expensive)
            for gen in thermal_gens:
                if shortfall <= 0: break
                headroom = gen.capacity_mw - gen.output_mw
                ramp_up = min(headroom, getattr(gen, 'ramp_rate_mw_per_step', float('inf')))
                if ramp_up > 0:
                    increase = min(ramp_up, shortfall)
                    gen.set_output(gen.output_mw + increase)
                    shortfall -= increase
                    actions.append(f"GridOp: Increased Thermal ({gen.name}) by {increase:.1f}MW")
                    
            if shortfall > 0:
                state.load_shed_mw += shortfall
                actions.append(f"GridOp: EMERGENCY LOAD SHED - {shortfall:.1f}MW")
                
        elif mismatch > 0: # Oversupply
            excess = mismatch
            # Ramp down thermal first (save fuel)
            for gen in thermal_gens:
                if excess <= 0: break
                if gen.output_mw > 0:
                    ramp_down = min(gen.output_mw, getattr(gen, 'ramp_rate_mw_per_step', float('inf')))
                    decrease = min(ramp_down, excess)
                    gen.set_output(gen.output_mw - decrease)
                    excess -= decrease
                    actions.append(f"GridOp: Decreased Thermal ({gen.name}) by {decrease:.1f}MW")
            
            # Then hydro (save water)
            for gen in hydro_gens:
                if excess <= 0: break
                if gen.output_mw > 0:
                    decrease = min(gen.output_mw, excess)
                    gen.set_output(gen.output_mw - decrease)
                    excess -= decrease
                    actions.append(f"GridOp: Decreased Hydro ({gen.name}) by {decrease:.1f}MW")

        return actions

class RenewableAggregatorAgent:
    def __init__(self):
        self.name = "Ren. Aggregator"

    def evaluate(self, state, solar_gens, wind_gens):
        actions = []
        mismatch = state.mismatch_mw
        
        # Only act during major oversupply when GridOp can't handle it
        if mismatch > 0:
            excess = mismatch
            # Curtail solar/wind as last resort
            for gen in solar_gens + wind_gens:
                if excess <= 0: break
                if gen.output_mw > 0:
                    decrease = min(gen.output_mw, excess)
                    gen.output_mw -= decrease
                    excess -= decrease
                    actions.append(f"RenAgg: Curtailed {gen.name} by {decrease:.1f}MW")
                    
        return actions

class LoadProfile:
    def __init__(self, region, base_load_mw):
        self.region = region
        self.base_load_mw = base_load_mw
        self.df = pd.read_csv("data/load_profile.csv")

    def step(self, hour):
        # Interpolate load from csv
        h0 = int(hour) % 24
        h1 = (h0 + 1) % 24
        frac = hour - int(hour)
        
        val0 = self.df.loc[self.df["hour"] == h0, "demand_mw"].values[0]
        val1 = self.df.loc[self.df["hour"] == h1, "demand_mw"].values[0]
        
        # Scale by region base_load
        demand = (val0 * (1 - frac) + val1 * frac) * (self.base_load_mw / 800.0) 
        # Add slight noise
        demand += np.random.normal(0, demand * 0.02)
        return max(0, demand)