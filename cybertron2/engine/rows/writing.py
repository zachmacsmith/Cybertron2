"""Lines written on buildings (moved from data.py, build plan 1.4)."""

# What people write on buildings (D2-169, D2-170; building_lines.md, proposed; calibrate): places for lines by room, caps, the cost
# of each engraving, and where on a building each place is (a presentation choice, in order).
LINES = {
    "places": {"monument": 3},        # rooms: ROOMS[room]["places"]
    "words": {"description": 25, "line": 30}, "chars": 240,
    "units": {"paint": 2, "carve": 4, "stone": 6}, "other": 1,     # D2-170: changing or erasing another's: the same plus 1
    "carve_tools": {"crude": 1.0, "copper": 1.0}, "carve_wear": 1,
    "spots": {"building": ["over the door", "on the doorpost", "on the east wall", "on the west wall", "on the north wall",
                           "on the south wall", "on the roof beam", "on the hearthstone"],
              "monument": ["on its face", "on its back", "on its side"]},
    "how": {"paint": "Painted", "carve": "Carved", "stone": "Cut into the stone"},
}
