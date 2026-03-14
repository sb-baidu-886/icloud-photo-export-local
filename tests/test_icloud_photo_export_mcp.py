import pathlib
import unittest
from unittest import mock

import sys


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import icloud_photo_export_mcp as mcp


class ICloudPhotoExportMCPTests(unittest.TestCase):
    def test_tool_definitions_include_public_tools(self) -> None:
        tool_names = [tool["name"] for tool in mcp.tool_definitions()]
        self.assertEqual(
            tool_names,
            [
                "doctor",
                "albums_list",
                "plan_album_export",
                "export_album",
                "plan_library_export",
                "export_library",
            ],
        )

    def test_call_tool_doctor_returns_structured_report(self) -> None:
        fake_report = [
            {"check": "platform", "status": "ok", "detail": "platform=Darwin"},
            {"check": "photos_app", "status": "ok", "detail": "/System/Applications/Photos.app"},
        ]
        with mock.patch.object(mcp.cli, "doctor_report", return_value=fake_report):
            result = mcp.call_tool("doctor", {})

        self.assertFalse(result["isError"])
        self.assertEqual(result["structuredContent"]["ok"], True)
        self.assertEqual(result["structuredContent"]["checks"], fake_report)
        self.assertIn("platform", result["content"][0]["text"])

    def test_call_tool_albums_list_filters_match_string(self) -> None:
        with mock.patch.object(mcp.cli, "list_album_names", return_value=["2025-01", "Travel", "2025-02"]):
            result = mcp.call_tool("albums_list", {"match": "2025", "open_photos": False})

        self.assertFalse(result["isError"])
        self.assertEqual(result["structuredContent"]["albums"], ["2025-01", "2025-02"])

    def test_call_tool_plan_album_export_uses_album_count_for_full_export(self) -> None:
        with mock.patch.object(mcp.cli, "get_album_count", return_value=42):
            result = mcp.call_tool(
                "plan_album_export",
                {
                    "album": "2025-01",
                    "out": "/tmp/export",
                    "open_photos": False,
                },
            )

        self.assertFalse(result["isError"])
        self.assertEqual(result["structuredContent"]["album"], "2025-01")
        self.assertEqual(result["structuredContent"]["media_items_total"], 42)
        self.assertEqual(result["structuredContent"]["mode"], "full_album_export")
        self.assertEqual(result["structuredContent"]["output"], "/tmp/export")

    def test_call_tool_export_album_captures_cli_output(self) -> None:
        def fake_handler(_args):
            print('Album: "2025-01"')
            print("Done.")
            return 0

        with mock.patch.object(mcp.cli, "handle_albums_export", side_effect=fake_handler) as mocked_handler:
            result = mcp.call_tool(
                "export_album",
                {
                    "album": "2025-01",
                    "out": "/tmp/export",
                    "open_photos": False,
                },
            )

        self.assertFalse(result["isError"])
        mocked_handler.assert_called_once()
        self.assertIn("Done.", result["content"][0]["text"])

    def test_call_tool_unknown_returns_error_result(self) -> None:
        result = mcp.call_tool("unknown_tool", {})
        self.assertTrue(result["isError"])
        self.assertIn("Unknown tool", result["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
