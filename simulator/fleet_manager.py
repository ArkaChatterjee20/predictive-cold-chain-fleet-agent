
from simulator.vehicle import Vehicle


class FleetManager:

    def __init__(self, fleet_size):

        self.vehicles = []

        cargo_types = [
            ("Pharmaceutical", 5.0),
            ("Frozen Food", -18.0),
            ("Dairy", 4.0),
            ("Fresh Produce", 8.0)
        ]

        for i in range(1, fleet_size + 1):

            cargo_type, target_temp = cargo_types[
                (i - 1) % len(cargo_types)
            ]

            vehicle = Vehicle(
                vehicle_id=f"TRUCK_{i:04d}",
                registration_number=f"WB{i:02d}AB{i:04d}",
                vehicle_type="Refrigerated Truck",
                cargo_type=cargo_type,
                target_temp_c=target_temp
            )

            self.vehicles.append(vehicle)

    def get_all_vehicles(self):
        return self.vehicles

    def get_fleet_size(self):
        return len(self.vehicles)
