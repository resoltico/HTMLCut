#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate cargo-dist's workflow with installer qualification and public verification."""
import argparse
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile


QUALIFICATION = '''      - name: Qualify the exact installer release artifacts
        shell: bash
        run: python3 install/qualify-release.py target/distrib
'''


PUBLIC_SMOKE = '''  public-install:
    name: Smoke-test the public installer
    needs: [plan, host]
    if: ${{ needs.host.result == 'success' && !contains(needs.plan.outputs.tag, '-') }}
    permissions:
      contents: read
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - env:
          TAG: ${{ needs.plan.outputs.tag }}
        run: sh install/smoke-public.sh "$GITHUB_REPOSITORY" "$TAG" htmlcut installers.sha256

  public-install-windows:
    name: Smoke-test the public Windows installer
    needs: [plan, host]
    if: ${{ needs.host.result == 'success' && !contains(needs.plan.outputs.tag, '-') }}
    permissions:
      contents: read
    runs-on: windows-2022
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - env:
          TAG: ${{ needs.plan.outputs.tag }}
        shell: pwsh
        run: ./install/smoke-public.ps1 -Repository $env:GITHUB_REPOSITORY -Tag $env:TAG -Command htmlcut -Manifest installers.sha256 -Prefix HTMLCUT

'''


def retain_release_artifacts(text: str) -> str:
    """Keep immutable inputs in the originating run, and download the host set once."""
    host_start = text.index("  host:\n")
    host_end = text.index("  announce:\n", host_start)
    host = text[host_start:host_end]
    host_step = "      - id: host\n"
    manifest_upload = '      - name: "Upload dist-manifest.json"\n'
    cleanup = "      - name: Cleanup\n"
    if any(host.count(marker) != 1 for marker in (host_step, manifest_upload, cleanup)):
        raise ValueError("Expected the unmodified host download, manifest upload and cleanup")
    if 'actions/download-artifact@' not in host.split(manifest_upload, 1)[1].split(cleanup, 1)[0]:
        raise ValueError("Expected cargo-dist's second host download after its manifest upload")
    host = host[:host.index(manifest_upload)] + host[host.index(cleanup):]
    host = host.replace(
        host_step,
        "      - name: Preserve the downloaded release asset bytes for publication\n"
        "        run: cp -R target/distrib artifacts\n" + host_step,
        1,
    )
    notes_environment = '          ANNOUNCEMENT_BODY:'
    if host.count(notes_environment) != 1:
        raise ValueError("Expected the unmodified host release-note environment")
    host = host.replace(notes_environment, "          RELEASE_TAG: ${{ needs.plan.outputs.tag }}\n" + notes_environment, 1)
    if host.count("      - name: Attest\n") != 1 or host.count('echo "$ANNOUNCEMENT_BODY" > $RUNNER_TEMP/notes.txt') != 1:
        raise ValueError("Expected the unmodified host attestation and release notes")
    host = host.replace(
        "      - name: Attest\n",
        "      - name: Select the qualified public Linux archives\n"
        "        run: python3 install/linux_assets.py publish artifacts\n"
        "      - name: Attest\n",
        1,
    ).replace(
        'echo "$ANNOUNCEMENT_BODY" > $RUNNER_TEMP/notes.txt',
        "printf '%s\\n' \"$ANNOUNCEMENT_BODY\" | python3 install/linux_assets.py notes \"$RELEASE_TAG\" > \"$RUNNER_TEMP/notes.txt\"",
        1,
    )
    text = text[:host_start] + host + text[host_end:]
    for action, setting in (
        ("download-artifact", "digest-mismatch: error"),
        ("upload-artifact", "retention-days: 30"),
    ):
        pattern = rf"(        uses: actions/{action}@[^\n]+\n        with:\n)"
        text, changes = re.subn(pattern, rf"\g<1>          {setting}\n", text)
        if changes != {"download-artifact": 5, "upload-artifact": 4}[action]:
            raise ValueError(f"Unexpected retained artifact steps for {action}: {changes}")
    return text


def overlay(text: str) -> str:
    start = text.find("  build-global-artifacts:\n")
    if start < 0 or text.count("  build-global-artifacts:\n") != 1:
        raise ValueError("Expected one cargo-dist global artifact job")
    end = text.find("\n  # Determines if we should publish/announce", start)
    if end < 0:
        raise ValueError("Cannot locate the end of cargo-dist's global artifact job")
    job = text[start:end]
    marker = '      - name: "Upload artifacts"\n'
    if job.count(marker) != 1 or QUALIFICATION in text:
        raise ValueError("Expected one unmodified global artifact upload step")
    upstream_license = "# SPDX-License-Identifier: MIT or Apache-2.0\n"
    if text.count(upstream_license) != 1:
        raise ValueError("Expected one upstream cargo-dist workflow license notice")
    global_manifest = "            ${{ env.BUILD_MANIFEST_NAME }}"
    if job.count(global_manifest) != 1:
        raise ValueError("Expected the global artifact manifest in its upload")
    job = job.replace(global_manifest, global_manifest + "\n            target/distrib/public-linux/", 1)
    job = job.replace(marker, QUALIFICATION + marker, 1)
    generated = text[:start] + job + text[end:]
    announce = "  announce:\n"
    if generated.count(announce) != 1 or "  public-install:\n" in generated:
        raise ValueError("Expected one unmodified cargo-dist announcement job")
    generated = retain_release_artifacts(generated)
    generated = generated.replace(announce, PUBLIC_SMOKE + announce, 1)
    notice = (
        "# SPDX-License-Identifier: (MIT OR Apache-2.0) AND AGPL-3.0-only\n"
        "# HTMLCut qualification overlay: Copyright (c) 2026 Ervins Strauhmanis.\n"
        "# Upstream template terms and source: legal/cargo-dist/NOTICE.\n"
    )
    return generated.replace(upstream_license, notice, 1)


def upstream_configuration(text: str) -> str:
    entries = re.findall(r"^[ \t]*allow-dirty[ \t]*=.*$", text, re.MULTILINE)
    if entries != ['allow-dirty = ["ci"]']:
        raise ValueError("Expected exactly the owned allow-dirty = [\"ci\"] scope")
    # cargo-dist also skips generation for dirty targets. Enable raw generation
    # only in the disposable copy; the actual source retains its narrow scope.
    return re.sub(r'^allow-dirty = \["ci"\]$', "allow-dirty = []", text, count=1, flags=re.MULTILINE)


def generated_workflow(root: Path) -> bytes:
    listing = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root
    )
    with tempfile.TemporaryDirectory(prefix="htmlcut-workflow-source-") as tmp:
        isolated = Path(tmp)
        for raw in sorted(set(listing.split(b"\0")) - {b""}):
            name = os.fsdecode(raw)
            if name.split("/", 1)[0] in {".git", "target"}:
                continue
            source = root / name
            if not source.is_file():
                continue
            destination = isolated / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        configuration = isolated / "dist-workspace.toml"
        configuration.write_bytes(upstream_configuration(configuration.read_text()).encode("utf-8"))
        environment = dict(os.environ, CARGO_TARGET_DIR=str(isolated / "target"))
        subprocess.run(["dist", "generate"], cwd=isolated, env=environment, check=True)
        return overlay((isolated / ".github/workflows/release.yml").read_text()).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    versions = re.findall(r'^cargo-dist-version = "([^"\n]+)"$', (root / "dist-workspace.toml").read_text(), re.MULTILINE)
    if len(versions) != 1:
        parser.exit(1, "Expected one configured cargo-dist-version in dist-workspace.toml\n")
    configured = versions[0]
    actual = subprocess.check_output(["dist", "--version"], cwd=root, text=True).strip()
    if actual != "cargo-dist " + configured:
        parser.exit(1, f"Use configured cargo-dist {configured}; found {actual}\n")
    workflow = root / ".github/workflows/release.yml"
    expected = generated_workflow(root)
    if args.check:
        if workflow.read_bytes() != expected:
            parser.exit(1, "Release workflow is stale; run python3 install/generate-release-workflow.py\n")
    else:
        workflow.write_bytes(expected)


if __name__ == "__main__":
    main()
