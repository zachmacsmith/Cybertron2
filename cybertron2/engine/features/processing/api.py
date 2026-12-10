"""Processing containers' public interface (DA-24, rule A): every name code outside engine/features/processing/ may use.

- the rows read through it: PROCESSES; a row, a technique's process, a row's nights, whether a good only waits in a container;
- lots: the lots in or at a building or on a parcel, what each waits with or has done, what it holds of the room; a building's
  capacity and room for a process, whether it is a smokehouse, what a loading would be refused for, the racks' full words;
- the acts: loading (`load`, `lay_ground`), tending the fire (`tend`), taking a done lot down (`take_down`, its units), salting at once;
- the night: each container's condition (`night`), lots done (`finish`), a lot's spoiling (`decay`); a smokehouse's fire catching and
  a fire in a building (`catch`, `burn_building`: the day's house fire asks it too); the fire's fuel tonight and what is there;
- the floor a smokehouse keeps free and the racks it takes (`work_floor`, `sets_fit`);
- what the household knows: `house_lines` and the book's `states`.
"""
from __future__ import annotations

from cybertron2.engine.features.processing.process import (  # noqa: F401  the interface
    PROCESSES, burn_building, capacity, catch, decay, done_kg, finish, fuel_have, fuel_tonight, house_lines, is_smokehouse,
    lay_ground, load, lots, night, nights_of, process_of, refuse_load, room, row, salt, sets_fit, states, take_down,
    take_down_units, tend, waiting, waiting_kg, what_of, work_floor,
)
