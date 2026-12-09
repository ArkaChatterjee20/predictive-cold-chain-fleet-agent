
from simulator.vehicle import Vehicle
from simulator.telemetry_builder import TelemetryBuilder


def test_telemetry_event_creation():

    vehicle = Vehicle(
        vehicle_id="TRUCK_001",
        registration_number="WB01AB1234",
        vehicle_type="Refrigerated Truck",
        cargo_type="Pharmaceutical",
        target_temp_c=5.0
    )

    readings = {
        "engine_temp_c": 90.0,
        "tire_pressure_kpa": 220.0,
        "refrigeration_temp_c": 5.5,
        "latitude": 22.5726,
        "longitude": 88.3639,
        "speed_kph": 55.0
    }

    builder = TelemetryBuilder()

    event = builder.build_event(vehicle, readings)

    assert event["vehicle_id"] == "TRUCK_001"
    assert event["engine_temp_c"] == 90.0
    assert event["fault_active"] is False
    assert event["fault_type"] is None
    assert event["schema_version"] == "1.0"


def test_telemetry_event_with_fault():

    vehicle = Vehicle(
        vehicle_id="TRUCK_001",
        registration_number="WB01AB1234",
        vehicle_type="Refrigerated Truck",
        cargo_type="Pharmaceutical",
        target_temp_c=5.0
    )

    readings = {
        "engine_temp_c": 125.0,
        "tire_pressure_kpa": 220.0,
        "refrigeration_temp_c": 5.5,
        "latitude": 22.5726,
        "longitude": 88.3639,
        "speed_kph": 55.0
    }

    builder = TelemetryBuilder()

    event = builder.build_event(
        vehicle,
        readings,
        fault_type="ENGINE_OVERHEATING"
    )

    assert event["fault_active"] is True
    assert event["fault_type"] == "ENGINE_OVERHEATING"
    assert event["engine_temp_c"] == 125.0
