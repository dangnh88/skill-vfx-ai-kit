"""Check the built animation and its audio cue. Run after python3 build.py."""

import json
from pathlib import Path
import wave

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"


def frame(key):
    return round(key["t"] * 60)


def main():
    spec = json.loads((BUILD / "effects.json").read_text())
    effect = spec["effects"]["celestial_seal"]
    layers = effect["layers"]
    assert effect["duration"] == 3
    assert effect["shake"][0]["at"] == 1.6

    for layer in layers:
        texture = layer.get("image") or layer.get("particles")
        if texture:
            assert texture in spec["textures"]
            assert (BUILD / "textures" / (texture + ".png")).is_file()
        else:
            assert layer.get("paths") or layer.get("ellipse")
        if "keys" in layer:
            frames = list(map(frame, layer["keys"]))
            assert frames == sorted(set(frames)), (texture, frames)
            if layer.get("role") != "caster":
                assert frames[-1] <= 180 and layer["keys"][-1]["a"] == 0
        else:
            emitter = layer["emitter"]
            expiry = layer["delay"] + emitter["emit"] + emitter["life"] + emitter["life_var"]
            assert 0 < emitter["emit"] and expiry + 1 / 45 < effect["duration"]

    (stamp,) = [layer for layer in layers if layer.get("image") == "seal_jade"]
    assert stamp["breakup"] == "descending"
    pose = {}
    poses = {}
    for key in stamp["keys"]:
        pose.update(key)
        assert pose.get("x", 0) == 0
        poses[frame(key)] = pose.copy()
    assert poses[78]["y"] > 0 and poses[96]["y"] == 0 and poses[96]["ease"] == "in"
    for field in ("y", "s", "a"):
        assert poses[96][field] == poses[101][field] == poses[132][field]
    assert poses[132]["wash"] == 0 and poses[159]["wash"] == 1
    for group, count, onset in [("inner", 15, 96), ("outer", 21, 105)]:
        stones = [layer for layer in layers if layer.get("group") == group]
        assert len(stones) == count
        assert min(frame(layer["keys"][0]) for layer in stones) == onset

    with wave.open(str(ROOT / effect["sound"])) as cue:
        assert (cue.getnchannels(), cue.getsampwidth(), cue.getframerate()) == (1, 2, 48000)
        assert cue.getnframes() == 144000
    print("Verified the straight descent, impact hold, two stone rings, dissolve and 3 s cue.")


if __name__ == "__main__":
    main()
