"""The work of clearing ground, for a field or for building (proposals/clearing.md; moved from data.py, build plan 1.4, then
out of rows/woods.py, where it sat beside the forests)."""

CLEARING = {"meadow": 6.0, "pasture": 6.0, "scrub": 10.0,      # units of work a unit of size to make it a field (calibrate)
            "fertility": {"meadow": 1.1, "pasture": 1.0, "scrub": 0.85},   # what the new field starts at, unless the land says
            # clearing for building (02zh §8; proposed, calibrate): units a unit of size to make it built ground; farmland stops being
            # farmland; a wood must be felled to scrub first, and grubbing its roots out is the dearer work
            "built": {"field": 4.0, "pasture": 4.0, "meadow": 4.0, "scrub": 10.0}}
