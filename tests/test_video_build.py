import copy
import shutil
import tempfile
import unittest
import wave
from array import array
from pathlib import Path
from unittest.mock import Mock, patch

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
        # 第二幕统一顺延 1 秒停留和 0.3 秒交叉淡化。
        self.assertIn("00:00:13,500 --> 00:00:15,188", captions)
        self.assertIn("00:00:20,650", captions)
        self.assertEqual(timing.srt_time(3601023), "01:00:01,023")

    def test_long_speech_moves_following_events_without_cutting_pause(self):
        self.inputs["scene_01", "divide", "setup"] = ("audio/setup.wav", 5500)
        track = timing.retime(self.plan, self.inputs)
        first, pause, last = list(timing.shots(track))
        self.assertEqual(first[2]["speech"][1]["start_ms"], 5500)
        self.assertEqual(first[2]["captions"][-1]["start_ms"], 5500)
        self.assertEqual(pause[0], 7300)
        self.assertEqual(pause[2]["duration_ms"], 5000)
        self.assertEqual(last[0], 13600)
        self.assertIn("00:00:13,800", timing.srt(track))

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
                build.write_audio(Path(tmp), path, timeline, 21300)
            with wave.open(str(path), "rb") as audio:
                self.assertEqual(audio.getnframes(), 21300*48)
                audio.setpos(7*48000)
                self.assertFalse(any(audio.readframes(6300*48)))
                audio.setpos(13500*48)
                self.assertEqual(audio.readframes(1), b"\x12\x34")


class SpeechTests(unittest.TestCase):
    def test_rate_can_be_set_per_scene_or_overridden(self):
        self.assertIsNone(build.say_rate({}, None))
        scene = {"id": "scene_01", "parameters": {"say_rate": 190}}
        self.assertEqual(build.say_rate(scene, None), 190)
        self.assertEqual(build.say_rate(scene, 155), 155)
        for invalid in (0, -1, "190", True):
            scene["parameters"]["say_rate"] = invalid
            with self.assertRaisesRegex(ValueError, "scene_01"):
                build.say_rate(scene, None)

    def test_piper_cache_depends_on_voice_and_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            voice = Mock(key=["piper", "model-a", 0.89])
            voice.write.side_effect = lambda text, path: path.write_bytes(b"sample" * 12)
            def synth(text):
                return build.speech_file(folder, ("scene_01", "shot", "intro"),
                                         text, "Tingting", None, voice)

            first = synth("你好")
            self.assertEqual(first, synth("你好"))
            voice.write.assert_called_once()
            self.assertNotEqual(first, synth("早上好"))
            voice.key = ["piper", "model-b", 0.89]
            self.assertNotEqual(first, synth("你好"))
            voice.key = ["piper", "model-a", 1.0]
            self.assertNotEqual(first, synth("你好"))


class CoverTests(unittest.TestCase):
    def test_build_cover_source_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in vp.FILES:
                shutil.copy(vp.TEMPLATE / f"{name}.json", folder)
            title = vp.read_json(folder / "project.json")["title"]
            (folder / "assets/cover").mkdir(parents=True)

            def selected(*flags):
                argv = ["video_build.py", "build", tmp, "--silent", *flags]
                with patch("sys.argv", argv), patch.object(build, "render_cover") as cover, \
                        patch.object(build, "prepare", side_effect=StopIteration):
                    with self.assertRaises(StopIteration):
                        build.main()
                    return cover.call_args.args[-1] if cover.called else None

            self.assertEqual(selected(), "manimgx")
            for ratio in build.COVER_SIZES:
                dest = folder / "output" / ratio
                dest.mkdir(parents=True)
                (dest / (title + ".png")).touch()
            self.assertEqual(selected("--preview"), "reuse")
            self.assertEqual(selected(), "reuse")
            self.assertEqual(selected("--cover-source", "manimgx"), "manimgx")
            self.assertEqual(selected("--cover-source", "ai"), "ai")
            self.assertIsNone(selected("--no-cover"))

    def test_landscape_can_wrap_beside_subject(self):
        lines = ["为什么", "黑洞的照片", "长这样？"]
        title = "".join(lines)
        ass = build.cover_text(title, lines, 1600, 1200)
        self.assertEqual([s.split("}")[-1] for s in ass.splitlines() if s.startswith("Dialogue:")], lines)
        colors = [s.split(",")[3] for s in ass.splitlines() if s.startswith("Style:")]
        self.assertEqual(colors, ["&H00F0FAFF", "&H00F0FAFF", "&H004CBCFF"])
        with self.assertRaisesRegex(ValueError, "两行"):
            build.cover_text(title, lines, 1200, 1600)

    def test_cover_pair_and_reuse_do_not_change_movie(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            project = vp.read_json(vp.TEMPLATE / "project.json")
            project["video"].update(width=1080, height=1920)
            build.save_json(folder / "project.json", project)
            art = folder / "assets/cover"
            art.mkdir(parents=True)
            name = project["title"] + ".png"
            title = art / "title.txt"
            title.write_text(project["title"].replace("，", "，\n"), encoding="utf-8")
            for ratio, dims in [("3x4", "300x400"), ("4x3", "400x300")]:
                build.ff("-f", "lavfi", "-i", f"color=s={dims}", "-frames:v", "1", art / f"{ratio}.png")
            out = folder / "output"
            out.mkdir()
            movie = out / "video-project.mp4"
            movie.write_bytes(b"original")
            argv = ["video_build.py", "cover", tmp, "--cover-source", "ai"]
            with patch("sys.argv", [*argv, "--preview"]):
                build.main()
            self.assertEqual(list(out.iterdir()), [movie])
            with patch("sys.argv", argv):
                build.main()
            for base, dims in [(out, (1200, 1600)), (folder / "previews", (720, 960))]:
                for ratio, size in (("3x4", dims), ("4x3", dims[::-1])):
                    build.check_cover(base / ratio / name, size)
                self.assertFalse((base / "cover.png").exists())
            originals = {f: f.read_bytes() for f in out.glob("*/*.png")}
            self.assertEqual(len(originals), 2)
            wide_title = art / "title-4x3.txt"
            wide_title.write_text("半张纸和\n四分之一张纸，\n哪块大？", encoding="utf-8")
            build.render_cover(folder, out, project, "ai")
            self.assertEqual((out / "3x4" / name).read_bytes(), originals[out / "3x4" / name])
            self.assertNotEqual((out / "4x3" / name).read_bytes(), originals[out / "4x3" / name])
            originals = {f: f.read_bytes() for f in originals}
            wide_title.write_text("半张纸和\n四分之一张纸\n哪块大？", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "片名"):
                build.render_cover(folder, out, project, "ai")
            wide_title.unlink()
            (art / "4x3.png").write_bytes((art / "3x4.png").read_bytes())
            with self.assertRaisesRegex(ValueError, "画幅"):
                build.render_cover(folder, out, project, "ai")
            title.write_text("半张纸\n哪块大？", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "片名"):
                build.render_cover(folder, out, project, "ai")
            art.rename(folder / "old-art")
            build.render_cover(folder, out, project, "reuse")
            self.assertEqual({f: f.read_bytes() for f in originals}, originals)
            self.assertEqual(movie.read_bytes(), b"original")
            (out / "4x3" / name).unlink()
            with self.assertRaisesRegex(ValueError, "缺少"):
                build.render_cover(folder, out, project, "reuse")
            self.assertEqual((out / "3x4" / name).read_bytes(), originals[out / "3x4" / name])

    @unittest.skipUnless(shutil.which("manimgx"), "未安装 ManimGX")
    def test_manimgx_default_with_or_without_ai_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            project = vp.read_json(vp.TEMPLATE / "project.json")
            build.save_json(folder / "project.json", project)
            argv = ["video_build.py", "cover", tmp]
            name = project["title"] + ".png"
            with patch("sys.argv", [*argv, "--preview"]):
                build.main()
            self.assertFalse((folder / "output").exists())
            for ratio, (w, h) in build.COVER_SIZES.items():
                build.check_cover(folder / "previews" / ratio / name, (w * 3 // 5, h * 3 // 5))

            # 即使有遗留的插画目录，默认也要从工程源码生成正式双版。
            (folder / "assets/cover").mkdir(parents=True)
            scene = folder / "cover.py"
            scene.write_text("from components.cover import CourseCover\n"
                             "class Cover(CourseCover):\n"
                             "    def draw_cover(self, project, w, h):\n"
                             "        self.add_title(project['title'], w, h, split_after='，')\n")
            with patch("sys.argv", argv):
                build.main()
            out = folder / "output"
            for ratio, size in build.COVER_SIZES.items():
                build.check_cover(out / ratio / name, size)
            images = {p: p.read_bytes() for p in out.rglob("*.png")}
            self.assertEqual(len(images), 2)
            self.assertFalse((out / "cover.png").exists())
            with self.assertRaisesRegex(ValueError, "缺少插画"):
                build.render_cover(folder, out, project, "ai")

            # 单独重做要执行源码，第二幅失败时不得覆盖第一幅或自动切到插画。
            scene.write_text("from components.cover import CourseCover\n"
                             "class Cover(CourseCover):\n"
                             "    def draw_cover(self, project, w, h):\n"
                             "        if w > h: raise ValueError('broken cover')\n"
                             "        super().draw_cover(project, w, h)\n")
            with self.assertRaises(ValueError):
                build.render_cover(folder, out, project)
            self.assertEqual({p: p.read_bytes() for p in images}, images)


class EncodingTests(unittest.TestCase):
    def test_music_requires_one_local_track(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build, "MUSIC_DIR", Path(tmp)):
            (Path(tmp) / ".hidden.mp3").touch()
            with self.assertRaisesRegex(ValueError, "放入"):
                build.default_music()
            for name in ("a.WAV", "b.mp3"):
                (Path(tmp) / name).touch()
            with self.assertRaisesRegex(ValueError, "只保留一首"):
                build.default_music()

    def test_music_flags_and_volume_validation(self):
        for flags in (["--music", "--silent"], ["--narration", "--silent"], ["--music-volume", "0.2"],
                      ["--music", "--music-volume", "nan"], ["--music", "--music-volume", "2"]):
            with self.subTest(flags=flags), patch("sys.argv", ["video_build.py", "build", ".", *flags]), \
                    patch("sys.stderr"), self.assertRaises(SystemExit) as error:
                build.main()
            self.assertEqual(error.exception.code, 2)

    def test_four_audio_modes_and_recompose(self):
        try:
            build.binary("ffmpeg")
            build.binary("ffprobe")
        except ValueError as exc:
            self.skipTest(str(exc))

        def render_clips(folder, out, docs, timeline, size, compose_only=False):
            if compose_only:
                return
            clips = out / "scenes"
            clips.mkdir()
            for scene in timeline["scenes"]:
                length = build.duration(scene) / 1000
                build.ff("-f", "lavfi", "-i", f"color=black:s=160x90:r={size[2]}:d={length}",
                         "-c:v", "libx264", clips / f"{scene['scene_id']}.mp4")

        def invoke(command, *flags):
            with patch("sys.argv", ["video_build.py", command, str(folder), *flags]):
                build.main()

        def level(samples, ms):
            return max(map(abs, samples[ms*48:(ms+50)*48]))

        with tempfile.TemporaryDirectory() as tmp, patch.object(build, "render", render_clips), \
                patch.object(build, "render_cover") as covers, \
                patch.object(build, "MUSIC_DIR", Path(tmp) / "music"):
            folder = Path(tmp).resolve()
            build.MUSIC_DIR.mkdir()
            (folder / "audio").mkdir()
            # 旁白仅占每句开头 1 秒，配乐需循环才能覆盖第 9 秒的思考停顿。
            music_path = build.MUSIC_DIR / "测试 配乐.MP3"
            for path, tone in [(folder / "audio/test.wav", "440:duration=1"),
                               (music_path, "880:duration=0.25")]:
                build.ff("-f", "lavfi", "-i", f"sine=frequency={tone}", "-ar", "48000", path)
            project, board, timeline, _ = vp.validate(vp.TEMPLATE)
            project["video"].update(width=160, height=90, fps=10)
            for _, _, shot in timing.shots(timeline):
                for line in shot["speech"]:
                    line["audio_path"] = "audio/test.wav"
            for name, data in zip(vp.FILES, (project, board, timeline)):
                build.save_json(folder / f"{name}.json", data)

            base = folder / "output"
            for narration, music, name in [(True, False, ""), (False, False, "silent"),
                                           (True, True, "narration-music"), (False, True, "music-only")]:
                flags = ["--narration" if narration else "--no-narration",
                         "--music" if music else "--no-music"]
                with self.subTest(flags=flags):
                    invoke("build" if not music else "compose", *flags)
                    invoke("verify", *flags)
                    report = vp.read_json(base / name / "verify.json")
                    self.assertEqual((report["narration"], report["music"]), (narration, music))
                    self.assertEqual(report["audio"], "aac" if narration or music else None)
                    movie = base / name / "video-project.mp4"
                    if narration or music:
                        samples = array("h", build.pcm(movie))
                        self.assertEqual(level(samples, 500) > 2500, narration)
                        self.assertEqual(level(samples, 9000) > 200, music)
                    if music:
                        before = level(samples, 9000)
                        self.assertAlmostEqual(level(samples, 21250), before, delta=before * 0.25)
                        source = base if narration else base / "silent"
                        self.assertEqual((base / name / "subtitles.srt").read_bytes(),
                                         (source / "subtitles.srt").read_bytes())
                        if not narration:
                            self.assertAlmostEqual(level(samples, 0), before, delta=before * 0.25)
                            invoke("compose", *flags, "--music-volume", "0.1")
                            quieter = array("h", build.pcm(movie))
                            self.assertLess(level(quieter, 9000), before / 2)
            self.assertIsNone(vp.read_json(base / "silent/verify.json")["audio"])
            self.assertEqual([c.args[1] for c in covers.call_args_list], [base, base])

            # 全量预览用长于成片的立体声音乐，20 秒内容与 1.3 秒幕间转场均保留。
            music_path.unlink()
            build.ff("-f", "lavfi", "-i", "sine=duration=22", "-ac", "2", build.MUSIC_DIR / "long.wav")
            invoke("build", "--preview", "--music", "--no-cover")
            self.assertEqual(covers.call_count, 2)
            preview = vp.read_json(folder / "previews/narration-music/verify.json")
            self.assertAlmostEqual(preview["audio_duration_ms"], 21300, delta=50)

    def test_silent_build_keeps_captions_and_isolates_both_sizes(self):
        # 用短色块代替 ManimGX，实际执行命令行、字幕烧录、编码和解码校验。
        try:
            build.binary("ffmpeg")
            build.binary("ffprobe")
        except ValueError as exc:
            self.skipTest(str(exc))

        def render_clip(folder, out, docs, timeline, size, **kwargs):
            clips = out / "scenes"
            clips.mkdir()
            w, h, fps = size
            build.ff("-f", "lavfi", "-i", f"color=black:s={w}x{h}:r={fps}:d=0.2",
                     "-c:v", "libx264", clips / "scene_01.mp4")

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            project, board, timeline, _ = vp.validate(vp.TEMPLATE)
            project["video"].update(target_duration_ms=200, tolerance_ms=0)
            scene = board["scenes"][0]
            shot = scene["shots"][0]
            shot.update(actions=[], narration=shot["narration"][:1])
            scene.update(estimated_duration_ms=200, shots=[shot])
            board["scenes"] = [scene]
            track = timeline["scenes"][0]
            item = track["shots"][0]
            item.update(duration_ms=200, actions=[], speech=item["speech"][:1],
                        captions=item["captions"][:1])
            item["speech"][0]["duration_ms"] = item["captions"][0]["duration_ms"] = 200
            track["shots"] = [item]
            timeline["scenes"] = [track]
            for name, data in zip(vp.FILES, (project, board, timeline)):
                build.save_json(folder / f"{name}.json", data)

            for flags, base, expected in [([], "output", (1920, 1080, 60)),
                                          (["--preview"], "previews", (1280, 720, 30))]:
                with self.subTest(mode=base):
                    parent = folder / base
                    parent.mkdir()
                    original = parent / "video-project.mp4"
                    original.write_bytes(b"original")
                    argv = ["video_build.py", "build", tmp, "--silent", *flags]
                    with patch("sys.argv", argv), patch.object(build, "render", render_clip), \
                            patch.object(build, "render_cover") as cover, \
                            patch.object(build, "speech_file") as speech:
                        build.main()
                        cover.assert_called_once_with(folder.resolve(), parent.resolve(), project, "manimgx")
                        speech.assert_not_called()
                    out = parent / "silent"
                    report = vp.read_json(out / "verify.json")
                    self.assertEqual((report["width"], report["height"], report["fps"]), expected)
                    self.assertIsNone(report["audio"])
                    self.assertFalse((out / "narration.wav").exists())
                    self.assertEqual((out / "subtitles.srt").read_text(), timing.srt(timeline))
                    self.assertEqual(original.read_bytes(), b"original")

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
            report = build.check_video(target, size, 3300, final=True, audio=False)
            self.assertEqual(report["frames"], 99)
            self.assertIsNone(report["audio"])
            frames = build.ff("-i", target, "-vf", "scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
            self.assertGreater(frames[29*3], 200)
            # 30 fps 下，30–59 帧保留红色，60–68 帧淡化，69 帧开始第二幕。
            self.assertGreater(frames[59*3], 200)
            self.assertGreater(frames[64*3], 50)
            self.assertGreater(frames[64*3+2], 50)
            self.assertGreater(frames[69*3+2], 200)
            (folder / "scenes").mkdir()
            (folder / "scenes/first.py").write_text("# changed")
            docs = ({"style": "light", "renderer": "manimgx"}, {"scenes": [{"id": "first"}]})
            with self.assertRaisesRegex(ValueError, "已过期"):
                build.render(folder, out, docs, track, size, compose_only=True)
