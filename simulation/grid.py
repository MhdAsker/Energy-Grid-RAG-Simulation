from simulation.generators import WindGenerator, SolarGenerator, ThermalGenerator, HydroGenerator
from simulation.agents import GridOperatorAgent, RenewableAggregatorAgent, GridState, LoadProfile

def build_grid():
    generators = {
        "wind": [
            WindGenerator("Wind-North-1", capacity_mw=300, cost_per_mwh=0),
            WindGenerator("Wind-North-2", capacity_mw=250, cost_per_mwh=0),
        ],
        "solar": [
            SolarGenerator("Solar-South-1", capacity_mw=400, cost_per_mwh=0),
        ],
        "thermal": [
            ThermalGenerator(name="Gas-North-1", capacity_mw=400, cost_per_mwh=40, target_output_mw=250),
            ThermalGenerator(name="Gas-South-1", capacity_mw=350, cost_per_mwh=60, target_output_mw=220),
        ],
        "hydro": [
            HydroGenerator("Hydro-Alpine", capacity_mw=300, cost_per_mwh=5),
        ],
    }
    
    loads = {
        "North": LoadProfile(region="North", base_load_mw=580),
        "South": LoadProfile(region="South", base_load_mw=520),
    }
    return generators, loads


class GridSimulation:
    STEP_MINUTES = 5
    STEPS_PER_DAY = 288

    def __init__(self):
        self.generators, self.loads = build_grid()
        self.grid_operator = GridOperatorAgent()
        self.renewable_aggregator = RenewableAggregatorAgent()
        
        try:
            from rag.advisor import GridAdvisorAgent
            self.advisor = GridAdvisorAgent()
        except Exception as e:
            print(f"Warning: Could not initialize GridAdvisorAgent: {e}")
            self.advisor = None
            
        self.history = []
        self.all_actions = []

    def run(self, steps=288, start_hour=0.0):
        self.history = []
        self.all_actions = []
        for step in range(steps):
            hour = (start_hour + step * self.STEP_MINUTES / 60) % 24
            state = self._step(step, hour)
            self.history.append(state)
        return self.history

    def step_once(self, step, hour):
        return self._step(step, hour)

    def _all_generators(self):
        for g_list in self.generators.values():
            for g in g_list:
                yield g

    def _step(self, step, hour):
        for gen in self._all_generators():
            gen.step(hour)

        load_north = self.loads["North"].step(hour)
        load_south = self.loads["South"].step(hour)
        total_load = load_north + load_south

        state = GridState(step=step, hour=hour)
        state.wind_output_mw = sum(g.output_mw for g in self.generators["wind"])
        state.solar_output_mw = sum(g.output_mw for g in self.generators["solar"])
        state.thermal_output_mw = sum(g.output_mw for g in self.generators["thermal"])
        state.hydro_output_mw = sum(g.output_mw for g in self.generators["hydro"])
        state.total_load_mw = total_load
        state.compute_derived()

        actions = []
        if state.mismatch_mw < 0:
            actions += self.grid_operator.evaluate(state, self.generators["thermal"], self.generators["hydro"])
            actions += self.renewable_aggregator.evaluate(state, self.generators["solar"], self.generators["wind"])
        else:
            actions += self.renewable_aggregator.evaluate(state, self.generators["solar"], self.generators["wind"])
            actions += self.grid_operator.evaluate(state, self.generators["thermal"], self.generators["hydro"])

        state.wind_output_mw = sum(g.output_mw for g in self.generators["wind"])
        state.solar_output_mw = sum(g.output_mw for g in self.generators["solar"])
        state.thermal_output_mw = sum(g.output_mw for g in self.generators["thermal"])
        state.hydro_output_mw = sum(g.output_mw for g in self.generators["hydro"])

        state.compute_derived()
        state.actions = actions
        self.all_actions.extend(actions)

        # Log advisor for every significant action without blocking
        # This allows the simulation to run faster while still capturing explanations asynchronously
        if actions and self.advisor:
            # Only log major actions to advisor (every other step or major changes)
            if step % 4 == 0 or any("LOAD SHED" in a or "Increased" in a for a in actions):
                try:
                    self.advisor.explain_event(state, actions[0])
                except Exception as e:
                    # Don't let advisor errors block simulation
                    pass

        return state

    def summary(self):
        if not self.history:
            print("No history.")
            return
        import numpy as np
        avg_freq = np.mean([s.frequency_hz for s in self.history])
        avg_renewable = np.mean([s.renewable_share_pct for s in self.history])
        total_shed = sum(s.load_shed_mw for s in self.history)

        print("\n" + "="*50)
        print("  SIMULATION SUMMARY")
        print("="*50)
        print(f"  Steps simulated   : {len(self.history)}")
        print(f"  Avg frequency     : {avg_freq:.3f} Hz")
        print(f"  Avg renewable %   : {avg_renewable:.1f}%")
        print(f"  Total load shed   : {total_shed:.1f} MW-steps")
        print(f"  Agent actions     : {len(self.all_actions)}")
        print("="*50)