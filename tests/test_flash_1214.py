import json
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Flash1214Tests(unittest.TestCase):
    def test_candidate_plans(self):
        path = ROOT / "src/local_ai/profiles.json"
        catalog = json.loads(path.read_text())
        profiles = catalog["profiles"]
        candidates = [k for k in profiles if k.endswith("-1214")]
        self.assertEqual(len(candidates), 8)
        for key in candidates:
            with self.subTest(profile=key):
                base = key.removesuffix("-1214")
                old = profiles[base]
                profile = profiles[key]
                self.assertEqual(
                    profile,
                    dict(
                        old,
                        model=old["model"] + "-1214",
                        validation="experimental-no-local-hardware",
                    ),
                )
                model = catalog["models"][profile["model"]]
                name = base.removesuffix("-cpu").removesuffix("-dspark")
                fixture = ROOT / "tests/fixtures" / (name + ".json")
                gpus = json.loads(fixture.read_text())["gpus"][: old["tp"]]
                result = subprocess.run(
                    [
                        str(ROOT / "local-ai"),
                        "server",
                        "plan",
                        "--profile",
                        key,
                        "--inventory",
                        str(fixture),
                        "--gpus",
                        ",".join(str(g["index"]) for g in gpus),
                    ],
                    text=True,
                    capture_output=True,
                    env=dict(os.environ, LOCAL_AI_CATALOG=str(path)),
                    timeout=15,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                spec = json.loads(result.stdout)["spec"]
                self.assertEqual(spec["image"], catalog["models"][old["model"]]["image"])
                self.assertIn("/models/DeepSeek-V4.1-Flash-1214", spec["args"])
                self.assertIn(model["served_name"], spec["args"])
