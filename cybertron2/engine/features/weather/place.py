"""The weather where one is, asked with the place view (DA-25 item 2a): the place view (engine/here.py) names no feature, so the
code that needs the weather where one is asks the weather, giving it the view.

Every query names its place (D4-111): for one acting, where they are (a node, or the road they are on); a question about somewhere
else names it (`at`). Each takes the place view, never a record (DA-25 R1)."""
from __future__ import annotations

from cybertron2.engine.features.weather import environment as EN


def _at(here, at):
    return here._w, at or here.place                                            # the world behind the view, and the place asked of


def cold_here(here, day=None, at=None) -> bool:
    return EN.cold(*_at(here, at), day)


def weather_here(here, day=None, at=None) -> str:
    return EN.weather(*_at(here, at), day)


def wet_here(here, day=None, at=None) -> bool:
    return EN.wet(*_at(here, at), day)


def snow_lying_here(here, day=None, at=None) -> bool:
    return EN.snow_lying(*_at(here, at), day)


def since_heavy_rain_here(here, day=None, at=None):
    return EN.since_heavy_rain(*_at(here, at), day)


def values_here(here, day=None, at=None) -> dict | None:
    """The physical weather (temp, low, rain, wind, fog, storm) where the scheduler gives it, else None."""
    return EN.values(*_at(here, at), day)


def words_here(here, day=None, at=None) -> str:
    return EN.words(*_at(here, at), day)
