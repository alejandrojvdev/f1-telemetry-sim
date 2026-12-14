"""Write a repeatable 120-second offline simulation to standard output."""
import csv
import random
import sys

from src.simulation.f1_physics import F1CarPhysics


def samples():
    car = F1CarPhysics()
    for tick in range(1, 2401):
        car.update(0.05)
        if tick % 10 == 0:
            s = car.get_state()
            yield (tick / 20, round(s["speed"], 1), round(s["rpm"]),
                   round(s["brake_temp_fl"], 1), round(s["tyre_temp_fl"], 1),
                   round(s["tyre_pressure_fl"], 2))


if __name__ == "__main__":
    random.seed(42)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["seconds", "km_h", "rpm", "brake_c", "tyre_c", "tyre_psi"])
    writer.writerows(samples())
