"""Package B (37.2's brief 02r §3): roads with stretches and landmarks, trouble and choices at departure, experience, meetings with a
conversation, finds, "On the way", and an edge with no landmarks behaving as before (D2-81, D2-86, D2-97, D2-104 to D2-113)."""


from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import load_spec

SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


WOOD = {"terrain": "woodland"}


FORD = {"terrain": "river valley", "stretches": {1: {"landmarks": ["ford"]}}}
