"""The evening's test of ages shown with what lies ahead, moved into life's folder: it calls life's age_line, which no engine code outside life uses (DA-25 R5)."""

from cybertron2.engine.features.life import api as LF
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.life import life as _LILIFE   # its own module: not an interface name (DA-25 R5)


SPEC = "cybertron2/specs/combe.yaml"


def _world(**kw):
    s = load_spec(SPEC)
    s.update(kw)
    return World(s)


def test_ages_are_shown_with_what_lies_ahead():
    w = _world(ages=True)
    assert "You are 52 days old" in _LILIFE.age_line(w, "Ivo") and "turn elder at 96 days old (in 44)" in _LILIFE.age_line(w, "Ivo")
    assert "Margery is 52 days old, and turns elder in 44" in _LILIFE.age_line(w, "Ivo")
    assert "come of age at 36 days old" in _LILIFE.age_line(w, "Everard")
    assert _LILIFE.age_line(_world(), "Ivo") == ""                                  # off unless the world asks for it
