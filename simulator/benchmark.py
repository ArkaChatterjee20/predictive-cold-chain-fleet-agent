
import time

from simulator.config import SimulatorConfig
from simulator.simulator import FleetSimulator


def benchmark_fleet(fleet_size, iterations=20):

    config = SimulatorConfig(
        fleet_size=fleet_size,
        telemetry_interval_seconds=5,
        simulation_duration_seconds=60,
        random_seed=42
    )

    simulator = FleetSimulator(config)

    filename = f"benchmark_{fleet_size}.jsonl"

    simulator.jsonl_writer.reset(filename)

    total_events = 0

    start_time = time.perf_counter()

    for _ in range(iterations):

        events = simulator.generate_telemetry_batch()

        simulator.jsonl_writer.write_events(
            events,
            filename
        )

        total_events += len(events)

    elapsed = time.perf_counter() - start_time

    throughput = total_events / elapsed if elapsed else 0

    output_path = (
        simulator.jsonl_writer.output_directory / filename
    )

    print(f"\nFleet size: {fleet_size}")
    print(f"Total events: {total_events}")
    print(f"Duration: {elapsed:.3f} seconds")
    print(f"Throughput: {throughput:.2f} events/sec")
    print(f"File size: {output_path.stat().st_size} bytes")

    return throughput


def main():

    fleet_sizes = [10, 100, 500, 1000]

    print("FLEET SCALABILITY BENCHMARK")

    for fleet_size in fleet_sizes:
        benchmark_fleet(fleet_size)


if __name__ == "__main__":
    main()
