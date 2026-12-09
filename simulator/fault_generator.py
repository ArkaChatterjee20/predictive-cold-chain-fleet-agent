
import random


class FaultGenerator:

    def __init__(self, random_seed=None):
        self.random = random.Random(random_seed)

        # Active faults are maintained separately for each vehicle.
        self.active_faults = {}

    def generate_fault(self, vehicle_id):
        """
        Generate or continue a fault for a vehicle.
        A fault remains active until its duration expires.
        """

        if vehicle_id in self.active_faults:
            fault = self.active_faults[vehicle_id]

            fault["remaining_intervals"] -= 1

            if fault["remaining_intervals"] <= 0:
                del self.active_faults[vehicle_id]
                return None

            return fault["fault_type"]

        # 5% probability of starting a fault per interval.
        if self.random.random() < 0.05:

            fault_types = [
                "ENGINE_OVERHEATING",
                "TIRE_PRESSURE_DROP",
                "REFRIGERATION_FAILURE",
                "SENSOR_MALFUNCTION"
            ]

            selected_fault = self.random.choice(fault_types)

            self.active_faults[vehicle_id] = {
                "fault_type": selected_fault,
                "remaining_intervals": self.random.randint(3, 6)
            }

            return selected_fault

        return None

    def get_fault_readings(self, fault_type, readings):
        """
        Modify normal sensor readings according to the fault.
        Returns a new dictionary without modifying the input.
        """

        modified = readings.copy()

        if fault_type == "ENGINE_OVERHEATING":
            modified["engine_temp_c"] = 125.0

        elif fault_type == "TIRE_PRESSURE_DROP":
            modified["tire_pressure_kpa"] = 120.0

        elif fault_type == "REFRIGERATION_FAILURE":
            modified["refrigeration_temp_c"] = round(
                readings["refrigeration_temp_c"] + 8.0, 2
            )

        elif fault_type == "SENSOR_MALFUNCTION":
            modified["engine_temp_c"] = None

        return modified
