"""Water bodies' public interface (DA-24, rule A): every name code outside engine/features/waters/ may use. A leaf: it imports only
the parcels' owner.

- `seed`, `link`: a world's bodies made from its land, and each parcel on a body holding the body's own stock record again after a
  restore;
- `body_of`, `body`, `lead`: which body a parcel is on, a body's record as the land summary gave it, and whether a parcel stands for a
  shared stock where stocks are summed over parcels;
- `to_wild`: the wild layer's fish in a body's areas set to the body's fullness (the wild's night calls it).
"""
from __future__ import annotations

from cybertron2.engine.features.waters.bodies import FIELDS, SHARED, body, check, body_of, lead, link, seed, to_wild  # noqa: F401  the interface
