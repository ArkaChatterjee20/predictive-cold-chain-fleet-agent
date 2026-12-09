
import json

from simulator.jsonl_writer import JSONLWriter


def test_write_events(tmp_path):

    writer = JSONLWriter(tmp_path)

    events = [
        {"vehicle_id": "TRUCK_001", "speed_kph": 50.0},
        {"vehicle_id": "TRUCK_002", "speed_kph": 60.0}
    ]

    output_path = writer.write_events(events)

    assert output_path.exists()

    with output_path.open(encoding="utf-8") as file:
        lines = file.readlines()

    assert len(lines) == 2

    first_event = json.loads(lines[0])

    assert first_event["vehicle_id"] == "TRUCK_001"


def test_append_events(tmp_path):

    writer = JSONLWriter(tmp_path)

    writer.write_events([{"vehicle_id": "TRUCK_001"}])
    writer.write_events([{"vehicle_id": "TRUCK_002"}])

    output_path = tmp_path / "telemetry.jsonl"

    with output_path.open(encoding="utf-8") as file:
        lines = file.readlines()

    assert len(lines) == 2
