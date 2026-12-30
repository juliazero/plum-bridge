"""Validate and collect one language's two firmware artifacts."""

import argparse
import gzip
from pathlib import Path
import shutil

MAX_IMAGE_BYTES = 500 * 1024  # conservative limit for the supported 1 MiB target


def collect(tree: Path, output: Path, language: str) -> None:
    source = tree / "build_output/firmware"
    binary = source / "plum-bridge-native-test.bin"
    compressed = source / "plum-bridge-native-test.bin.gz"
    data = binary.read_bytes()
    if not data or data[0] != 0xE9 or len(data) > MAX_IMAGE_BYTES:
        raise ValueError("Invalid or oversized ESP8266 image")
    if gzip.decompress(compressed.read_bytes()) != data:
        raise ValueError("Compressed firmware does not match binary")
    if compressed.stat().st_size > MAX_IMAGE_BYTES:
        raise ValueError("Compressed firmware exceeds size budget")
    output.mkdir(parents=True, exist_ok=True)
    for file, suffix in ((binary, ".bin"), (compressed, ".bin.gz")):
        shutil.copyfile(file, output / ("plum-bridge-" + language + suffix))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("language")
    args = parser.parse_args()
    collect(args.tree, args.output, args.language)
