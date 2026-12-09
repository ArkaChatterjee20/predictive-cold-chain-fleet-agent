
import json
import time

from simulator.config import SimulatorConfig
from simulator.fleet_manager import FleetManager
from simulator.sensor_generator import SensorGenerator
from simulator.fault_generator import FaultGenerator
from simulator.telemetry_builder import TelemetryBuilder
from simulator.jsonl_writer import JSONLWriter


class FleetSimulator:

    def __init__(self, config: SimulatorConfig):

        config.validate()
        self.config = config

        self.fleet_manager = FleetManager(config.fleet_size)
        self.sensor_generator = SensorGenerator(config.random_seed)
        self.fault_generator = FaultGenerator(config.random_seed)
        self.telemetry_builder = TelemetryBuilder()
        self.jsonl_writer = JSONLWriter()

    def generate_telemetry_batch(self):

        events = []

        for vehicle in self.fleet_manager.get_all_vehicles():

            readings = self.sensor_generator.generate_sensor_readings(
                vehicle.target_temp_c
            )

            fault_type = self.fault_generator.generate_fault(
                vehicle.vehicle_id
            )

            if fault_type:
                readings = self.fault_generator.get_fault_readings(
                    fault_type, readings
                )

            event = self.telemetry_builder.build_event(
                vehicle, readings, fault_type
            )

            events.append(event)

        return events

    def run_continuous(self, filename="continuous_telemetry.jsonl"):

        interval = self.config.telemetry_interval_seconds
        duration = self.config.simulation_duration_seconds

        total_events = 0
        total_fault_events = 0
        total_event_bytes = 0
        duplicate_ids = 0
        skipped_intervals = 0
        completed_batches = 0

        self.jsonl_writer.reset(filename)

        start_time = time.perf_counter()
        end_time = start_time + duration
        next_tick = start_time

        print("Starting continuous fleet simulation")
        print(f"Fleet size: {self.config.fleet_size}")
        print(f"Telemetry interval: {interval} seconds")
        print(f"Duration: {duration} seconds")

        while next_tick < end_time:

            # Wait until the next scheduled telemetry time.
            now = time.perf_counter()

            if now < next_tick:
                time.sleep(next_tick - now)

            now = time.perf_counter()

            # Skip missed slots instead of generating catch-up bursts.
            if now >= next_tick + interval:
                missed = int((now - next_tick) // interval)
                skipped_intervals += missed
                next_tick += missed * interval

                if next_tick >= end_time:
                    break

            batch_start = time.perf_counter()

            events = self.generate_telemetry_batch()

            # Check duplicate IDs within this batch.
            event_ids = [event["event_id"] for event in events]
            duplicate_ids += len(event_ids) - len(set(event_ids))

            batch_faults = sum(
                1 for event in events if event["fault_active"]
            )

            batch_bytes = sum(
                len(
                    json.dumps(
                        event,
                        separators=(",", ":")
                    ).encode("utf-8")
                )
                for event in events
            )

            self.jsonl_writer.write_events(events, filename)

            total_events += len(events)
            total_fault_events += batch_faults
            total_event_bytes += batch_bytes
            completed_batches += 1

            batch_duration = time.perf_counter() - batch_start

            print(
                f"Batch {completed_batches}: "
                f"{len(events)} events | "
                f"Faults: {batch_faults} | "
                f"Processing: {batch_duration:.4f}s"
            )

            next_tick += interval

        actual_duration = time.perf_counter() - start_time

        output_path = (
            self.jsonl_writer.output_directory / filename
        )

        average_event_size = (
            total_event_bytes / total_events
            if total_events else 0
        )

        average_throughput = (
            total_events / actual_duration
            if actual_duration else 0
        )

        expected_batches = duration // interval

        expected_events = (
            expected_batches * self.config.fleet_size
        )

        print("\nCONTINUOUS SIMULATION REPORT")
        print("--------------------------------")
        print(f"Completed batches: {completed_batches}")
        print(f"Expected batches: {expected_batches}")
        print(f"Total events: {total_events}")
        print(f"Expected events: {expected_events}")
        print(f"Fault events: {total_fault_events}")
        print(f"Duplicate IDs within batches: {duplicate_ids}")
        print(f"Skipped intervals: {skipped_intervals}")
        print(f"Average event size: {average_event_size:.2f} bytes")
        print(f"JSONL file size: {output_path.stat().st_size} bytes")
        print(f"Actual duration: {actual_duration:.2f} seconds")
        print(f"Average throughput: {average_throughput:.2f} events/sec")

        if total_events == expected_events and skipped_intervals == 0:
            print("Schedule result: SUCCESS")
        else:
            print("Schedule result: CHECK MISSED OR INCOMPLETE EVENTS")
