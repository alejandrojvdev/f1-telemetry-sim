# F1 telemetry simulator

Follow a simulated car through acceleration and braking. Five virtual sensors publish CAN frames, and a live dashboard plots speed, engine RPM, brake temperature and tyre pressure.

![Two minutes of simulated speed, engine RPM and brake temperature. Peak sampled speed is 300.7 km/h.](docs/telemetry.svg)

The chart uses the actual output of [sample.py](sample.py), sampled twice a second. The driving model is illustrative. Its temperatures and forces have not been calibrated against real race data.

## Try it offline

From the repository root, run these commands with Python 3.10 or later. This path uses only the standard library.

```bash
python sample.py > telemetry.csv
python -m unittest discover -s tests -v
```

The CSV contains 240 observations over two simulated minutes. It includes front-left tyre temperature as well as the four dashboard signals. The tests cover the driving loop, sensor mapping and binary encoding without a network connection.

## Run the live dashboard

Install the [dependencies](requirements.txt) in a virtual environment. Start both processes from the repository root in separate terminals using the same environment.

```bash
python -m pip install -r requirements.txt
python -m src.main_simulation
```

```bash
python -m src.dashboard.app
```

With dependencies installed, the same test command also checks the entire sensor-to-chart path over an in-memory CAN bus. This test requires no network traffic.

Open [localhost:8050](http://127.0.0.1:8050). The simulator targets 20 updates per second and the dashboard polls every 150 ms. Both processes use the same UDP multicast channel. If the charts remain at zero, check that the simulator is sending and the receiver connected. The offline sample also works on networks without multicast support.

## How it works

| Stage | Implementation |
| --- | --- |
| Vehicle model | [Physics loop](src/simulation/f1_physics.py) updates speed, gearing, braking and tyre state. |
| Encoding | [Virtual sensors](src/hardware/sensor.py) pack numbers using the IDs and formats in [sensors.json](config/sensors.json). |
| Transport | [CAN interface](src/hardware/can_interface.py) sends virtual frames over UDP multicast. |
| Display | [Receiver](src/telemetry/receiver.py) buffers the decoded signals for the [Dash application](src/dashboard/app.py). |

The display aligns the latest samples by buffer length. Frame-level synchronization, anomaly detection and lap replay are future work.
