from __future__ import annotations

import pathlib


def default_install_prefix(home: pathlib.Path | None = None) -> pathlib.Path:
    base = pathlib.Path(home if home is not None else pathlib.Path.home()).expanduser()
    return base / ".local"


def cli_executable_path(prefix: pathlib.Path) -> pathlib.Path:
    return pathlib.Path(prefix).expanduser() / "bin" / "icloud-photo-export-local"


def mcp_executable_path(prefix: pathlib.Path) -> pathlib.Path:
    return pathlib.Path(prefix).expanduser() / "bin" / "icloud-photo-export-local-mcp"


def codex_skill_install_dir(
    skill_name: str,
    codex_home: pathlib.Path | None = None,
    home: pathlib.Path | None = None,
) -> pathlib.Path:
    base = pathlib.Path(codex_home).expanduser() if codex_home is not None else (
        pathlib.Path(home if home is not None else pathlib.Path.home()).expanduser() / ".codex"
    )
    return base / "skills" / skill_name


def claude_commands_install_dir(
    command_pack_name: str,
    home: pathlib.Path | None = None,
) -> pathlib.Path:
    base = pathlib.Path(home if home is not None else pathlib.Path.home()).expanduser()
    return base / ".claude" / "commands" / command_pack_name


def claude_agents_install_dir(home: pathlib.Path | None = None) -> pathlib.Path:
    base = pathlib.Path(home if home is not None else pathlib.Path.home()).expanduser()
    return base / ".claude" / "agents"


def build_codex_mcp_add_command(server_name: str, executable: pathlib.Path) -> list[str]:
    return ["codex", "mcp", "add", server_name, "--", str(executable)]


def build_claude_mcp_add_command(
    server_name: str,
    executable: pathlib.Path,
    scope: str = "user",
) -> list[str]:
    return [
        "claude",
        "mcp",
        "add",
        "--scope",
        scope,
        server_name,
        "--",
        str(executable),
    ]
