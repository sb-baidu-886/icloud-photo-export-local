import pathlib
import unittest

import sys


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import integration_helpers as ih


class IntegrationHelperTests(unittest.TestCase):
    def test_default_install_prefix_uses_local_under_home(self) -> None:
        home = pathlib.Path("/Users/example")
        self.assertEqual(ih.default_install_prefix(home), home / ".local")

    def test_wrapper_paths_match_public_command_names(self) -> None:
        prefix = pathlib.Path("/tmp/demo")
        self.assertEqual(
            ih.cli_executable_path(prefix),
            prefix / "bin" / "icloud-photo-export-local",
        )
        self.assertEqual(
            ih.mcp_executable_path(prefix),
            prefix / "bin" / "icloud-photo-export-local-mcp",
        )

    def test_codex_skill_install_dir_prefers_codex_home(self) -> None:
        codex_home = pathlib.Path("/tmp/codex-home")
        self.assertEqual(
            ih.codex_skill_install_dir("icloud-photo-export-local", codex_home=codex_home),
            codex_home / "skills" / "icloud-photo-export-local",
        )

    def test_codex_skill_install_dir_falls_back_to_home_dot_codex(self) -> None:
        home = pathlib.Path("/Users/example")
        self.assertEqual(
            ih.codex_skill_install_dir("icloud-photo-export-local", home=home),
            home / ".codex" / "skills" / "icloud-photo-export-local",
        )

    def test_claude_commands_install_dir_uses_home_dot_claude(self) -> None:
        home = pathlib.Path("/Users/example")
        self.assertEqual(
            ih.claude_commands_install_dir("icloud-photo-export-local", home=home),
            home / ".claude" / "commands" / "icloud-photo-export-local",
        )

    def test_claude_agents_install_dir_uses_home_dot_claude(self) -> None:
        home = pathlib.Path("/Users/example")
        self.assertEqual(
            ih.claude_agents_install_dir(home=home),
            home / ".claude" / "agents",
        )

    def test_build_codex_mcp_add_command_uses_stdio_form(self) -> None:
        command = ih.build_codex_mcp_add_command(
            server_name="icloud-photo-export-local",
            executable=pathlib.Path("/tmp/bin/icloud-photo-export-local-mcp"),
        )
        self.assertEqual(
            command,
            [
                "codex",
                "mcp",
                "add",
                "icloud-photo-export-local",
                "--",
                "/tmp/bin/icloud-photo-export-local-mcp",
            ],
        )

    def test_build_claude_mcp_add_command_uses_user_scope(self) -> None:
        command = ih.build_claude_mcp_add_command(
            server_name="icloud-photo-export-local",
            executable=pathlib.Path("/tmp/bin/icloud-photo-export-local-mcp"),
            scope="user",
        )
        self.assertEqual(
            command,
            [
                "claude",
                "mcp",
                "add",
                "--scope",
                "user",
                "icloud-photo-export-local",
                "--",
                "/tmp/bin/icloud-photo-export-local-mcp",
            ],
        )


if __name__ == "__main__":
    unittest.main()
