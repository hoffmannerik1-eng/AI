import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main


class StoryRendererSmokeTests(unittest.TestCase):
    def test_normalizes_string_characters_and_scene_objects(self):
        characters = main.normalize_characters(
            ["Motivation", "Ego", "Obsession", "Discipline"]
        )
        self.assertEqual(len(characters), 4)
        self.assertEqual(characters[3]["name"], "Discipline")
        self.assertTrue(characters[3]["clothing"])

        scenes = main.normalize_scenes([
            {"day": "DAY 1", "description": "Vier Figuren starten."},
            "Die Challenge wird schwieriger.",
            {"action": "Eine Figur entdeckt eine Lösung."},
            "Das Finale beginnt.",
        ])
        self.assertEqual(len(scenes), 4)
        self.assertEqual(scenes[0], "Vier Figuren starten.")
        self.assertIn("entdeckt", scenes[2])

    def test_local_renderer_creates_valid_video_with_four_string_characters(self):
        data = {
            "characters": ["Motivation", "Ego", "Obsession", "Discipline"],
            "scenes": [
                "Vier Figuren starten in einer bunten Stadt.",
                "Eine Figur entdeckt eine goldene Kiste.",
                "Die Gruppe rennt durch einen Wald.",
                "Alle vier erreichen gemeinsam das Ziel.",
            ],
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            old_out = main.OUT
            try:
                main.OUT = Path(temp_dir)
                output = Path(temp_dir) / "smoke-test.mp4"
                main.create_local_cartoon(output, data, 1.0)
                self.assertTrue(output.exists())
                self.assertGreater(output.stat().st_size, 10_000)
                probe = subprocess.run(
                    [
                        "ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height", "-show_entries",
                        "format=duration", "-of", "json", str(output),
                    ],
                    capture_output=True, text=True, check=True,
                )
                import json
                info = json.loads(probe.stdout)
                video_stream = next(
                    stream for stream in info["streams"]
                    if stream.get("codec_type") == "video"
                )
                self.assertEqual(video_stream["width"], 540)
                self.assertEqual(video_stream["height"], 960)
                self.assertGreater(float(info["format"]["duration"]), 0.5)
            finally:
                main.OUT = old_out


if __name__ == "__main__":
    unittest.main()
