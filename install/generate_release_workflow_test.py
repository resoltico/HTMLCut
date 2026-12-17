# SPDX-License-Identifier: AGPL-3.0-only
"""Check the release workflow overlay and its installer verification jobs."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("workflow_generator", Path(__file__).with_name("generate-release-workflow.py"))
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

BASE = '''# Copyright 2022-2024, axodotdev
# SPDX-License-Identifier: MIT or Apache-2.0
jobs:
  plan:
      - name: Artifact transfer
        uses: actions/upload-artifact@v7
        with:
          name: cargo-dist-cache
      - name: Artifact transfer
        uses: actions/upload-artifact@v7
        with:
          name: artifacts-plan-dist-manifest
  build-local-artifacts:
      - name: Artifact transfer
        uses: actions/download-artifact@v8
        with:
          pattern: artifacts-*
      - name: "Upload artifacts"
        uses: actions/upload-artifact@v7
        with:
          path: target/distrib/
  build-global-artifacts:
      - name: Build global artifacts
        uses: actions/download-artifact@v8
        with:
          name: cargo-dist-cache
      - name: Fetch local artifacts
        uses: actions/download-artifact@v8
        with:
          pattern: artifacts-*
      - name: Build global artifacts
        run: dist build --artifacts=global
      - name: "Upload artifacts"
        uses: actions/upload-artifact@v7
        with:
          path: |
            target/distrib/
            ${{ env.BUILD_MANIFEST_NAME }}
  # Determines if we should publish/announce
  host:
      - name: Install cached dist
        uses: actions/download-artifact@v8
        with:
          name: cargo-dist-cache
      - name: Fetch artifacts
        uses: actions/download-artifact@v8
        with:
          pattern: artifacts-*
      - id: host
        run: dist host
      - name: "Upload dist-manifest.json"
        uses: actions/upload-artifact@v7
        with:
          name: artifacts-dist-manifest
      - name: Download GitHub Artifacts
        uses: actions/download-artifact@v8
        with:
          pattern: artifacts-*
      - name: Cleanup
        run: rm -f artifacts/*-dist-manifest.json
      - name: Attest
        run: attest
      - name: Write notes
        env:
          ANNOUNCEMENT_BODY: fixture
        run: echo "$ANNOUNCEMENT_BODY" > $RUNNER_TEMP/notes.txt
  announce:
'''


class WorkflowGenerationTests(unittest.TestCase):
    def test_qualification_precedes_only_the_global_upload(self):
        output = generator.overlay(BASE)
        global_job = output.split("  build-global-artifacts:\n", 1)[1]
        self.assertLess(global_job.index("dist build"), global_job.index("Qualify the exact"))
        self.assertLess(global_job.index("Qualify the exact"), global_job.index('name: "Upload artifacts"'))
        self.assertNotIn("Qualify the exact", output.split("  build-global-artifacts:\n", 1)[0])
        self.assertIn("# Copyright 2022-2024, axodotdev", output)
        self.assertIn("(MIT OR Apache-2.0) AND AGPL-3.0-only", output)
        self.assertIn("HTMLCut qualification overlay: Copyright", output)
        with self.assertRaisesRegex(ValueError, "unmodified"):
            generator.overlay(output)

    def test_public_smoke_requires_successful_publication_and_skips_prereleases(self):
        output = generator.overlay(BASE)
        job = output.split("  public-install:\n", 1)[1].split("  announce:\n", 1)[0]
        self.assertIn("needs: [plan, host]", job)
        self.assertIn("needs.host.result == 'success'", job)
        self.assertIn("!contains(needs.plan.outputs.tag, '-')", job)
        self.assertIn('sh install/smoke-public.sh "$GITHUB_REPOSITORY" "$TAG" htmlcut', job)
        for text in [BASE.replace("  announce:\n", ""), BASE + "  public-install:\n"]:
            with self.assertRaisesRegex(ValueError, "announcement job"):
                generator.overlay(text)

    def test_preserves_verified_artifacts_for_a_host_retry(self):
        output = generator.overlay(BASE)
        host = output.split("  host:\n", 1)[1].split("  public-install:\n", 1)[0]
        self.assertEqual(host.count("digest-mismatch: error"), 2)
        self.assertEqual(host.count("pattern: artifacts-*"), 1)
        self.assertNotIn("actions/upload-artifact", host)
        self.assertLess(host.index("cp -R target/distrib artifacts"), host.index("dist host"))
        self.assertEqual(output.count("retention-days: 30"), 4)
        self.assertIn("target/distrib/public-linux/", output)
        self.assertLess(host.index("linux_assets.py publish"), host.index("name: Attest"))
        self.assertIn("linux_assets.py notes", host)
        with self.assertRaisesRegex(ValueError, "Unexpected retained artifact steps"):
            generator.overlay(BASE.replace("actions/download-artifact@", "other/download@", 1))

    def test_missing_or_ambiguous_placement_is_refused(self):
        for text in [BASE.replace('      - name: "Upload artifacts"\n', ''), BASE.replace('      - name: "Upload artifacts"\n', '      - name: "Upload artifacts"\n' * 2), BASE.replace('  build-global-artifacts:\n', '')]:
            with self.assertRaises(ValueError):
                generator.overlay(text)

    def test_missing_or_changed_upstream_license_is_refused(self):
        for text in [BASE.replace("# SPDX-License-Identifier: MIT or Apache-2.0\n", ""), BASE.replace("MIT or Apache-2.0", "Unrecognized terms")]:
            with self.assertRaisesRegex(ValueError, "upstream cargo-dist workflow license"):
                generator.overlay(text)

    def test_only_the_owned_dirty_scope_is_overridden_in_the_copy(self):
        original = '[dist]\nallow-dirty = ["ci"]\n'
        self.assertEqual(generator.upstream_configuration(original), '[dist]\nallow-dirty = []\n')
        for text in ['[dist]\n', original + 'allow-dirty = ["ci"]\n', '[dist]\nallow-dirty = ["ci", "msi"]\n', original + 'allow-dirty = []\n']:
            with self.assertRaisesRegex(ValueError, "exactly the owned"):
                generator.upstream_configuration(text)


if __name__ == "__main__":
    unittest.main()
