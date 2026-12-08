"""Things at a spot: piles, remains, carcasses (moved from data.py, build plan 1.4)."""

# ------------------------------------------------------------------------------------ things at a spot and noticing them (D2-85)
# Own conspicuousness (information/noticing.md; calibrate); hiding multiplies it (taught, untaught).
THINGS = {
    "body": 0.9, "body_built": 1.0, "heap": 0.9, "heap_min": 10, "pack": 0.4, "camp": 0.7, "trace": 0.3,
    # goods in the open (heap-sizes proposal): own = 1 - exp(-weight / heap_k), so 2 weight about 0.37 (the old pack), 10 about
    # 0.9 (the old heap), 40 and more about 1; a heap is "large" from 40 weight and "great" from 100; a close look judges each good
    # within a band of this ladder; one who attends to it counts it to about 1 (under 20) or 5 (calibrate)
    "heap_k": 4.34, "heap_large": 40, "heap_great": 100,
    "bands": [1, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 300, 500, 800, 1200, 2000],
    "body_days": 10,                                                # "dead some days", then bones to the season's end
    "rot_after": 2,                                                 # a body unburied this many days smells of rot
    # a beast that dies (D4-52): its carcass is as conspicuous as a body, a little less once only bones; edible the day after it died,
    # then the meat goes off; bones after some days. On a road it may leave nothing (it wandered off to die) or lie hidden off the
    # road. Meat by how it died, as a share of slaughter's (calibrate)
    "carcass": 0.9, "carcass_bones": 0.3, "carcass_bones_after": 6, "carcass_fresh_days": 1,
    "carcass_road": {"none": 0.3, "hidden": 0.3},
    "carcass_meat": {"starved": 0.25, "road": 0.5, "other": 0.5, "killed": 0.3, "sick": 0.6},
    # a carcass's stages by its size on the day's clock (brief 3 §2, calibrate): fresh this many days, then its rotting meat and offal
    # lose `rot` of themselves a night (x the season; nothing on a frozen night or under snow) until under `gone` of the first flesh,
    # when only bones are left. A person's body is a medium carcass for what comes to it (`body_mass` of flesh, D2-205)
    "carcass_size": {"cow": "large", "ox": "large", "bull": "large", "calf": "medium", "body": "medium", "hen": "small", "hare": "small"},
    "carcass_sizes": {"small": {"fresh": 1, "rot": 0.6, "burn": {"units": 1, "firewood": 2}},
                      "medium": {"fresh": 1, "rot": 0.4, "burn": {"units": 2, "firewood": 6}},
                      "large": {"fresh": 2, "rot": 0.3, "burn": {"units": 4, "firewood": 12}}},
    "carcass_rot_season": {"spring": 1.0, "summer": 1.5, "autumn": 1.0, "winter": 0.5}, "carcass_gone": 0.05,
    "carcass_offal": 0.25, "body_mass": 30, "carcass_kg": 3.0,      # offal as a share of the meat; a unit of meat as kg of carrion
                                                                   # (3: a red deer's 33 units about its 90 kg; was 5 at 20 units, D2-258)
    "hidden": {"under brush": [0.2, 0.4], "buried": [0.03, 0.06], "off the road": [0.2, 0.2]},
    # a set snare or trap, seen (brief 2 §4; brief 4c §4; calibrate): its own conspicuousness empty, spent (sprung), with a beast
    # caught in it (`caught`, while the catch is fresh: up to `fresh_days` after the night it was caught), and x`birds` once the birds
    # come to a catch with flesh on it (`birds_after` days after its night); for one who knows the line and is on its parcel, the look
    # it is given (`knows`, a close look); a line emptied by another shows it for `robbed_days`; a spent one is about for `spent_days`
    "set": {"own": 0.12, "sprung": 0.05, "caught": 0.4, "fresh_days": 1, "birds_after": 2, "birds": 1.5, "knows": 0.9,
            "robbed_days": 2, "spent_days": 6},
}
