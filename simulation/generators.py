import numpy as np

class Generator:
    def __init__(self, name, capacity_mw, cost_per_mwh, target_output_mw=0.0, **kwargs):
        self.name = name
        self.capacity_mw = capacity_mw
        self.cost_per_mwh = cost_per_mwh
        self.output_mw = target_output_mw
        self.status = "online"

    def step(self, hour: float):
        pass

class SolarGenerator(Generator):
    def step(self, hour: float):
        # Peak at noon (hour 12)
        if 6 <= hour <= 18:
            # Simple parabolic curve for solar
            efficiency = max(0, 1 - ((hour - 12) / 6) ** 2)
            self.output_mw = self.capacity_mw * efficiency
        else:
            self.output_mw = 0.0

class WindGenerator(Generator):
    def step(self, hour: float):
        # Random fluctuation for wind but generally steady
        noise = np.random.normal(0, 0.06)
        base = 0.5  # 50% capacity factor baseline
        efficiency = np.clip(base + noise, 0, 1)
        self.output_mw = self.capacity_mw * efficiency

class ThermalGenerator(Generator):
    def __init__(self, name, capacity_mw, cost_per_mwh, target_output_mw=0.0, ramp_rate_mw_per_step=30.0, **kwargs):
        super().__init__(name, capacity_mw, cost_per_mwh, target_output_mw=target_output_mw, **kwargs)
        self.ramp_rate_mw_per_step = ramp_rate_mw_per_step

    # Controllable generator
    def set_output(self, mw: float):
        if self.status == "online":
            self.output_mw = np.clip(mw, 0, self.capacity_mw)

    def step(self, hour: float):
        # 0.5% chance to go offline, but also 20% chance to recover if offline
        if self.status == "online" and np.random.rand() < 0.005:
            self.status = "offline"
            self.output_mw = 0.0
        elif self.status == "offline" and np.random.rand() < 0.20:
            self.status = "online"
            
        if self.status == "offline":
            return 0.0

class HydroGenerator(Generator):
    # Controllable generator, fast response
    def set_output(self, mw: float):
        if self.status == "online":
            self.output_mw = np.clip(mw, 0, self.capacity_mw)

    def step(self, hour: float):
        if self.status == "online" and np.random.rand() < 0.001:
            self.status = "offline"
            self.output_mw = 0.0
        elif self.status == "offline" and np.random.rand() < 0.50:
            self.status = "online"
            
        if self.status == "offline":
            self.output_mw = 0.0
            return 0.0