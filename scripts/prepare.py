"""Prepare an exact upstream Tasmota checkout for one language build."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def prepare(tree: Path, language: str) -> None:
    if not re.fullmatch(r"[a-z]{2}_[A-Z]{2}", language):
        raise ValueError("Invalid locale")
    if not (tree / "tasmota/language" / (language + ".h")).is_file():
        raise ValueError("Language not available in this Tasmota version")
    patch = ROOT / "source/plum-bridge.patch"
    subprocess.run(["git", "-C", str(tree), "apply", "--check", str(patch)], check=True)
    subprocess.run(["git", "-C", str(tree), "apply", str(patch)], check=True)
    override = (ROOT / "source/platformio_override.ini").read_text()
    assert override.count("-DMY_LANGUAGE=pl_PL") == 1
    (tree / "platformio_override.ini").write_text(
        override.replace("-DMY_LANGUAGE=pl_PL", "-DMY_LANGUAGE=" + language)
    )
    shutil.copyfile(
        ROOT / "source/user_config_override.h",
        tree / "tasmota/user_config_override.h",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("language")
    args = parser.parse_args()
    prepare(args.tree.resolve(), args.language)
