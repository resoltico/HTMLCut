#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Verify installers and Corresponding Source before release upload."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def qualify(root: Path, directory: Path, revision: str) -> None:
    import linux_assets

    source = root / "install"
    original_name, public_name = linux_assets.archive_names("x86_64-unknown-linux-musl")
    native = directory / original_name
    spec = importlib.util.spec_from_file_location("release_staging", source / "prepare-test-release.py")
    staging = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(staging)
    with tempfile.TemporaryDirectory(prefix="installer-release-check-") as tmp:
        qualified = Path(tmp)
        for path in (native, directory / "sha256.sum"):
            shutil.copyfile(path, qualified / path.name)
        # Preserve the final manifest that end-user installers consume, verify
        # its archive hash, and derive expected scripts from this source revision
        # independently of the extra-artifact build's outputs.
        staging.prepare(qualified, revision)
        lines = []
        for name in ("install.sh", "install.ps1"):
            expected = (qualified / name).read_bytes()
            if (directory / name).read_bytes() != expected:
                raise ValueError(f"Published installer differs from source revision: {name}")
            lines.append(f"{hashlib.sha256(expected).hexdigest()}  {name}\n")
        if (directory / "installers.sha256").read_bytes() != "".join(lines).encode("ascii"):
            raise ValueError("Installer checksum manifest does not match the exact published scripts")
        spec = importlib.util.spec_from_file_location("source_archive", source / "source-archive.py")
        source_archive = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(source_archive)
        source_archive.verify_archive(root, directory / "SOURCE.tar.gz", revision)
        # Retain exactly the short-named files that passed installer qualification.
        public_linux = directory / "public-linux"
        linux_assets.prepare(directory, public_linux)
        tested = Path(tmp) / "published"
        tested.mkdir()
        for path in (public_linux / public_name, public_linux / "sha256.sum"):
            shutil.copyfile(path, tested / path.name)
        staging.prepare(tested, revision)
        subprocess.run(["bash", str(source / "install_test.sh"), str(tested)], cwd=root, check=True)
        subprocess.run(["pwsh", "-NoProfile", "-File", str(source / "install_test.ps1"), "-Dist", str(tested)], cwd=root, check=True)


def main():
    # Local imports must not add bytecode files to the captured checkout.
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD"], cwd=root, text=True
    ).strip()
    try:
        qualify(root, args.directory.resolve(strict=True), revision)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Release qualification failed: {error}\n")


if __name__ == "__main__":
    main()
