
import uuid
from datetime import datetime, timezone


class TelemetryBuilder:

    def build_event(self, vehicle, readings, fault_type=None):

        event = {
            "event_id": str(uuid.uuid4()),
            "vehicle_id": vehicle.vehicle_id,
            "event_timestamp": datetime.now(timezone.utc).isoformat(),

            "engine_temp_c": readings["engine_temp_c"],
            "tire_pressure_kpa": readings["tire_pressure_kpa"],
            "refrigeration_temp_c": readings["refrigeration_temp_c"],
            "target_temp_c": vehicle.target_temp_c,

            "latitude": readings["latitude"],
            "longitude": readings["longitude"],
            "speed_kph": readings["speed_kph"],

            "fault_type": fault_type,
            "fault_active": fault_type is not None,

            "schema_version": "1.0",
            "source": "iot_simulator"
        }

        return event
