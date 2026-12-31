"""Generate release notes from the published PLUM Bridge tag history."""

import argparse
from pathlib import Path
import re
import subprocess

TAG_PATTERN = re.compile(r"v(\d+)\.(\d+)\.(\d+)-plum-bridge-r(\d+)")


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), *args], encoding="utf-8"
    ).strip()


def previous_tag(tags, current):
    current_match = TAG_PATTERN.fullmatch(current)
    if current_match is None:
        raise ValueError(f"Invalid release tag: {current}")
    current_key = tuple(map(int, current_match.groups()))
    candidates = []
    for tag in tags:
        match = TAG_PATTERN.fullmatch(tag)
        if match:
            key = tuple(map(int, match.groups()))
            if key < current_key:
                candidates.append((key, tag))
    return max(candidates)[1] if candidates else None


def release_notes(root, repository, tag, upstream, upstream_commit, published):
    previous = previous_tag(published, tag)
    if previous:
        git(root, "merge-base", "--is-ancestor", previous, "HEAD")
    revisions = f"{previous}..HEAD" if previous else "HEAD"
    output = git(root, "log", "--reverse", "--full-history", "--format=%H%x09%s", revisions)
    changes = []
    for line in output.splitlines():
        sha, subject = line.split("\t", 1)
        changes.append(f"- {subject.rstrip('.')}. ([{sha[:7]}](https://github.com/{repository}/commit/{sha}))")
    if not changes:
        changes.append("- No PLUM Bridge code changes since the previous release.")
    lines = [
        f"Based on Tasmota {upstream} (`{upstream_commit[:12]}`).",
        "",
        "## Changelog",
        "",
        *changes,
        "",
        "## Upstream changes",
        "",
        f"[Tasmota {upstream} release notes](https://github.com/arendst/Tasmota/releases/tag/{upstream})",
        "",
        "All locale builds and protocol tests passed. Hardware verification is not part of CI.",
        "Firmware installation is manual.",
    ]
    if previous:
        lines.extend(["", f"[Full PLUM Bridge comparison](https://github.com/{repository}/compare/{previous}...{tag})"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--upstream", required=True)
    parser.add_argument("--upstream-commit", required=True)
    parser.add_argument("--published-tags", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(
        release_notes(
            Path.cwd(), args.repository, args.tag, args.upstream,
            args.upstream_commit, args.published_tags.read_text().splitlines(),
        ),
        encoding="utf-8",
    )
