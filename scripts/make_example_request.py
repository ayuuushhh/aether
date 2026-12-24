"""Write the service's example request: 20 even readings and the mast wind from world 42."""

import json
from pathlib import Path

from aether.evaluate import evenly_spread
from aether.scenarios import make_scenario
from aether.seed import SEED
from aether.sensors import SimSensors

OUT = Path(__file__).parents[1] / "src" / "aether" / "example_request.json"

sensors = SimSensors(make_scenario(SEED))
speed, direction = sensors.mast_wind()
readings = []
for x, y in evenly_spread():
    gas = sensors.gas(x, y)
    readings.append({"x": x, "y": y, "gas": None if gas is None else round(gas, 2)})
example = {"wind": {"speed": round(speed, 3), "direction": round(direction, 3)}}
OUT.write_text(json.dumps({**example, "readings": readings}, indent=1) + "\n")
