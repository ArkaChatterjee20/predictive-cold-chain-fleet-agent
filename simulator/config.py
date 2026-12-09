
from dataclasses import dataclass


@dataclass
class SimulatorConfig:
    fleet_size: int = 10
    telemetry_interval_seconds: int = 5
    simulation_duration_seconds: int = 60
    random_seed: int = 42

    def validate(self):
        if self.fleet_size <= 0:
            raise ValueError("Fleet size must be greater than zero")

        if self.telemetry_interval_seconds <= 0:
            raise ValueError("Telemetry interval must be greater than zero")

        if self.simulation_duration_seconds <= 0:
            raise ValueError("Simulation duration must be greater than zero")


# Initial development configuration
config = SimulatorConfig(
    fleet_size=10,
    telemetry_interval_seconds=5,
    simulation_duration_seconds=60
)

config.validate()
