# SPDX-License-Identifier: AGPL-3.0-only
"""The published archive, its root and both manifests use the same name."""
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import linux_assets


class LinuxAssetsTests(unittest.TestCase):
    def make_inputs(self, directory):
        mac_archive = directory / "htmlcut-aarch64-apple-darwin.tar.gz"
        mac_archive.write_bytes(b"fixture that is outside Linux packaging")
        original = {mac_archive.name: linux_assets.digest(mac_archive)}
        for target in linux_assets.TARGETS:
            raw, _ = linux_assets.archive_names(target)
            with tarfile.open(directory / raw, "w:gz") as archive:
                payload = target.encode()
                member = tarfile.TarInfo(f"{raw.removesuffix('.tar.gz')}/htmlcut")
                member.size = len(payload)
                member.mode = 0o755
                archive.addfile(member, io.BytesIO(payload))
            checksum = linux_assets.digest(directory / raw)
            original[raw] = checksum
            linux_assets.write_manifest(directory / (raw + ".sha256"), {raw: checksum})
        linux_assets.write_manifest(directory / "sha256.sum", original)

    @patch.object(linux_assets, "verify_elf")
    def test_prepare_and_publish_retains_checked_bytes(self, verify_elf):
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work)
            self.make_inputs(directory)
            prepared = directory / "public-linux"
            linux_assets.prepare(directory, prepared)
            self.assertEqual(verify_elf.call_count, 2)
            prepared_checksums = linux_assets.manifest(prepared / "sha256.sum")
            linux_assets.publish(directory)
            self.assertFalse(prepared.exists())
            self.assertEqual(linux_assets.manifest(directory / "sha256.sum"), prepared_checksums)
            for target in linux_assets.TARGETS:
                old, new = linux_assets.archive_names(target)
                self.assertFalse((directory / old).exists())
                digest = linux_assets.digest(directory / new)
                self.assertEqual(prepared_checksums[new], digest)
                self.assertEqual(linux_assets.manifest(directory / (new + ".sha256")), {new: digest})
                with tarfile.open(directory / new) as archive:
                    self.assertEqual(archive.getnames(), [f"{new.removesuffix('.tar.gz')}/htmlcut"])
                    binary = archive.getmembers()[0]
                    self.assertEqual(binary.mode, 0o755)
                    self.assertEqual(archive.extractfile(binary).read(), target.encode())

    @patch.object(linux_assets, "verify_elf")
    def test_refuses_unqualified_public_payload(self, _):
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work)
            self.make_inputs(directory)
            prepared = directory / "public-linux"
            linux_assets.prepare(directory, prepared)
            (prepared / "htmlcut-linux-musl-arm64.tar.gz").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Prepared sidecar"):
                linux_assets.publish(directory)
            for target in linux_assets.TARGETS:
                old, _ = linux_assets.archive_names(target)
                self.assertTrue((directory / old).is_file())

    @patch.object(linux_assets, "verify_elf")
    def test_publish_checks_unchanged_platforms_before_promotion(self, _):
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work)
            self.make_inputs(directory)
            prepared = directory / "public-linux"
            linux_assets.prepare(directory, prepared)
            (directory / "htmlcut-aarch64-apple-darwin.tar.gz").write_bytes(b"wrong Darwin payload")
            with self.assertRaisesRegex(ValueError, "Retained release file failed its original checksum"):
                linux_assets.publish(directory)
            self.assertTrue(prepared.is_dir())

    def test_rejects_missing_musl_or_extra_linux_archive(self):
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work)
            self.make_inputs(directory)
            (directory / "htmlcut-aarch64-unknown-linux-musl.tar.gz").unlink()
            (directory / "htmlcut-aarch64-unknown-linux-gnu.tar.gz").write_bytes(b"GNU")
            with self.assertRaisesRegex(ValueError, "Unexpected Linux archive set"):
                linux_assets.prepare(directory, directory / "public-linux")

    def test_rejects_elf_loader_and_wrong_architecture(self):
        header = "  Class: ELF64\n  Data: 2's complement, little endian\n  Type: EXEC\n  Machine: AArch64\n"
        for report, reason in [(header + "  INTERP offset\n", "dynamic loader"),
                               (header + " 0x0001 (NEEDED) libc.so\n", "shared libraries"),
                               (header.replace("AArch64", "Advanced Micro Devices X86-64"), "64-bit Linux executable")]:
            with self.subTest(reason=reason), patch.object(linux_assets.subprocess, "check_output", return_value=report):
                with self.assertRaisesRegex(ValueError, reason):
                    linux_assets.verify_elf(Path("fixture"), "AArch64")

    def test_only_current_release_download_links_are_rewritten(self):
        raw = "htmlcut-x86_64-unknown-linux-musl.tar.gz"
        short = "htmlcut-linux-musl-x64.tar.gz"
        base = "https://github.com/resoltico/HTMLCut/releases/download/"
        history = f"[old asset]({base}v25.0.0/{raw})"
        current = f"[{raw}]({base}v26.0.0/{raw})"
        checksum = f"[checksum]({base}v26.0.0/{raw}.sha256)"
        self.assertEqual(linux_assets.release_notes(f"{history}\n{current} {checksum}", "v26.0.0"),
                         f"{history}\n[{short}]({base}v26.0.0/{short}) "
                         f"[checksum]({base}v26.0.0/{short}.sha256)")
