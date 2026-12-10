"""Tests from tests/test_cybertron2_package_f.py that reach inside bots (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""



def test_the_bots_gather_firewood_by_the_best_way_they_can_and_none_with_no_package_giving_it(monkeypatch):
    from cybertron2.engine.features.bots import livelihood as BLV

    class Day:
        def __init__(self, knows):
            self.k = knows

        def knows(self, t):
            return self.k

    assert BLV.fuel_way(Day(True), True) == "cut"                              # young growth with a tool, known: 5 a unit
    assert BLV.fuel_way(Day(False), True) == "firewood"                        # not known: dead wood by hand, 3 a unit
    assert BLV.fuel_way(Day(True), False) == "firewood"                        # no tool in hand
    from cybertron2.engine.features.bots import livelihood as BLL                # white-box: the techniques the bots read
    monkeypatch.setattr(BLL, "TECHNIQUES", {k: v for k, v in BLL.TECHNIQUES.items() if v.get("gives") != "firewood"})
    assert BLV.fuel_way(Day(True), True) is None                               # the woods not installed: no way to gather it
