#!/usr/bin/env python3
from __future__ import annotations

import argparse
import contextlib
import io
import json
import pathlib
import sys
from typing import Any

import icloud_photo_export as cli


SERVER_NAME = "icloud-photo-export-local"
SERVER_VERSION = cli.APP_VERSION
PROTOCOL_VERSION = "2024-11-05"


def tool_definitions() -> list[dict[str, Any]]:
    return [
        {
            "name": "doctor",
            "description": "Check whether the current macOS machine is ready for local Photos automation.",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
        {
            "name": "albums_list",
            "description": "List album names from the current Apple Photos library, optionally filtered by a substring.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "match": {"type": "string"},
                    "open_photos": {"type": "boolean", "default": True},
                },
                "additionalProperties": False,
            },
        },
        {
            "name": "plan_album_export",
            "description": "Plan an album export without writing files.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "album": {"type": "string"},
                    "out": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1},
                    "batch_size": {"type": "integer", "minimum": 1},
                    "open_photos": {"type": "boolean", "default": True},
                },
                "required": ["album"],
                "additionalProperties": False,
            },
        },
        {
            "name": "export_album",
            "description": "Export originals from a named Apple Photos album.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "album": {"type": "string"},
                    "out": {"type": "string"},
                    "timeout": {"type": "integer", "minimum": 1, "default": 3600},
                    "batch_size": {"type": "integer", "minimum": 1},
                    "limit": {"type": "integer", "minimum": 1},
                    "force": {"type": "boolean", "default": False},
                    "open_photos": {"type": "boolean", "default": True},
                },
                "required": ["album"],
                "additionalProperties": False,
            },
        },
        {
            "name": "plan_library_export",
            "description": "Plan a resumable full-library snapshot export without writing files.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "out": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1},
                    "batch_size": {"type": "integer", "minimum": 1},
                    "open_photos": {"type": "boolean", "default": True},
                },
                "additionalProperties": False,
            },
        },
        {
            "name": "export_library",
            "description": "Export a resumable snapshot of the full Apple Photos library.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "out": {"type": "string"},
                    "timeout": {"type": "integer", "minimum": 1, "default": 3600},
                    "limit": {"type": "integer", "minimum": 1},
                    "batch_size": {"type": "integer", "minimum": 1},
                    "force": {"type": "boolean", "default": False},
                    "open_photos": {"type": "boolean", "default": True},
                },
                "additionalProperties": False,
            },
        },
    ]


def make_text_result(
    text: str,
    structured: dict[str, Any] | None = None,
    is_error: bool = False,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "content": [{"type": "text", "text": text.strip() or "(no output)"}],
        "isError": is_error,
    }
    if structured is not None:
        result["structuredContent"] = structured
    return result


def _coerce_string(arguments: dict[str, Any], key: str, required: bool = False) -> str | None:
    value = arguments.get(key)
    if value is None:
        if required:
            raise cli.CLIError(f'Missing required argument: "{key}"')
        return None
    if not isinstance(value, str) or not value.strip():
        raise cli.CLIError(f'Argument "{key}" must be a non-empty string')
    return value


def _coerce_bool(arguments: dict[str, Any], key: str, default: bool) -> bool:
    value = arguments.get(key, default)
    if isinstance(value, bool):
        return value
    raise cli.CLIError(f'Argument "{key}" must be a boolean')


def _coerce_positive_int(arguments: dict[str, Any], key: str) -> int | None:
    value = arguments.get(key)
    if value is None:
        return None
    if not isinstance(value, int) or value <= 0:
        raise cli.CLIError(f'Argument "{key}" must be a positive integer')
    return value


def _coerce_path(arguments: dict[str, Any], key: str, default: pathlib.Path) -> pathlib.Path:
    value = arguments.get(key)
    if value is None:
        return pathlib.Path(default).expanduser()
    if not isinstance(value, str) or not value.strip():
        raise cli.CLIError(f'Argument "{key}" must be a non-empty path string')
    return pathlib.Path(value).expanduser()


def _maybe_open_photos(open_photos: bool) -> None:
    if open_photos:
        cli.open_photos_app()


def _media_export_summary(
    media_items: list[dict[str, Any]],
    output_dir: pathlib.Path,
    mode: str,
    batch_size: int | None,
) -> dict[str, Any]:
    output_dir = output_dir.expanduser()
    manifest = cli.load_manifest(output_dir, mode=mode) if output_dir.exists() else cli.default_manifest(mode)
    pending_total = cli.select_pending_media_items(media_items, manifest, max_new_exports=None)
    planned_items = cli.select_pending_media_items(media_items, manifest, max_new_exports=batch_size)
    preview = [str(item.get("filename") or item["id"]) for item in planned_items[:10]]
    return {
        "output": str(output_dir),
        "mode": mode,
        "media_items_total": len(media_items),
        "media_items_pending_total": len(pending_total),
        "media_items_planned_this_run": len(planned_items),
        "batch_size": batch_size,
        "manifest": str(cli.manifest_path(output_dir)),
        "planned_preview": preview,
    }


def _doctor_payload() -> dict[str, Any]:
    checks = cli.doctor_report()
    return {
        "ok": all(item["status"] != "error" for item in checks),
        "checks": checks,
    }


def _albums_list_payload(arguments: dict[str, Any]) -> dict[str, Any]:
    _maybe_open_photos(_coerce_bool(arguments, "open_photos", default=True))
    names = cli.list_album_names()
    match = _coerce_string(arguments, "match")
    if match:
        lowered = match.lower()
        names = [name for name in names if lowered in name.lower()]
    return {
        "albums": names,
        "count": len(names),
        "match": match,
    }


def _plan_album_export_payload(arguments: dict[str, Any]) -> dict[str, Any]:
    album = _coerce_string(arguments, "album", required=True)
    assert album is not None
    output_dir = _coerce_path(arguments, "out", cli.default_album_output_dir(album))
    limit = _coerce_positive_int(arguments, "limit")
    batch_size = _coerce_positive_int(arguments, "batch_size")
    _maybe_open_photos(_coerce_bool(arguments, "open_photos", default=True))

    if batch_size is None:
        count = cli.get_album_count(album)
        return {
            "album": album,
            "output": str(output_dir),
            "mode": "full_album_export",
            "media_items_total": count,
            "limit": limit,
        }

    media_items = cli.list_album_media_items(album, limit=limit)
    summary = _media_export_summary(media_items, output_dir, mode="albums_export", batch_size=batch_size)
    summary["album"] = album
    summary["limit"] = limit
    return summary


def _plan_library_export_payload(arguments: dict[str, Any]) -> dict[str, Any]:
    output_dir = _coerce_path(arguments, "out", cli.default_library_output_dir())
    limit = _coerce_positive_int(arguments, "limit")
    batch_size = _coerce_positive_int(arguments, "batch_size")
    _maybe_open_photos(_coerce_bool(arguments, "open_photos", default=True))
    media_items = cli.list_library_media_items(limit=limit)
    summary = _media_export_summary(
        media_items,
        output_dir,
        mode="library_export",
        batch_size=batch_size,
    )
    summary["limit"] = limit
    return summary


def _run_handler(handler: Any, args: argparse.Namespace) -> tuple[int, str]:
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = int(handler(args))
    return exit_code, stdout.getvalue().strip()


def _export_album_payload(arguments: dict[str, Any]) -> dict[str, Any]:
    album = _coerce_string(arguments, "album", required=True)
    assert album is not None
    args = argparse.Namespace(
        album=album,
        out=_coerce_path(arguments, "out", cli.default_album_output_dir(album)),
        timeout=_coerce_positive_int(arguments, "timeout") or 3600,
        dry_run=False,
        no_open=not _coerce_bool(arguments, "open_photos", default=True),
        force=_coerce_bool(arguments, "force", default=False),
        batch_size=_coerce_positive_int(arguments, "batch_size"),
        limit=_coerce_positive_int(arguments, "limit"),
        command="albums_export",
    )
    exit_code, output = _run_handler(cli.handle_albums_export, args)
    return {
        "exit_code": exit_code,
        "album": album,
        "output": str(args.out),
        "stdout": output,
    }


def _export_library_payload(arguments: dict[str, Any]) -> dict[str, Any]:
    args = argparse.Namespace(
        out=_coerce_path(arguments, "out", cli.default_library_output_dir()),
        timeout=_coerce_positive_int(arguments, "timeout") or 3600,
        dry_run=False,
        no_open=not _coerce_bool(arguments, "open_photos", default=True),
        force=_coerce_bool(arguments, "force", default=False),
        batch_size=_coerce_positive_int(arguments, "batch_size"),
        limit=_coerce_positive_int(arguments, "limit"),
        json=False,
        command="library_export",
    )
    exit_code, output = _run_handler(cli.handle_library_export, args)
    return {
        "exit_code": exit_code,
        "output": str(args.out),
        "stdout": output,
    }


def _payload_to_text(name: str, payload: dict[str, Any]) -> str:
    if name == "doctor":
        lines = [f"Ready: {'yes' if payload['ok'] else 'no'}"]
        lines.extend(f"[{item['status']}] {item['check']}: {item['detail']}" for item in payload["checks"])
        return "\n".join(lines)
    if name == "albums_list":
        header = f"Albums: {payload['count']}"
        albums = payload["albums"][:50]
        return "\n".join([header, *albums]) if albums else f"{header}\n(no albums matched)"
    if name in {"plan_album_export", "plan_library_export"}:
        lines = [
            f"Output: {payload['output']}",
            f"Mode: {payload['mode']}",
            f"Media items total: {payload['media_items_total']}",
        ]
        if "media_items_pending_total" in payload:
            lines.append(f"Media items pending: {payload['media_items_pending_total']}")
            lines.append(f"Media items planned this run: {payload['media_items_planned_this_run']}")
            lines.append(f"Manifest: {payload['manifest']}")
        if payload.get("album"):
            lines.insert(0, f"Album: {payload['album']}")
        return "\n".join(lines)
    if name in {"export_album", "export_library"}:
        return payload.get("stdout", "").strip() or f"{name} finished with exit code {payload['exit_code']}"
    return json.dumps(payload, indent=2, ensure_ascii=False)


def call_tool(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    try:
        payload: dict[str, Any]
        safe_arguments = arguments or {}
        if name == "doctor":
            payload = _doctor_payload()
        elif name == "albums_list":
            payload = _albums_list_payload(safe_arguments)
        elif name == "plan_album_export":
            payload = _plan_album_export_payload(safe_arguments)
        elif name == "export_album":
            payload = _export_album_payload(safe_arguments)
        elif name == "plan_library_export":
            payload = _plan_library_export_payload(safe_arguments)
        elif name == "export_library":
            payload = _export_library_payload(safe_arguments)
        else:
            return make_text_result(f"Unknown tool: {name}", {"tool": name}, is_error=True)
        return make_text_result(_payload_to_text(name, payload), payload, is_error=False)
    except Exception as exc:
        return make_text_result(
            f"{type(exc).__name__}: {exc}",
            {"tool": name, "error": str(exc)},
            is_error=True,
        )


def _read_message() -> dict[str, Any] | None:
    headers: dict[str, str] = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        if line in (b"\r\n", b"\n"):
            break
        decoded = line.decode("utf-8").strip()
        if not decoded:
            break
        key, sep, value = decoded.partition(":")
        if sep != ":":
            raise RuntimeError(f"Invalid MCP header line: {decoded}")
        headers[key.strip().lower()] = value.strip()
    if "content-length" not in headers:
        raise RuntimeError("Missing Content-Length header")
    body_length = int(headers["content-length"])
    raw_body = sys.stdin.buffer.read(body_length)
    if len(raw_body) != body_length:
        raise RuntimeError("Unexpected end of stream while reading MCP body")
    return json.loads(raw_body.decode("utf-8"))


def _write_message(payload: dict[str, Any]) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii"))
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()


def _make_error(message_id: Any, code: int, message: str) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": message_id,
        "error": {
            "code": code,
            "message": message,
        },
    }


def _dispatch_request(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    message_id = message.get("id")
    params = message.get("params", {})
    if not isinstance(method, str):
        return _make_error(message_id, -32600, "Invalid request")

    if method.startswith("notifications/"):
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": SERVER_NAME,
                    "version": SERVER_VERSION,
                },
                "instructions": (
                    "Use this local macOS server to inspect Apple Photos albums, "
                    "plan exports, and run album or full-library exports."
                ),
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": message_id, "result": {}}
    if method == "shutdown":
        return {"jsonrpc": "2.0", "id": message_id, "result": None}
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {"tools": tool_definitions()},
        }
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})
        if not isinstance(name, str):
            return _make_error(message_id, -32602, "Tool call is missing a valid name")
        if not isinstance(arguments, dict):
            return _make_error(message_id, -32602, "Tool call arguments must be an object")
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": call_tool(name, arguments),
        }
    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {"resources": []},
        }
    if method == "prompts/list":
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {"prompts": []},
        }
    return _make_error(message_id, -32601, f"Method not found: {method}")


def serve_stdio() -> int:
    while True:
        try:
            message = _read_message()
        except Exception as exc:
            _write_message(_make_error(None, -32700, f"Parse error: {exc}"))
            return 1
        if message is None:
            return 0
        response = _dispatch_request(message)
        if response is not None:
            _write_message(response)


def main() -> int:
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
