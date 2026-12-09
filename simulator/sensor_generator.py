
import random


class SensorGenerator:

    def __init__(self, random_seed=None):
        self.random = random.Random(random_seed)

    def generate_engine_temperature(self):
        """Generate engine temperature in Celsius."""
        return round(self.random.uniform(80.0, 100.0), 2)

    def generate_tire_pressure(self):
        """Generate tire pressure in kPa."""
        return round(self.random.uniform(200.0, 250.0), 2)

    def generate_refrigeration_temperature(self, target_temp_c):
        """Generate refrigeration temperature near cargo target."""
        return round(
            self.random.uniform(
                target_temp_c - 1.0,
                target_temp_c + 1.0
            ),
            2
        )

    def generate_gps(self):
        """Generate simulated GPS coordinates near Kolkata."""
        latitude = round(self.random.uniform(22.40, 22.75), 6)
        longitude = round(self.random.uniform(88.20, 88.55), 6)

        return {
            "latitude": latitude,
            "longitude": longitude
        }

    def generate_speed(self):
        """Generate vehicle speed in km/h."""
        return round(self.random.uniform(20.0, 80.0), 2)

    def generate_sensor_readings(self, target_temp_c):
        """Generate one combined set of sensor readings."""

        gps = self.generate_gps()

        return {
            "engine_temp_c": self.generate_engine_temperature(),
            "tire_pressure_kpa": self.generate_tire_pressure(),
            "refrigeration_temp_c": (
                self.generate_refrigeration_temperature(target_temp_c)
            ),
            "latitude": gps["latitude"],
            "longitude": gps["longitude"],
            "speed_kph": self.generate_speed()
        }
