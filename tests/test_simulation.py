"""Fast checks of the simulator and CAN payloads, with no network or hardware."""
import math
import struct
import unittest
from unittest.mock import Mock

from src.hardware.sensor import SENSOR_MAP, VirtualSensor
from src.simulation.f1_physics import F1CarPhysics


class TelemetryTests(unittest.TestCase):
    def test_two_minutes_of_driving(self):
        car = F1CarPhysics()
        peak = 0
        for _ in range(120 * 20):
            car.update(0.05)
            state = car.get_state()
            self.assertTrue(all(math.isfinite(v) for v in state.values()))
            self.assertGreaterEqual(state["speed"], 0)
            self.assertGreaterEqual(state["brake_temp_fl"], 25)
            self.assertGreater(state["tyre_pressure_fl"], 0)
            peak = max(peak, state["speed"])
        self.assertGreater(peak, 100)
        self.assertGreaterEqual(car.lap_count, 1)

    def test_each_configured_signal_can_be_encoded(self):
        car = F1CarPhysics()
        car.update(0.05)
        ids = [spec["id"] for spec in SENSOR_MAP.values()]
        self.assertEqual(len(ids), len(set(ids)))
        for key, spec in SENSOR_MAP.items():
            with self.subTest(signal=key):
                bus = Mock()
                value = car.get_state()[key]
                VirtualSensor(key, bus).send(value)
                bus.send_message.assert_called_once()
                frame = bus.send_message.call_args.kwargs
                self.assertEqual(frame["arbitration_id"], spec["id"])
                decoded, = struct.unpack(spec["format"], frame["data_bytes"])
                self.assertTrue(math.isclose(decoded, value, rel_tol=1e-6))

    def test_unknown_sensor(self):
        with self.assertRaises(ValueError):
            VirtualSensor("unmapped", Mock())


if __name__ == "__main__":
    unittest.main()
