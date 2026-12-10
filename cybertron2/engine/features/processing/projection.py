"""Processing's projection for the tools (DA-25 item 4): a day of smoking as the fuel budget's scripted smoker reads it, from the
lots (state.lots, state.done_on) and the fire's fuel (process.fuel_have, process.fuel_tonight). The fuel budget asks this and no
other piece of processing's but whether a thing holds a lot."""
from __future__ import annotations

from cybertron2.engine.features.processing.process import fuel_have, fuel_tonight
from cybertron2.engine.features.processing.state import done_on, lots


def smoking(w, day, bid=None) -> dict:
    """`smoked`: the kg the world's smoke racks gave on the night of `day`; with a building `bid`, also whether a done lot hangs
    there (`done`), whether one is still smoking (`smoking`), the fuel in it (`have`) and the heat tonight's fire wants (`tonight`)."""
    cs = w.s["containers"]
    out = {"smoked": done_on(cs, "keeping smoke", day)}
    if bid is not None:
        out.update(done=bool(lots(cs, bid, done=True)), smoking=bool(lots(cs, bid, done=False)), have=fuel_have(w, bid),
                   tonight=fuel_tonight(cs, bid))
    return out
