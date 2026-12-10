"""Gear as a package (DA-25 item 2d): what it adds to the engine (engine/packages.py). Every world needs it: the goods' owner
moves, makes, destroys and wears a pieced good's pieces through its hooks, so the owner names no feature."""
from __future__ import annotations

from cybertron2.engine.packages import Package

_G = "cybertron2.engine.features.gear.gear:"

PACKAGE = Package(
    name="gear",
    required=True,
    goods={"created": _G + "on_create", "destroyed": _G + "on_destroy", "moved": _G + "on_transfer",
           "wear": _G + "goods_wear", "life": _G + "life_of"},
)
