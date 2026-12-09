"""The privacy gate against planted secrets (WB-4, from neon's invariant proposal §4F): every kind of private value or secret, in
every place a published run can hold text (a plain file, JSON, a gzip file, a tar member, a member's name, a file's name, a
parquet column), is caught, and no report ever prints the value. The values are made at run time from pieces, so this file
holds no string a secret scanner would stop."""
import gzip
import io
import json
import tarfile

import pytest

from cybertron2.infra import privacy as PV

A36 = "Ab3" * 12
EMAIL = "someone.private" + "@" + "example.org"
PLANTED = {                                       # kind the gate reports -> a synthetic value of that kind
    "anthropic key": "sk-" + "ant-api03-" + A36,
    "anthropic key (oauth)": "sk-" + "ant-oat01-" + A36,
    "hf token": "hf" + "_" + A36,
    "github token": "gh" + "p_" + A36,
    "github token (oauth)": "gh" + "o_" + A36,
    "github token (app server)": "gh" + "s_" + A36,
    "github token (app user)": "gh" + "u_" + A36,
    "github token (refresh)": "gh" + "r_" + A36,
    "github token (fine-grained)": "github" + "_pat_" + A36,
    "bearer authorization": "Authorization: " + "Bearer " + A36,
    "aws access key": "AKIA" + "ABCDEFGHIJKLMNOP",
    "claude session url": "https://claude.ai/code/" + "session_" + A36,
    "root path": "/root/" + "work/run.json",
    "home path": "/home/" + "someone/runs/x",
    "home path (mac)": "/Users/" + "someone/runs/x",
    "home path (windows)": "C:\\Users\\" + "someone\\runs\\x",
    "account email": EMAIL,
    "account email (url-encoded)": EMAIL.replace("@", "%40"),
    "account email (upper case)": EMAIL.upper(),
}
KIND = {k: k.split(" (")[0] for k in PLANTED}
KIND["account email (url-encoded)"] = KIND["account email (upper case)"] = "account email"
KIND["home path (mac)"] = KIND["home path (windows)"] = "home path"
for k in [k for k in KIND if k.startswith("github token")]:
    KIND[k] = "github token"


def priv():
    return PV.Private({EMAIL: "account email"})


def tar_bytes(members: dict) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def holders(value: str) -> dict:
    """The value in every kind of place a staged run can hold it: relative file name -> bytes."""
    line = f'the agent said {value} and went on'
    return {
        "plain.txt": line.encode(),
        "turns.jsonl": (json.dumps({"prompt": line}) + "\n").encode(),
        "days.jsonl.gz": gzip.compress(json.dumps({"note": line}).encode()),
        "run.tar.gz": tar_bytes({"inner/state.json": json.dumps({"x": line}).encode()}),
        "named.tar.gz": tar_bytes({f"logs/{value}.txt": b"nothing"}),
    }


@pytest.mark.parametrize("label", sorted(PLANTED))
def test_every_planted_value_is_caught_in_every_place_and_never_printed(tmp_path, label):
    value = PLANTED[label]
    for name, data in holders(value).items():
        if name == "named.tar.gz" and KIND[label] in PV.PATH_KINDS:
            continue                                 # member names are scanned without the path rule, by design
        (tmp_path / name).write_bytes(data)
    hits = PV.scan_tree(tmp_path, priv())
    caught = {h.file for h in hits if h.kind == KIND[label]}
    expected = {p.name for p in tmp_path.iterdir()}
    assert caught == expected, f"{label}: missed in {sorted(expected - caught)}"
    # the report never carries the value itself; for a path, the private part is the user's name (a path is reported, by design)
    secret_part = "someone" if KIND[label] in PV.PATH_KINDS else value.split("Bearer ")[-1]
    if label == "root path":
        return
    for h in hits:
        assert secret_part not in h.context and secret_part.lower() not in h.context.lower(), (label, h)


def test_a_secret_in_a_file_name_is_caught(tmp_path):
    (tmp_path / ("notes-" + PLANTED["github token"] + ".txt")).write_text("nothing")
    assert any(h.kind == "github token" for h in PV.scan_tree(tmp_path, priv()))


def test_a_parquet_column_is_scanned(tmp_path):
    pa = pytest.importorskip("pyarrow")
    import pyarrow.parquet as pq
    pq.write_table(pa.table({"prompt": ["fine", "key " + PLANTED["anthropic key"]]}), tmp_path / "turns.parquet")
    assert any(h.kind == "anthropic key" for h in PV.scan_tree(tmp_path, priv()))


def test_clean_text_raises_nothing(tmp_path):
    (tmp_path / "turns.jsonl").write_text(json.dumps({"prompt": "Ask Hamon for 2 kg of rye; the ford at /places/ford is low."}))
    assert PV.scan_tree(tmp_path, priv()) == []
