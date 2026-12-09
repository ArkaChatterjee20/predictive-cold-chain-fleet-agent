
from simulator.fleet_manager import FleetManager


def test_fleet_creation():

    fleet = FleetManager(fleet_size=10)

    assert fleet.get_fleet_size() == 10


def test_vehicle_ids_are_unique():

    fleet = FleetManager(fleet_size=100)

    vehicles = fleet.get_all_vehicles()

    vehicle_ids = [
        vehicle.vehicle_id for vehicle in vehicles
    ]

    assert len(vehicle_ids) == len(set(vehicle_ids))


def test_multiple_cargo_types():

    fleet = FleetManager(fleet_size=10)

    vehicles = fleet.get_all_vehicles()

    cargo_types = {
        vehicle.cargo_type for vehicle in vehicles
    }

    assert len(cargo_types) == 4
