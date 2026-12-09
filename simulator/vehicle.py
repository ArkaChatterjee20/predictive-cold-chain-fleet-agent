
from dataclasses import dataclass


@dataclass
class Vehicle:
    vehicle_id: str
    registration_number: str
    vehicle_type: str
    cargo_type: str
    target_temp_c: float

    def get_vehicle_info(self):
        return {
            "vehicle_id": self.vehicle_id,
            "registration_number": self.registration_number,
            "vehicle_type": self.vehicle_type,
            "cargo_type": self.cargo_type,
            "target_temp_c": self.target_temp_c
        }
