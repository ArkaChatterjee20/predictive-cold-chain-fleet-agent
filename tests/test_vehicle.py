
from simulator.vehicle import Vehicle


def test_vehicle_creation():
    vehicle = Vehicle(
        vehicle_id="TRUCK_001",
        registration_number="WB01AB1234",
        vehicle_type="Refrigerated Truck",
        cargo_type="Pharmaceutical",
        target_temp_c=5.0
    )

    assert vehicle.vehicle_id == "TRUCK_001"
    assert vehicle.cargo_type == "Pharmaceutical"
    assert vehicle.target_temp_c == 5.0


def test_vehicle_info():
    vehicle = Vehicle(
        vehicle_id="TRUCK_001",
        registration_number="WB01AB1234",
        vehicle_type="Refrigerated Truck",
        cargo_type="Pharmaceutical",
        target_temp_c=5.0
    )

    info = vehicle.get_vehicle_info()

    assert info["vehicle_id"] == "TRUCK_001"
    assert info["registration_number"] == "WB01AB1234"
