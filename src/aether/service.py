"""Baseline service: send the wind and gas readings, get the leak back, and keep a record.

Start it: python -m aether.service, then open http://127.0.0.1:8000/docs
"""

import json
from collections.abc import Callable
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from threading import Lock

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from aether.finder import BayesFinder
from aether.store import Store

MODEL = "bayes-grid-v1"
DB_PATH = Path("data/aether.db")
EXAMPLE = json.loads(Path(__file__).with_name("example_request.json").read_text())
OVERCONFIDENT_FROM = 25  # readings; measured in notebook 02
OVERCONFIDENT = (
    "The 90% ranges are probably too narrow: in tests with 25 or more readings they held the "
    "true leak only about 70 to 75% of the time."
)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Wind(Strict):
    # the finder is tested on 0.3 to 0.6; the extra room is for error in the mast reading
    speed: float = Field(ge=0.2, le=0.8)
    direction: float = Field(description="Radians it blows toward: 0 = right, pi/2 = down")


class Reading(Strict):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1, description="Grows downward")
    gas: float | None = Field(description="null if the reading failed")


class Request(Strict):
    model_config = ConfigDict(json_schema_extra={"example": EXAMPLE})

    wind: Wind
    readings: list[Reading] = Field(min_length=1, max_length=1000)


class LeakEstimate(BaseModel):
    x: float
    y: float
    strength: float
    spread_x: float
    spread_y: float
    x_range: tuple[float, float]
    y_range: tuple[float, float]


class Investigation(BaseModel):
    """The saved record: what was asked, and what was answered."""

    id: int
    created_at: str
    wind: Wind
    readings: list[Reading]
    model: str
    estimate: LeakEstimate
    warnings: list[str]


class SavedReading(Reading):
    id: str


class Evidence(BaseModel):
    """What an answer is based on, looked up from the saved links."""

    estimate: str
    model: str
    readings: list[SavedReading]


def create_app(
    db_path: Path = DB_PATH,
    make_finder: Callable[[tuple[float, float]], BayesFinder] = BayesFinder,
) -> FastAPI:
    app = FastAPI(title="AETHER baseline service")
    store = Store(db_path)
    maps_for = lru_cache(maxsize=8)(make_finder)  # about 19 MB of maps per wind
    building = Lock()  # two requests with the same new wind must not both build the maps

    @app.post("/investigations", status_code=201)
    def investigate(request: Request) -> Investigation:
        if all(r.gas is None for r in request.readings):
            raise HTTPException(422, "Every reading failed, so there is nothing to learn from.")
        with building:
            finder = maps_for((request.wind.speed, request.wind.direction)).fresh()
        for r in request.readings:
            finder.update(r.x, r.y, r.gas)
        answer = {
            "model": MODEL,
            "estimate": asdict(finder.estimate()),
            "warnings": [OVERCONFIDENT] if len(request.readings) >= OVERCONFIDENT_FROM else [],
        }
        used = [i for i, r in enumerate(request.readings) if r.gas is not None]
        return Investigation(**store.save(request.model_dump(), answer, used))

    @app.get("/investigations/{investigation_id}")
    def look_up(investigation_id: int) -> Investigation:
        record = store.load(investigation_id)
        if record is None:
            raise HTTPException(404, f"No investigation {investigation_id}.")
        return Investigation(**record)

    @app.get("/investigations/{investigation_id}/evidence")
    def show_evidence(investigation_id: int) -> Evidence:
        found = store.evidence(investigation_id)
        if found is None:
            raise HTTPException(404, f"No investigation {investigation_id}.")
        return Evidence(**found)

    return app


if __name__ == "__main__":
    uvicorn.run(create_app(), host="127.0.0.1", port=8000)  # this machine only
