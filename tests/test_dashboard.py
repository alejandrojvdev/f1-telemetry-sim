"""Optional integration check using an in-memory CAN bus, without multicast."""
import importlib.util
import unittest
from unittest.mock import patch

from src.hardware.sensor import SENSOR_MAP, VirtualSensor
from src.simulation.f1_physics import F1CarPhysics


@unittest.skipUnless(
    all(importlib.util.find_spec(m) for m in
        ("can", "pandas", "dash", "dash_bootstrap_components", "plotly")),
    "Install requirements.txt for the dashboard integration test",
)
class DashboardTest(unittest.TestCase):
    def test_virtual_frames_reach_all_four_plots(self):
        from can.interfaces.virtual import VirtualBus
        from src.hardware.can_interface import CanInterface

        with patch("can.interface.Bus", side_effect=lambda **kw: VirtualBus(channel="test")):
            from src.dashboard import app
            self.addCleanup(app.receiver.bus.shutdown)
            sender = CanInterface()
            sender.connect()
            self.addCleanup(sender.shutdown)
            car = F1CarPhysics()
            for _ in range(10):
                car.update(0.05)
                for key in SENSOR_MAP:
                    VirtualSensor(key, sender).send(car.get_state()[key])
            output = app.update_dashboard(0)
            for plot, key in zip(output[1::2], ("speed", "rpm", "brake_temp_fl", "tyre_pressure_fl")):
                values = plot.data[0].y
                self.assertEqual(len(values), 10)
                self.assertAlmostEqual(values[-1], car.get_state()[key], delta=0.01)
            self.assertEqual(output[0], str(int(car.get_state()["speed"])))
