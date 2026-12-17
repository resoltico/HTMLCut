#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Prepare and carry verified, short-named Linux assets through cargo-dist."""

import argparse
import copy
import gzip
import hashlib
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile


TARGETS = {
    "x86_64-unknown-linux-musl": ("x64", "Advanced Micro Devices X86-64"),
    "aarch64-unknown-linux-musl": ("arm64", "AArch64"),
}


def archive_names(target: str) -> tuple[str, str]:
    architecture, _ = TARGETS[target]
    return f"htmlcut-{target}.tar.gz", f"htmlcut-linux-musl-{architecture}.tar.gz"


def manifest(path: Path) -> dict[str, str]:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular checksum manifest: {path}")
    entries = {}
    for line in path.read_text(encoding="ascii").splitlines():
        if not line:
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *]([^/\\]+)", line)
        if not match or match[2] in entries:
            raise ValueError(f"Malformed or duplicate checksum entry in {path}")
        entries[match[2]] = match[1].lower()
    return entries


def write_manifest(path: Path, entries: dict[str, str]) -> None:
    path.write_text("".join(f"{digest} *{name}\n" for name, digest in entries.items()),
                    encoding="ascii", newline="\n")


def digest(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular archive: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_elf(path: Path, machine: str) -> None:
    details = subprocess.check_output(
        ["readelf", "-W", "-h", "-l", "-d", str(path)], text=True,
        env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
    )
    fields = dict(line.strip().split(":", 1) for line in details.splitlines()
                  if ":" in line and line.startswith("  "))
    if (fields.get("Machine", "").strip() != machine
            or fields.get("Class", "").strip() != "ELF64"
            or "little endian" not in fields.get("Data", "")
            or fields.get("Type", "").split()[:1] not in [["EXEC"], ["DYN"]]):
        raise ValueError(f"Expected a 64-bit Linux executable for {machine}")
    if re.search(r"^\s*INTERP\s|\(NEEDED\)", details, re.MULTILINE):
        raise ValueError("Linux archive requires a dynamic loader or shared libraries")


def repack(source: Path, destination: Path, machine: str) -> None:
    old_root = source.name.removesuffix(".tar.gz")
    new_root = destination.name.removesuffix(".tar.gz")
    executable = f"{old_root}/htmlcut"
    seen = set()
    with tempfile.TemporaryDirectory() as work, tarfile.open(source, "r:gz") as incoming:
        binary = Path(work) / "htmlcut"
        with destination.open("wb") as stream, gzip.GzipFile(
            filename="", fileobj=stream, mode="wb", mtime=0
        ) as compressed, tarfile.open(fileobj=compressed, mode="w") as outgoing:
            for member in incoming:
                parts = PurePosixPath(member.name).parts
                if (not parts or parts[0] != old_root or ".." in parts
                        or "/".join(parts) != member.name or member.name in seen
                        or not (member.isdir() or member.isfile())):
                    raise ValueError(f"Unexpected member in {source.name}: {member.name}")
                seen.add(member.name)
                rewritten = copy.copy(member)
                rewritten.name = "/".join((new_root, *parts[1:]))
                rewritten.pax_headers = {key: value for key, value in member.pax_headers.items()
                                         if key != "path"}
                payload = incoming.extractfile(member) if member.isfile() else None
                if member.name == executable and payload is not None:
                    with binary.open("wb") as candidate:
                        shutil.copyfileobj(payload, candidate)
                    verify_elf(binary, machine)
                    payload.seek(0)
                outgoing.addfile(rewritten, payload)
        if not binary.is_file():
            raise ValueError(f"Missing packaged executable: {executable}")


def prepare(directory: Path, output: Path, target: str | None = None) -> None:
    targets = (target,) if target else tuple(TARGETS)
    expected = {archive_names(item)[0] for item in targets}
    found = {path.name for path in directory.glob("htmlcut-*linux*.tar.gz")}
    if found != expected:
        raise ValueError(f"Unexpected Linux archive set: expected {sorted(expected)}, got {sorted(found)}")
    if target:
        original = manifest(directory / (archive_names(target)[0] + ".sha256"))
    else:
        original = manifest(directory / "sha256.sum")
    if {name for name in original if re.fullmatch(r"htmlcut-.*linux.*\.tar\.gz", name)} != expected:
        raise ValueError("Original manifest lists a different Linux archive set")
    output.mkdir()
    updated = dict(original)
    for item in targets:
        old, new = archive_names(item)
        checksum = digest(directory / old)
        if original.get(old) != checksum or manifest(directory / (old + ".sha256")) != {old: checksum}:
            raise ValueError(f"Original checksums do not match {old}")
        if new in updated:
            raise ValueError(f"Public archive name already appears in the original manifest: {new}")
        repack(directory / old, output / new, TARGETS[item][1])
        new_digest = digest(output / new)
        del updated[old]
        updated[new] = new_digest
        write_manifest(output / (new + ".sha256"), {new: new_digest})
    write_manifest(output / "sha256.sum", updated)


def publish(directory: Path) -> None:
    prepared = directory / "public-linux"
    original = manifest(directory / "sha256.sum")
    updated = manifest(prepared / "sha256.sum")
    for name, checksum in original.items():
        if digest(directory / name) != checksum:
            raise ValueError(f"Retained release file failed its original checksum: {name}")
    expected = dict(original)
    files = {"sha256.sum"}
    for target in TARGETS:
        old, new = archive_names(target)
        original_checksum = expected.pop(old, None)
        if (directory / new).exists() or manifest(directory / (old + ".sha256")) != {old: original_checksum}:
            raise ValueError(f"Unexpected original release file: {old} or {new}")
        new_digest = digest(prepared / new)
        if manifest(prepared / (new + ".sha256")) != {new: new_digest}:
            raise ValueError(f"Prepared sidecar does not match {new}")
        expected[new] = new_digest
        files.update((new, new + ".sha256"))
    if updated != expected or {path.name for path in prepared.iterdir()} != files:
        raise ValueError("Prepared Linux artifact set or checksums differ from the qualified inputs")
    for target in TARGETS:
        old, _ = archive_names(target)
        (directory / old).unlink()
        (directory / (old + ".sha256")).unlink()
    for name in sorted(files):
        (prepared / name).replace(directory / name)
    prepared.rmdir()


def release_notes(body: str, tag: str) -> str:
    """Rewrite cargo-dist links for this release, preserving older download URLs."""
    release_url = re.escape(f"https://github.com/resoltico/HTMLCut/releases/download/{tag}/")
    for target in TARGETS:
        old, new = archive_names(target)
        pattern = rf"\[([^\]\n]*)\]\(({release_url})({re.escape(old)}(?:\.sha256)?)\)"
        def replace_link(match: re.Match[str]) -> str:
            label, url, filename = match.groups()
            if label in (old, old + ".sha256"):
                label = new + label.removeprefix(old)
            return f"[{label}]({url}{new}{filename.removeprefix(old)})"

        body = re.sub(pattern, replace_link, body)
    return body


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    stage = commands.add_parser("prepare")
    stage.add_argument("directory", type=Path)
    stage.add_argument("output", type=Path)
    stage.add_argument("--target", choices=TARGETS)
    host = commands.add_parser("publish")
    host.add_argument("directory", type=Path)
    notes = commands.add_parser("notes")
    notes.add_argument("tag")
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.directory, args.output, args.target)
        elif args.action == "publish":
            publish(args.directory)
        else:
            sys.stdout.write(release_notes(sys.stdin.read(), args.tag))
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Linux release assets: {error}\n")


if __name__ == "__main__":
    main()
