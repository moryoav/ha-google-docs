"""Build the Google Docs ZIP and release notes from a Git tag."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "google_docs"
ASSET_NAME = "google_docs.zip"
TAG_PATTERN = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")


def git(*args: str) -> bytes:
    """Read committed files using the repository's LF line endings."""
    return subprocess.check_output(
        ["git", "-c", "core.autocrlf=false", "-c", "core.eol=lf", *args],
        cwd=ROOT,
    )


def release_notes(changelog: str, version: str) -> str:
    """Return the notes from the matching changelog section."""
    heading = re.escape(version)
    section = re.search(
        rf"^## {heading}(?: - [^\n]+)?\n(.*?)(?=^## |\Z)",
        changelog,
        re.MULTILINE | re.DOTALL,
    )
    if section is None or not (notes := section[1].strip()):
        raise ValueError(f"CHANGELOG.md needs release notes under ## {version}")
    return notes + "\n"


def build(tag: str, output_dir: Path) -> Path:
    """Validate the tag and package its integration files at the ZIP root."""
    if not TAG_PATTERN.fullmatch(tag):
        raise ValueError(f"Expected a vX.Y.Z tag, got {tag!r}")

    version = tag[1:]
    tag_ref = f"refs/tags/{tag}^{{commit}}"
    commit = git("rev-parse", "--verify", tag_ref).decode().strip()
    hacs = json.loads(git("show", f"{commit}:hacs.json"))
    if hacs.get("zip_release") is not True or hacs.get("filename") != ASSET_NAME:
        raise ValueError(f"hacs.json must select {ASSET_NAME} as its ZIP release")
    if hacs.get("hide_default_branch") is not True:
        raise ValueError("hacs.json must hide the default branch for ZIP releases")

    project = tomllib.loads(git("show", f"{commit}:pyproject.toml").decode())["project"]
    lock = tomllib.loads(git("show", f"{commit}:uv.lock").decode())
    locked_project = next(
        (package for package in lock["package"] if package["name"] == project["name"]),
        {},
    )
    if project["version"] != version or locked_project.get("version") != version:
        raise ValueError(f"pyproject.toml and uv.lock must match {tag}")

    contents = git("archive", "--format=tar", f"{commit}:custom_components/{DOMAIN}")
    files = {}
    with tarfile.open(fileobj=BytesIO(contents)) as source:
        for member in source:
            if member.isdir():
                continue
            if not member.isfile() or (file := source.extractfile(member)) is None:
                raise ValueError(f"Expected a regular file: {member.name}")
            files[member.name] = file.read()

    required = {"__init__.py", "manifest.json", "brand/icon.png"}
    if missing := required - files.keys():
        raise ValueError(f"ZIP is missing integration files: {sorted(missing)}")
    manifest = json.loads(files["manifest.json"])
    if manifest.get("domain") != DOMAIN or manifest.get("version") != version:
        raise ValueError(f"The {DOMAIN} manifest must match {tag}")
    for name in ("LICENSE", "NOTICE"):
        files[name] = git("show", f"{commit}:{name}")
    notes = release_notes(git("show", f"{commit}:CHANGELOG.md").decode(), version)

    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / ASSET_NAME
    with zipfile.ZipFile(archive_path, "w") as archive:
        for name, content in sorted(files.items()):
            # Fixed metadata makes the same tag produce the same archive on reruns.
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, zipfile.ZIP_DEFLATED, compresslevel=9)

    with zipfile.ZipFile(archive_path) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP integrity check failed")
    (output_dir / "release_notes.md").write_text(notes, encoding="utf-8", newline="\n")
    return archive_path


def main() -> int:
    """Run the release builder."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="vX.Y.Z release tag")
    parser.add_argument("output_dir", type=Path, help="Directory for release artifacts")
    args = parser.parse_args()
    try:
        print(build(args.tag, args.output_dir))
    except (
        OSError,
        ValueError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as exc:
        print(f"HACS release build failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
