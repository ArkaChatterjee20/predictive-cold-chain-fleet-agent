
from simulator.config import SimulatorConfig
from simulator.simulator import FleetSimulator


def main():

    config = SimulatorConfig(
        fleet_size=1000,
        telemetry_interval_seconds=5,
        simulation_duration_seconds=60,
        random_seed=42
    )

    simulator = FleetSimulator(config)

    simulator.run_continuous()


if __name__ == "__main__":
    main()
