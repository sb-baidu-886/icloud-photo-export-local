import pathlib
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

import sys


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import icloud_photo_export as mod


class ICloudPhotoExportTests(unittest.TestCase):
    def test_parse_args_defaults_to_wizard_when_no_args(self) -> None:
        args = mod.parse_args([])
        self.assertEqual(args.command, "wizard")

    def test_default_album_output_dir_uses_downloads_and_album_name(self) -> None:
        home = pathlib.Path("/Users/example")
        self.assertEqual(
            mod.default_album_output_dir("2025-01", home),
            home / "Downloads" / "2025-01",
        )

    def test_default_library_output_dir_uses_generic_snapshot_name(self) -> None:
        home = pathlib.Path("/Users/example")
        self.assertEqual(
            mod.default_library_output_dir(home),
            home / "Downloads" / "iCloud Photos Snapshot",
        )

    def test_parse_args_supports_doctor_command(self) -> None:
        args = mod.parse_args(["doctor"])
        self.assertEqual(args.command, "doctor")

    def test_parse_args_supports_album_listing(self) -> None:
        args = mod.parse_args(["albums", "list"])
        self.assertEqual(args.command, "albums_list")

    def test_parse_args_supports_library_export(self) -> None:
        args = mod.parse_args(["library", "export", "--dry-run"])
        self.assertEqual(args.command, "library_export")
        self.assertTrue(args.dry_run)

    def test_parse_args_supports_explicit_wizard(self) -> None:
        args = mod.parse_args(["wizard", "--dry-run"])
        self.assertEqual(args.command, "wizard")
        self.assertTrue(args.dry_run)

    def test_parse_args_keeps_legacy_album_export_shape(self) -> None:
        args = mod.parse_args(["2025-01", "--dry-run"])
        self.assertEqual(args.command, "albums_export")
        self.assertEqual(args.album, "2025-01")
        self.assertTrue(args.dry_run)

    def test_build_count_jxa_mentions_album_and_media_items(self) -> None:
        script = mod.build_count_jxa("2025-01")
        self.assertIn("2025-01", script)
        self.assertIn("mediaItems().length", script)
        self.assertIn('"found"', script)

    def test_build_media_export_applescript_uses_item_id_and_originals(self) -> None:
        script_lines = mod.build_media_export_applescript(
            media_id="ABC/123",
            output_dir=pathlib.Path("/tmp/out"),
            timeout_seconds=3600,
        )
        joined = "\n".join(script_lines)
        self.assertIn("with timeout of 3600 seconds", joined)
        self.assertIn('whose id is "ABC/123"', joined)
        self.assertIn('POSIX file "/tmp/out"', joined)
        self.assertIn("with using originals", joined)

    def test_manifest_round_trip_preserves_completed_media_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            manifest = mod.default_manifest(mode="library_export")
            mod.record_exported_media_item(
                manifest,
                {"id": "item-1", "date": "2025-01-15T08:30:00"},
            )
            mod.save_manifest(output_dir, manifest)
            loaded = mod.load_manifest(output_dir, mode="library_export")
            self.assertEqual(loaded["completed_media_ids"], ["item-1"])
            self.assertEqual(loaded["completed_buckets"], ["2025/01"])

    def test_load_manifest_returns_default_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            loaded = mod.load_manifest(output_dir, mode="library_export")
            self.assertEqual(loaded["version"], 2)
            self.assertEqual(loaded["mode"], "library_export")
            self.assertEqual(loaded["completed_media_ids"], [])

    def test_bucket_relative_dir_uses_year_and_month(self) -> None:
        bucket = mod.bucket_relative_dir({"date": "2025-01-15T08:30:00"})
        self.assertEqual(bucket, pathlib.Path("2025") / "01")

    def test_bucket_relative_dir_falls_back_for_missing_dates(self) -> None:
        bucket = mod.bucket_relative_dir({"date": None})
        self.assertEqual(bucket, pathlib.Path("unknown-date"))

    def test_should_export_media_item_skips_completed_ids(self) -> None:
        manifest = mod.default_manifest(mode="library_export")
        mod.record_exported_media_item(
            manifest,
            {"id": "item-1", "date": "2025-01-15T08:30:00"},
        )
        self.assertFalse(mod.should_export_media_item({"id": "item-1"}, manifest))
        self.assertTrue(mod.should_export_media_item({"id": "item-2"}, manifest))

    def test_select_pending_media_items_applies_batch_size_after_resume_filter(self) -> None:
        manifest = mod.default_manifest(mode="library_export")
        mod.record_exported_media_item(
            manifest,
            {"id": "item-1", "date": "2025-01-15T08:30:00"},
        )
        media_items = [
            {"id": "item-1", "date": "2025-01-15T08:30:00"},
            {"id": "item-2", "date": "2025-01-15T08:31:00"},
            {"id": "item-3", "date": "2025-01-15T08:32:00"},
            {"id": "item-4", "date": "2025-01-15T08:33:00"},
        ]
        pending = mod.select_pending_media_items(media_items, manifest, max_new_exports=2)
        self.assertEqual([item["id"] for item in pending], ["item-2", "item-3"])

    def test_parse_selection_list_supports_ranges_and_deduplicates(self) -> None:
        self.assertEqual(mod.parse_selection_list("2,4-5,2", max_index=5), [2, 4, 5])

    def test_recommend_output_paths_prefers_external_volume_then_pictures(self) -> None:
        home = pathlib.Path("/Users/example")
        volume = pathlib.Path("/Volumes/Archive")
        paths = mod.recommend_output_paths(
            mode="albums_export",
            home=home,
            selected_albums=["2025-01"],
            available_volumes=[volume],
        )
        self.assertEqual(paths[0], volume / "iCloud Exports" / "Albums" / "2025-01")
        self.assertEqual(paths[1], home / "Pictures" / "iCloud Exports" / "Albums" / "2025-01")

    def test_recommend_output_paths_for_library_uses_snapshot_directory(self) -> None:
        home = pathlib.Path("/Users/example")
        paths = mod.recommend_output_paths(
            mode="library_export",
            home=home,
            selected_albums=[],
            available_volumes=[],
            snapshot_label="2026-03-14",
        )
        self.assertEqual(
            paths[0],
            home / "Pictures" / "iCloud Exports" / "Library Snapshot 2026-03-14",
        )

    def test_ensure_output_dir_rejects_non_empty_target_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            (out / "existing.txt").write_text("data", encoding="utf-8")
            with self.assertRaisesRegex(mod.CLIError, "already contains files"):
                mod.ensure_output_dir(out, force=False)

    def test_run_media_export_dry_run_does_not_create_output_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "planned-export"
            media_items = [{"id": "item-1", "date": "2025-01-15T08:30:00", "filename": "a.jpg"}]
            with redirect_stdout(StringIO()):
                exit_code = mod.run_media_export(
                    media_items=media_items,
                    output_dir=output_dir,
                    timeout_seconds=3600,
                    mode="library_export",
                    max_new_exports=1,
                    dry_run=True,
                    force=False,
                )
            self.assertEqual(exit_code, 0)
            self.assertFalse(output_dir.exists())


if __name__ == "__main__":
    unittest.main()
