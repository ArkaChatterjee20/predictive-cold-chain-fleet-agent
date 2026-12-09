
from simulator.sensor_generator import SensorGenerator


def test_engine_temperature():
    sensor = SensorGenerator(random_seed=42)

    temperature = sensor.generate_engine_temperature()

    assert 80.0 <= temperature <= 100.0


def test_tire_pressure():
    sensor = SensorGenerator(random_seed=42)

    pressure = sensor.generate_tire_pressure()

    assert 200.0 <= pressure <= 250.0


def test_refrigeration_temperature():
    sensor = SensorGenerator(random_seed=42)

    temperature = sensor.generate_refrigeration_temperature(5.0)

    assert 4.0 <= temperature <= 6.0


def test_gps_coordinates():
    sensor = SensorGenerator(random_seed=42)

    gps = sensor.generate_gps()

    assert 22.40 <= gps["latitude"] <= 22.75
    assert 88.20 <= gps["longitude"] <= 88.55


def test_combined_sensor_readings():
    sensor = SensorGenerator(random_seed=42)

    readings = sensor.generate_sensor_readings(5.0)

    expected_fields = {
        "engine_temp_c",
        "tire_pressure_kpa",
        "refrigeration_temp_c",
        "latitude",
        "longitude",
        "speed_kph"
    }

    assert set(readings.keys()) == expected_fields
