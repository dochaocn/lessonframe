import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from scripts import video_build as build
from scripts import video_project as vp
from scripts import video_timing as timing


class DurationTests(unittest.TestCase):
    def test_template_uses_playback_and_legacy_content_is_unchanged(self):
        project, board, track, content = vp.validate(vp.TEMPLATE)
        video = project["video"]
        self.assertEqual((video["duration_basis"], video["target_duration_ms"]), ("playback", 21300))
        self.assertEqual(content, 20000)
        video["target_duration_ms"] = content
        with self.assertRaisesRegex(ValueError, "正文 20000 ms，转场 1300 ms，播放 21300 ms"):
            vp.validate_documents(vp.TEMPLATE, project, board, track)
        del video["duration_basis"]
        self.assertEqual(vp.validate_documents(vp.TEMPLATE, project, board, track)[3], content)
        video["duration_basis"] = "unknown"
        with self.assertRaisesRegex(ValueError, "duration_basis"):
            vp.validate_documents(vp.TEMPLATE, project, board, track)

    def test_old_movie_uses_own_timeline_after_recomposing_other_version(self):
        folder = vp.ROOT / "projects/ship-buoyancy"
        project, board, track, content = vp.validate(folder)
        video = project["video"]
        self.assertEqual(content, 180000)
        times = timing.durations(track)
        self.assertEqual(times, {"content_ms": 180000, "transition_ms": 7800, "playback_ms": 187800})
        old = build.movie_gap(video, track, {"timeline_ms": content}, {"gap_ms": 1300})
        self.assertEqual(old, 0)
        self.assertEqual(build.movie_gap(video, track, {}, {}), 0)
        self.assertEqual(build.movie_gap(video, track, {"timeline_ms": 187800}, {}), 1300)
        self.assertEqual(timing.durations(track, old)["transition_ms"], 0)
        self.assertEqual(list(timing.shots(track))[-2][2]["duration_ms"], 5000)
        video.update(duration_basis="playback", tolerance_ms=2000)
        with self.assertRaisesRegex(ValueError, "187800 ms"):
            vp.validate_documents(folder, project, board, track)

    def test_single_scene_no_gap(self):
        track = {"scenes": [{"scene_id": "only", "shots": [{"duration_ms": 997}]}]}
        self.assertEqual(timing.durations(track), {"content_ms": 997, "transition_ms": 0, "playback_ms": 997})

    def test_seven_uneven_scenes_use_cumulative_frames_and_absolute_audio(self):
        # 每幕 211 ms，逐幕取整会让 30/60 fps 的末帧分别少 2 帧或多 2 帧。
        track = {"scenes": []}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).resolve()
            clips = out / "scenes"
            clips.mkdir()
            for index in range(7):
                sid = f"s{index}"
                event = {"start_ms": 11, "duration_ms": 100}
                shot = {
                    "duration_ms": 211,
                    "shot_id": "read",
                    "captions": [dict(event, text=str(index))],
                    "speech": [dict(event, audio_path="tone.wav")],
                }
                track["scenes"].append({"scene_id": sid, "shots": [shot]})
                build.ff(
                    "-f",
                    "lavfi",
                    "-i",
                    f"color={'white' if index % 2 else 'black'}:s=160x90:r=60:d=0.22",
                    "-c:v",
                    "libx264",
                    clips / f"{sid}.mp4",
                )
            with patch.object(build, "pcm", return_value=b"\x12\x34" * 4800):
                total = build.write_tracks(out, out, track, True, "test")
            self.assertEqual(total, 9277)
            self.assertIn("00:00:09,077 --> 00:00:09,177", (out / "subtitles.srt").read_text())
            with wave.open(str(out / "narration.wav"), "rb") as audio:
                self.assertEqual(audio.getnframes(), total * 48)
                for i in range(7):
                    audio.setpos((1511 * i + 11) * 48 - 1)
                    self.assertEqual(audio.readframes(2), b"\0\0\x12\x34")
            for fps, expected in [(30, 278), (60, 557)]:
                with self.subTest(fps=fps):
                    size = (160, 90, fps)
                    movie = out / "seven.mp4"
                    build.compose(out, track, True, size, movie)
                    report = build.check_video(movie, size, total, final=True, audio=True)
                    self.assertEqual(report["frames"], expected)
                    pixels = build.ff(
                        "-i", movie, "-vf", "scale=1:1", "-pix_fmt", "gray", "-f", "rawvideo", "-"
                    )
                    for i in range(7):
                        self.assertEqual(pixels[round(1511 * i * fps / 1000)] > 220, bool(i % 2))
