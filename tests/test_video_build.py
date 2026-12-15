import copy
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from scripts import video_build as build
from scripts import video_project as vp
from scripts import video_timing as timing


def example_recordings():
    return {
        ("scene_01", "divide", "setup"): ("audio/setup.wav", 4500),
        ("scene_01", "divide", "ask"): ("audio/ask.wav", 1800),
        ("scene_02", "compare", "explain"): ("audio/explain.wav", 7150)
    }


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.project, self.board, self.plan, _ = vp.validate(vp.TEMPLATE)
        self.inputs = example_recordings()

    def test_subtitles_follow_recordings_across_scene_boundary(self):
        before = copy.deepcopy(self.plan)
        track = timing.retime(self.plan, self.inputs)
        self.assertEqual(self.plan, before)
        self.assertEqual(track["timing"], "measured")
        captions = timing.srt(track)
        self.assertIn("00:00:00,000 --> 00:00:01,800", captions)
        self.assertIn("00:00:05,000 --> 00:00:06,800", captions)
        self.assertIn("00:00:12,200 --> 00:00:13,888", captions)
        self.assertIn("00:00:19,350", captions)
        self.assertEqual(timing.srt_time(3601023), "01:00:01,023")

    def test_long_speech_moves_following_events_without_cutting_pause(self):
        self.inputs["scene_01", "divide", "setup"] = ("audio/setup.wav", 5500)
        track = timing.retime(self.plan, self.inputs)
        first, pause, last = list(timing.shots(track))
        self.assertEqual(first[2]["speech"][1]["start_ms"], 5500)
        self.assertEqual(first[2]["captions"][-1]["start_ms"], 5500)
        self.assertEqual(pause[0], 7300)
        self.assertEqual(pause[2]["duration_ms"], 5000)
        self.assertEqual(last[0], 12300)
        self.assertIn("00:00:12,500", timing.srt(track))

    def test_excess_overrun_does_not_silently_pass(self):
        self.inputs["scene_01", "divide", "setup"] = ("audio/setup.wav", 6500)
        track = timing.retime(self.plan, self.inputs)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "audio").mkdir()
            for path, _ in self.inputs.values():
                (folder/path).touch()
            with self.assertRaisesRegex(ValueError, "超出目标"):
                vp.validate_documents(folder, self.project, self.board, track)

    def test_independent_caption_and_no_speech(self):
        shot = dict(shot_id="quiz", actions=[], speech=[], duration_ms=1000,
                    captions=[dict(start_ms=150, duration_ms=800, text="第 0 位")])
        timeline = {"scenes": [dict(scene_id="swap", shots=[shot])]}
        self.assertEqual(timing.srt(timeline), "1\n00:00:00,150 --> 00:00:00,950\n第 0 位\n")
        self.assertEqual(build.dimensions({"video": dict(width=1080, height=1920, fps=60)}, True),
                         (720, 1280, 30))

    def test_pcm_placement_and_pause_are_sample_accurate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "track.wav"
            timeline = timing.retime(self.plan, self.inputs)
            with patch.object(build, "pcm", return_value=b"\x12\x34"*48):
                build.write_audio(Path(tmp), path, timeline, 20000)
            with wave.open(str(path), "rb") as audio:
                self.assertEqual(audio.getnframes(), 20*48000)
                audio.setpos(7*48000)
                self.assertFalse(any(audio.readframes(5*48000)))
                audio.setpos(12200*48)
                self.assertEqual(audio.readframes(1), b"\x12\x34")


class EncodingTests(unittest.TestCase):
    def test_held_frames_silent_concat_and_stale_segment_rejection(self):
        try:
            build.binary("ffmpeg")
            build.binary("ffprobe")
        except ValueError as exc:
            self.skipTest(str(exc))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            out = folder / "output"
            clips = out / "scenes"
            clips.mkdir(parents=True)
            track = {"scenes": []}
            for sid, color in (("first", "red"), ("second", "blue")):
                track["scenes"].append(dict(scene_id=sid, shots=[
                    dict(duration_ms=1000, captions=[], shot_id="hold", actions=[], speech=[])]))
                # 一帧持续整秒，容易在可变帧率转恒定帧率时丢失尾帧时长。
                build.ff("-f", "lavfi", "-i", f"color=c={color}:s=160x90:r=1:d=1",
                         "-c:v", "libx264", clips / f"{sid}.mp4")
            size = (160, 90, 30)
            target = out / "silent.mp4"
            build.compose(out, track, False, size, target)
            report = build.check_video(target, size, 2000, final=True, audio=False)
            self.assertEqual(report["frames"], 60)
            self.assertIsNone(report["audio"])
            frames = build.ff("-i", target, "-vf", "scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
            self.assertGreater(frames[29*3], 200)
            self.assertGreater(frames[30*3+2], 200)
            (folder / "scenes").mkdir()
            (folder / "scenes/first.py").write_text("# changed")
            docs = ({"style": "light", "renderer": "manimgx"}, {"scenes": [{"id": "first"}]})
            with self.assertRaisesRegex(ValueError, "已过期"):
                build.render(folder, out, docs, track, size, compose_only=True)
