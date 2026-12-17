"""V0.5.1 手动验收。仅在全新目录中制作两个样片副本。"""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "fractions": ("分数", "size=53", "size=57", (1280, 720, 639)),
    "buoyancy-scale": ("浮力", "size=41", "size=43", (720, 1280, 819)),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stamp(path):
    return sha(path), path.stat().st_mtime_ns


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"


def measure(folder, legacy):
    name = folder.name
    word, old, new, spec = CASES[name]
    source = ROOT / "projects" / name
    folder.mkdir()
    for key in ("project", "storyboard", "timeline"):
        shutil.copyfile(source / f"{key}.json", folder / f"{key}.json")
    shutil.copytree(
        source / "scenes",
        folder / "scenes",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    out = folder / "previews"
    first, second = [out / f"scenes/scene_0{i}.mp4" for i in (1, 2)]
    movie = out / f"{name}.mp4"
    summary = [] if legacy else ["--summary"]
    payload = {}

    def run(tool, *args, status=0):
        proc = subprocess.run(
            ["uv", "run", f"scripts/{tool}.py", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != status:
            raise RuntimeError(f"{args}: {proc.stdout}{proc.stderr}")
        return proc.stdout + proc.stderr

    def build(command, *args, **kwargs):
        return run("video_build", command, folder, "--preview", *args, **kwargs)

    def review(label):
        text = build("quality", *summary)
        report = read(out / "quality.json")
        assert report["srt_matches"] and report["errors"] == 0
        assert [c["status"] for c in report["checks"]] == ["manual"] * 3
        if legacy:
            text += compact([c for c in report["checks"] if c["status"] != "pass"])
            text += compact(report["manual_review"])
        payload[label] = text
        verify = read(out / "verify.json")
        assert (verify["width"], verify["height"], verify["frames"]) == spec
        assert (
            verify["fps"],
            verify["video"],
            verify["audio"],
            verify["captions"],
        ) == (30, "h264", "aac", 6)
        assert (
            verify["duration_ms"]
            == verify["audio_duration_ms"]
            == verify["playback_ms"]
            == spec[2] * 1000 // 30
        )
        pause = read(out / "timeline.json")["scenes"][0]["shots"][-1]
        assert pause["shot_id"] == "think" and pause["duration_ms"] == 5000
        assert not any(pause[k] for k in ("actions", "speech", "captions"))
        return {
            p.name: sha(p)
            for p in (
                movie,
                out / "subtitles.srt",
                out / "narration.wav",
                out / "quality.json",
            )
        }

    if legacy:
        payload["plan"] = run("video_project", "check", folder)
        payload["plan"] += compact(read(folder / "storyboard.json")) + compact(
            read(folder / "timeline.json")
        )
    else:
        payload["plan"] = run("video_project", "check", folder, "--summary", "--id", "scene_02")
    scope = [] if legacy else ["--catalog-only"]
    payload["find"] = run("component_reuse", "--find", word, *scope)
    payload["cold"] = build("voice", *summary)

    def recordings():
        return {str(p.relative_to(folder)): stamp(p) for p in folder.glob("audio/generated/**/*.wav")}

    clips = recordings()
    assert len(clips) == (3 if name == "fractions" else 6)
    payload["warm"] = build("build", "--no-cover", *summary)
    assert recordings() == clips
    if not legacy:
        assert json.loads(payload["cold"])["speech"] == {
            "generated": len(clips),
            "cached": 0,
            "provided": 0,
            "overruns": [],
        }
        assert json.loads(payload["warm"])["speech"] == {
            "generated": 0,
            "cached": len(clips),
            "provided": 0,
            "overruns": [],
        }
    initial = review("review")
    shutil.copyfile(movie, folder / "initial.mp4")
    kept, changed = stamp(first), stamp(second)
    scene = folder / "scenes/scene_02.py"
    code = scene.read_text(encoding="utf-8")
    assert code.count(old) == 1
    scene.write_text(code.replace(old, new), encoding="utf-8")
    payload["edit"] = build("render", "--scene", "scene_02") + build("compose")
    final = review("recheck")
    assert stamp(first) == kept and stamp(second)[0] != changed[0] and recordings() == clips
    assert initial[movie.name] != final[movie.name]
    assert all(initial[k] == final[k] for k in initial if k != movie.name)
    shared = folder / "scenes/shared_test.py"
    with shared.open("x", encoding="utf-8") as stream:
        stream.write("# shared dependency\n")
    rejection = build("compose", status=1)
    assert "scene_01" in rejection and "过期" in rejection and sha(movie) == final[movie.name]
    if not legacy:
        assert "scene_02" in rejection
    shared.unlink()
    (folder / "rejection.txt").write_text(rejection, encoding="utf-8")
    (folder / "payload.txt").write_text("".join(payload.values()), encoding="utf-8")
    counts = {k: len(v.encode()) for k, v in payload.items()}
    return {
        "bytes": counts,
        "total": sum(counts.values()),
        "first": kept,
        "before": initial,
        "after": final,
        "wavs": len(clips),
        "second": [changed[0], sha(second)],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--legacy", action="store_true", help="使用 V0.5 原命令及读取方式")
    args = parser.parse_args()
    root = args.destination.resolve()
    root.mkdir()
    results = {}
    for project in CASES:
        results[project] = measure(root / project, args.legacy)
        print(project, results[project]["bytes"], results[project]["total"], flush=True)
        (root / "metrics.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
