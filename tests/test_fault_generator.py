
from simulator.fault_generator import FaultGenerator


def test_no_fault_when_probability_not_triggered():
    generator = FaultGenerator(random_seed=42)

    # First random value with seed 42 is greater than 0.05.
    fault = generator.generate_fault("TRUCK_001")

    assert fault is None


def test_fault_readings_engine_overheating():
    generator = FaultGenerator(random_seed=42)

    readings = {
        "engine_temp_c": 90.0,
        "tire_pressure_kpa": 220.0,
        "refrigeration_temp_c": 5.0
    }

    modified = generator.get_fault_readings(
        "ENGINE_OVERHEATING", readings
    )

    assert modified["engine_temp_c"] == 125.0
    assert readings["engine_temp_c"] == 90.0


def test_fault_readings_tire_pressure():
    generator = FaultGenerator(random_seed=42)

    readings = {"tire_pressure_kpa": 220.0}

    modified = generator.get_fault_readings(
        "TIRE_PRESSURE_DROP", readings
    )

    assert modified["tire_pressure_kpa"] == 120.0


def test_fault_readings_refrigeration_failure():
    generator = FaultGenerator(random_seed=42)

    readings = {"refrigeration_temp_c": 5.0}

    modified = generator.get_fault_readings(
        "REFRIGERATION_FAILURE", readings
    )

    assert modified["refrigeration_temp_c"] == 13.0


def test_fault_readings_sensor_malfunction():
    generator = FaultGenerator(random_seed=42)

    readings = {"engine_temp_c": 90.0}

    modified = generator.get_fault_readings(
        "SENSOR_MALFUNCTION", readings
    )

    assert modified["engine_temp_c"] is None
