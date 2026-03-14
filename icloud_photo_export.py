#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import time


PHOTOS_APP_NAME = "Photos"
PHOTOS_BUNDLE_ID = "com.apple.Photos"
PHOTOS_APP_PATH = pathlib.Path("/System/Applications/Photos.app")
PHOTOS_SDEF_PATH = PHOTOS_APP_PATH / "Contents" / "Resources" / "Photos.sdef"
APP_VERSION = "1.0.0"
MANIFEST_FILENAME = ".icloud-photo-export-local-manifest.json"
KNOWN_TOP_LEVEL_COMMANDS = {"doctor", "albums", "library", "wizard"}


class CLIError(RuntimeError):
    pass


def default_album_output_dir(
    album_name: str,
    home: pathlib.Path | None = None,
) -> pathlib.Path:
    base = home if home is not None else pathlib.Path.home()
    return pathlib.Path(base).expanduser() / "Downloads" / album_name


def default_library_output_dir(home: pathlib.Path | None = None) -> pathlib.Path:
    base = home if home is not None else pathlib.Path.home()
    return pathlib.Path(base).expanduser() / "Downloads" / "iCloud Photos Snapshot"


def default_output_dir(album_name: str, home: pathlib.Path | None = None) -> pathlib.Path:
    return default_album_output_dir(album_name, home)


def applescript_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_count_jxa(album_name: str) -> str:
    album_json = json.dumps(album_name, ensure_ascii=False)
    return "\n".join(
        [
            f"var Photos = Application({json.dumps(PHOTOS_APP_NAME)});",
            "Photos.includeStandardAdditions = true;",
            f"var albums = Photos.albums.whose({{name: {album_json}}})();",
            "if (!albums.length) {",
            '  JSON.stringify({"found": false, "count": 0})',
            "} else {",
            '  JSON.stringify({"found": true, "count": albums[0].mediaItems().length})',
            "}",
        ]
    )


def build_album_list_jxa() -> str:
    return "\n".join(
        [
            f"var Photos = Application({json.dumps(PHOTOS_APP_NAME)});",
            "Photos.includeStandardAdditions = true;",
            "var names = Photos.albums.name();",
            "JSON.stringify(names);",
        ]
    )


def build_library_list_jxa(limit: int | None = None) -> str:
    lines = [
        f"var Photos = Application({json.dumps(PHOTOS_APP_NAME)});",
        "Photos.includeStandardAdditions = true;",
        "var items = Photos.mediaItems();",
        "var output = [];",
        f"var limit = {json.dumps(limit)};",
        "var count = items.length;",
        "for (var i = 0; i < count; i++) {",
        "  if (limit !== null && output.length >= limit) break;",
        "  var item = items[i];",
        "  var when = item.date();",
        "  output.push({",
        "    id: item.id(),",
        "    filename: item.filename(),",
        "    date: when ? new Date(when).toISOString() : null",
        "  });",
        "}",
        "JSON.stringify(output);",
    ]
    return "\n".join(lines)


def build_album_media_list_jxa(album_name: str, limit: int | None = None) -> str:
    album_json = json.dumps(album_name, ensure_ascii=False)
    lines = [
        f"var Photos = Application({json.dumps(PHOTOS_APP_NAME)});",
        "Photos.includeStandardAdditions = true;",
        f"var albums = Photos.albums.whose({{name: {album_json}}})();",
        "if (!albums.length) {",
        '  throw new Error("Album not found");',
        "}",
        "var items = albums[0].mediaItems();",
        "var output = [];",
        f"var limit = {json.dumps(limit)};",
        "var count = items.length;",
        "for (var i = 0; i < count; i++) {",
        "  if (limit !== null && output.length >= limit) break;",
        "  var item = items[i];",
        "  var when = item.date();",
        "  output.push({",
        "    id: item.id(),",
        "    filename: item.filename(),",
        "    date: when ? new Date(when).toISOString() : null",
        "  });",
        "}",
        "JSON.stringify(output);",
    ]
    return "\n".join(lines)


def build_album_export_applescript(
    album_name: str,
    output_dir: pathlib.Path,
    timeout_seconds: int,
) -> list[str]:
    return [
        f"with timeout of {timeout_seconds} seconds",
        f'tell application id "{PHOTOS_BUNDLE_ID}"',
        f"set theAlbum to first album whose name is {applescript_quote(album_name)}",
        "set theItems to media items of theAlbum",
        f"export theItems to POSIX file {applescript_quote(str(output_dir))} with using originals",
        "end tell",
        "end timeout",
    ]


def build_media_export_applescript(
    media_id: str,
    output_dir: pathlib.Path,
    timeout_seconds: int,
) -> list[str]:
    return [
        f"with timeout of {timeout_seconds} seconds",
        f'tell application id "{PHOTOS_BUNDLE_ID}"',
        f"set theItem to first media item whose id is {applescript_quote(media_id)}",
        f"export {{theItem}} to POSIX file {applescript_quote(str(output_dir))} with using originals",
        "end tell",
        "end timeout",
    ]


def parse_count_payload(payload: str) -> int:
    data = json.loads(payload.strip())
    return int(data["count"])


def manifest_path(output_dir: pathlib.Path) -> pathlib.Path:
    return output_dir.expanduser() / MANIFEST_FILENAME


def default_manifest(mode: str) -> dict[str, object]:
    return {
        "version": 2,
        "mode": mode,
        "completed_media_ids": [],
        "completed_buckets": [],
    }


def load_manifest(output_dir: pathlib.Path, mode: str) -> dict[str, object]:
    path = manifest_path(output_dir)
    if not path.exists():
        return default_manifest(mode)

    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("version", 2)
    data.setdefault("mode", mode)
    data.setdefault("completed_media_ids", [])
    data.setdefault("completed_buckets", [])
    if data["mode"] != mode:
        raise CLIError(
            f"Manifest mode mismatch at {path}: expected {mode}, found {data['mode']}"
        )
    return data


def save_manifest(output_dir: pathlib.Path, manifest: dict[str, object]) -> pathlib.Path:
    path = manifest_path(output_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path


def bucket_relative_dir(media_item: dict[str, object]) -> pathlib.Path:
    raw_date = media_item.get("date")
    if not raw_date or not isinstance(raw_date, str) or len(raw_date) < 7:
        return pathlib.Path("unknown-date")
    year = raw_date[0:4]
    month = raw_date[5:7]
    if not (year.isdigit() and month.isdigit()):
        return pathlib.Path("unknown-date")
    return pathlib.Path(year) / month


def record_exported_media_item(
    manifest: dict[str, object],
    media_item: dict[str, object],
) -> None:
    media_id = str(media_item["id"])
    bucket = bucket_relative_dir(media_item).as_posix()
    completed_media_ids = manifest.setdefault("completed_media_ids", [])
    completed_buckets = manifest.setdefault("completed_buckets", [])
    if media_id not in completed_media_ids:
        completed_media_ids.append(media_id)
    if bucket not in completed_buckets:
        completed_buckets.append(bucket)


def should_export_media_item(
    media_item: dict[str, object],
    manifest: dict[str, object],
) -> bool:
    return str(media_item["id"]) not in set(manifest.get("completed_media_ids", []))


def select_pending_media_items(
    media_items: list[dict[str, object]],
    manifest: dict[str, object],
    max_new_exports: int | None = None,
) -> list[dict[str, object]]:
    pending = [item for item in media_items if should_export_media_item(item, manifest)]
    if max_new_exports is not None:
        return pending[:max_new_exports]
    return pending


def human_size(size_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(size_bytes)
    for unit in units:
        if size < 1024.0 or unit == units[-1]:
            return f"{size:.1f}{unit}"
        size /= 1024.0
    return f"{size_bytes}B"


def discover_available_volumes(volumes_root: pathlib.Path | None = None) -> list[pathlib.Path]:
    root = volumes_root if volumes_root is not None else pathlib.Path("/Volumes")
    if not root.exists():
        return []
    candidates: list[pathlib.Path] = []
    for path in sorted(root.iterdir()):
        if not path.is_dir() or path.name.startswith("."):
            continue
        if os.access(path, os.W_OK):
            candidates.append(path)
    return candidates


def recommend_output_paths(
    mode: str,
    home: pathlib.Path | None = None,
    selected_albums: list[str] | None = None,
    available_volumes: list[pathlib.Path] | None = None,
    snapshot_label: str | None = None,
) -> list[pathlib.Path]:
    base_home = pathlib.Path(home if home is not None else pathlib.Path.home()).expanduser()
    albums = selected_albums or []
    label = snapshot_label or time.strftime("%Y-%m-%d")

    if mode == "albums_export":
        if len(albums) == 1:
            suffix = pathlib.Path("Albums") / albums[0]
        else:
            suffix = pathlib.Path("Albums Batch") / f"Selection {label}"
    elif mode == "library_export":
        suffix = pathlib.Path(f"Library Snapshot {label}")
    else:
        raise CLIError(f"Unsupported recommendation mode: {mode}")

    suggestions: list[pathlib.Path] = []
    for volume in available_volumes or []:
        suggestions.append(pathlib.Path(volume) / "iCloud Exports" / suffix)
    suggestions.append(base_home / "Pictures" / "iCloud Exports" / suffix)
    suggestions.append(base_home / "Downloads" / "iCloud Exports" / suffix)

    unique_paths: list[pathlib.Path] = []
    seen: set[str] = set()
    for path in suggestions:
        key = str(path)
        if key in seen:
            continue
        seen.add(key)
        unique_paths.append(path)
    return unique_paths


def parse_selection_list(raw: str, max_index: int) -> list[int]:
    if max_index <= 0:
        raise CLIError("No selectable items are available.")
    values: list[int] = []
    seen: set[int] = set()
    for chunk in raw.split(","):
        part = chunk.strip()
        if not part:
            continue
        if "-" in part:
            pieces = [piece.strip() for piece in part.split("-", 1)]
            if len(pieces) != 2 or not all(piece.isdigit() for piece in pieces):
                raise CLIError(f"Invalid selection range: {part}")
            start, end = int(pieces[0]), int(pieces[1])
            if start > end:
                raise CLIError(f"Invalid selection range: {part}")
            items = range(start, end + 1)
        else:
            if not part.isdigit():
                raise CLIError(f"Invalid selection value: {part}")
            items = [int(part)]
        for item in items:
            if item < 1 or item > max_index:
                raise CLIError(f"Selection out of range: {item}")
            if item not in seen:
                seen.add(item)
                values.append(item)
    if not values:
        raise CLIError("No selections were provided.")
    return values


def run_command(command: list[str]) -> str:
    completed = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip() or "command failed"
        raise CLIError(detail)
    return completed.stdout.strip()


def run_osascript_lines(lines: list[str], language: str | None = None) -> str:
    command = ["osascript"]
    if language:
        command.extend(["-l", language])
    for line in lines:
        command.extend(["-e", line])
    return run_command(command)


def open_photos_app() -> None:
    subprocess.run(["open", str(PHOTOS_APP_PATH)], check=False)
    time.sleep(2)


def get_album_count(album_name: str) -> int:
    payload = run_osascript_lines([build_count_jxa(album_name)], language="JavaScript")
    data = json.loads(payload)
    if not data.get("found"):
        raise CLIError(f'Album not found: "{album_name}"')
    return parse_count_payload(payload)


def list_album_names() -> list[str]:
    payload = run_osascript_lines([build_album_list_jxa()], language="JavaScript")
    names = json.loads(payload)
    return sorted(str(name) for name in names)


def list_library_media_items(limit: int | None = None) -> list[dict[str, object]]:
    payload = run_osascript_lines([build_library_list_jxa(limit)], language="JavaScript")
    items = json.loads(payload)
    return [dict(item) for item in items]


def list_album_media_items(
    album_name: str,
    limit: int | None = None,
) -> list[dict[str, object]]:
    payload = run_osascript_lines([build_album_media_list_jxa(album_name, limit)], language="JavaScript")
    items = json.loads(payload)
    return [dict(item) for item in items]


def ensure_output_dir(output_dir: pathlib.Path, force: bool) -> pathlib.Path:
    output_dir = output_dir.expanduser()
    if output_dir.exists() and not output_dir.is_dir():
        raise CLIError(f"Output path is not a directory: {output_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    if not force and any(output_dir.iterdir()):
        raise CLIError(
            f"Output directory already contains files: {output_dir}. "
            "Use --force to export into a non-empty directory."
        )
    return output_dir


def ensure_directory(output_dir: pathlib.Path) -> pathlib.Path:
    output_dir = output_dir.expanduser()
    if output_dir.exists() and not output_dir.is_dir():
        raise CLIError(f"Output path is not a directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def prepare_resumable_output_dir(
    output_dir: pathlib.Path,
    mode: str,
    force: bool,
) -> pathlib.Path:
    output_dir = ensure_directory(output_dir)
    has_manifest = manifest_path(output_dir).exists()
    visible_entries = [path for path in output_dir.iterdir() if path.name != MANIFEST_FILENAME]
    if visible_entries and not has_manifest and not force:
        raise CLIError(
            f"Output directory already contains files: {output_dir}. "
            "Use --force for a fresh export into an existing directory."
        )
    if has_manifest:
        load_manifest(output_dir, mode=mode)
    return output_dir


def export_album(album_name: str, output_dir: pathlib.Path, timeout_seconds: int) -> None:
    run_osascript_lines(build_album_export_applescript(album_name, output_dir, timeout_seconds))


def export_media_item(media_id: str, output_dir: pathlib.Path, timeout_seconds: int) -> None:
    run_osascript_lines(build_media_export_applescript(media_id, output_dir, timeout_seconds))


def file_count(output_dir: pathlib.Path) -> int:
    return sum(1 for path in output_dir.rglob("*") if path.is_file())


def byte_size(output_dir: pathlib.Path) -> int:
    return sum(path.stat().st_size for path in output_dir.rglob("*") if path.is_file())


def validate_positive_int(parser: argparse.ArgumentParser, name: str, value: int) -> None:
    if value <= 0:
        parser.error(f"{name} must be a positive integer")


def add_shared_export_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        help="Target directory.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=3600,
        help="AppleScript timeout in seconds. Default: 3600.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only show the planned export summary.",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Do not auto-open Photos before exporting.",
    )


def build_main_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="icloud-photo-export-local",
        description="Export originals from macOS Photos albums or the full library.",
    )
    subparsers = parser.add_subparsers(dest="top_level")

    wizard_parser = subparsers.add_parser(
        "wizard",
        help="Run the interactive export wizard.",
    )
    wizard_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Plan the wizard flow without exporting files.",
    )
    wizard_parser.add_argument(
        "--no-open",
        action="store_true",
        help="Do not auto-open Photos before listing sources.",
    )
    wizard_parser.set_defaults(command="wizard")

    doctor_parser = subparsers.add_parser(
        "doctor",
        help="Check whether this Mac is ready for Photos automation.",
    )
    doctor_parser.add_argument("--json", action="store_true", help="Print JSON output.")
    doctor_parser.set_defaults(command="doctor")

    albums_parser = subparsers.add_parser("albums", help="Album-related commands.")
    albums_subparsers = albums_parser.add_subparsers(dest="albums_command")

    albums_list_parser = albums_subparsers.add_parser("list", help="List album names.")
    albums_list_parser.add_argument(
        "--match",
        help="Only show albums whose name contains this substring.",
    )
    albums_list_parser.add_argument("--json", action="store_true", help="Print JSON output.")
    albums_list_parser.add_argument(
        "--no-open",
        action="store_true",
        help="Do not auto-open Photos before listing albums.",
    )
    albums_list_parser.set_defaults(command="albums_list")

    albums_export_parser = albums_subparsers.add_parser(
        "export",
        help="Export originals from a named album.",
    )
    albums_export_parser.add_argument("--album", required=True, help="Album name.")
    albums_export_parser.add_argument(
        "--force",
        action="store_true",
        help="Allow exporting into a non-empty target directory.",
    )
    albums_export_parser.add_argument(
        "--batch-size",
        type=int,
        help="Export at most N new media items this run with resume support.",
    )
    albums_export_parser.add_argument(
        "--limit",
        type=int,
        help="Only inspect the first N album media items.",
    )
    add_shared_export_args(albums_export_parser)
    albums_export_parser.set_defaults(command="albums_export")

    library_parser = subparsers.add_parser("library", help="Full library commands.")
    library_subparsers = library_parser.add_subparsers(dest="library_command")

    library_export_parser = library_subparsers.add_parser(
        "export",
        help="Export a full-library snapshot with resume support.",
    )
    library_export_parser.add_argument(
        "--limit",
        type=int,
        help="Only inspect the first N media items. Useful for smoke tests.",
    )
    library_export_parser.add_argument(
        "--batch-size",
        type=int,
        help="Export at most N new media items this run.",
    )
    library_export_parser.add_argument(
        "--json",
        action="store_true",
        help="Print JSON summary in addition to human-readable output.",
    )
    library_export_parser.add_argument(
        "--force",
        action="store_true",
        help="Allow exporting into an existing directory without a manifest.",
    )
    add_shared_export_args(library_export_parser)
    library_export_parser.set_defaults(command="library_export")

    return parser


def build_legacy_album_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="icloud-photo-export-local",
        description="Legacy album export form. Equivalent to 'albums export --album <name>'.",
    )
    parser.add_argument("album", help="Album name.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow exporting into a non-empty target directory.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        help="Export at most N new media items this run with resume support.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Only inspect the first N album media items.",
    )
    add_shared_export_args(parser)
    parser.set_defaults(command="albums_export")
    return parser


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    args_list = list(sys.argv[1:] if argv is None else argv)
    if not args_list:
        args_list = ["wizard"]

    if args_list[0] not in KNOWN_TOP_LEVEL_COMMANDS and not args_list[0].startswith("-"):
        parser = build_legacy_album_parser()
        args = parser.parse_args(args_list)
    else:
        parser = build_main_parser()
        args = parser.parse_args(args_list)
        if not getattr(args, "command", None):
            parser.error("a command is required")

    if hasattr(args, "timeout"):
        validate_positive_int(parser, "--timeout", args.timeout)
    if hasattr(args, "limit") and args.limit is not None:
        validate_positive_int(parser, "--limit", args.limit)
    if hasattr(args, "batch_size") and args.batch_size is not None:
        validate_positive_int(parser, "--batch-size", args.batch_size)
    return args


def doctor_report() -> list[dict[str, str]]:
    os_name = platform.system()
    mac_version = platform.mac_ver()[0] or "unknown"
    osascript_path = shutil.which("osascript")
    free_home = shutil.disk_usage(pathlib.Path.home()).free
    report = [
        {
            "check": "platform",
            "status": "ok" if os_name == "Darwin" else "error",
            "detail": f"platform={os_name}",
        },
        {
            "check": "macos_version",
            "status": "ok" if os_name == "Darwin" else "warning",
            "detail": f"macOS={mac_version}",
        },
        {
            "check": "photos_app",
            "status": "ok" if PHOTOS_APP_PATH.exists() else "error",
            "detail": str(PHOTOS_APP_PATH),
        },
        {
            "check": "photos_scripting_dictionary",
            "status": "ok" if PHOTOS_SDEF_PATH.exists() else "error",
            "detail": str(PHOTOS_SDEF_PATH),
        },
        {
            "check": "osascript",
            "status": "ok" if osascript_path else "error",
            "detail": osascript_path or "not found in PATH",
        },
        {
            "check": "disk_free_home",
            "status": "ok" if free_home >= 20 * 1024 * 1024 * 1024 else "warning",
            "detail": f"{human_size(free_home)} free under {pathlib.Path.home()}",
        },
        {
            "check": "automation_permission",
            "status": "warning",
            "detail": "Photos automation still requires a one-time macOS Automation approval prompt.",
        },
    ]
    return report


def handle_doctor(args: argparse.Namespace) -> int:
    report = doctor_report()
    overall_ok = all(item["status"] != "error" for item in report)
    if args.json:
        print(json.dumps({"ok": overall_ok, "checks": report}, indent=2, ensure_ascii=False))
    else:
        for item in report:
            print(f"[{item['status']}] {item['check']}: {item['detail']}")
        print(f"Overall: {'ready' if overall_ok else 'not ready'}")
    return 0 if overall_ok else 1


def handle_albums_list(args: argparse.Namespace) -> int:
    if not args.no_open:
        open_photos_app()
    names = list_album_names()
    if args.match:
        names = [name for name in names if args.match in name]
    if args.json:
        print(json.dumps(names, indent=2, ensure_ascii=False))
    else:
        for name in names:
            print(name)
    return 0


def run_media_export(
    media_items: list[dict[str, object]],
    output_dir: pathlib.Path,
    timeout_seconds: int,
    mode: str,
    max_new_exports: int | None,
    dry_run: bool,
    force: bool,
    json_summary: bool = False,
) -> int:
    output_dir = output_dir.expanduser()
    if dry_run:
        manifest = load_manifest(output_dir, mode=mode) if output_dir.exists() else default_manifest(mode)
    else:
        output_dir = prepare_resumable_output_dir(output_dir, mode=mode, force=force)
        manifest = load_manifest(output_dir, mode=mode)

    pending_total = select_pending_media_items(media_items, manifest, max_new_exports=None)
    planned_items = select_pending_media_items(
        media_items,
        manifest,
        max_new_exports=max_new_exports,
    )
    summary = {
        "output": str(output_dir),
        "media_items_total": len(media_items),
        "media_items_pending_total": len(pending_total),
        "media_items_planned_this_run": len(planned_items),
        "manifest": str(manifest_path(output_dir)),
    }

    print(f"Output: {summary['output']}")
    print(f"Media items total: {summary['media_items_total']}")
    print(f"Media items pending: {summary['media_items_pending_total']}")
    print(f"Media items planned this run: {summary['media_items_planned_this_run']}")
    print(f"Manifest: {summary['manifest']}")
    if json_summary:
        print(json.dumps(summary, indent=2, ensure_ascii=False))

    if dry_run or not planned_items:
        if not planned_items:
            print("Nothing new to export.")
        return 0

    for index, media_item in enumerate(planned_items, start=1):
        bucket_dir = output_dir / bucket_relative_dir(media_item)
        ensure_directory(bucket_dir)
        export_media_item(str(media_item["id"]), bucket_dir, timeout_seconds)
        record_exported_media_item(manifest, media_item)
        save_manifest(output_dir, manifest)
        print(
            f"[{index}/{len(planned_items)}] exported "
            f"{media_item.get('filename') or media_item['id']} -> {bucket_dir}"
        )

    exported_files = file_count(output_dir)
    exported_size = byte_size(output_dir)
    print(
        f"Done. Export now contains {exported_files} files "
        f"({human_size(exported_size)})."
    )
    return 0


def handle_albums_export(args: argparse.Namespace) -> int:
    output_dir = args.out.expanduser() if args.out else default_album_output_dir(args.album)

    if not args.no_open:
        open_photos_app()

    if args.batch_size is not None:
        media_items = list_album_media_items(args.album, limit=args.limit)
        print(f'Album: "{args.album}"')
        return run_media_export(
            media_items=media_items,
            output_dir=output_dir,
            timeout_seconds=args.timeout,
            mode="albums_export",
            max_new_exports=args.batch_size,
            dry_run=args.dry_run,
            force=args.force,
        )

    album_count = get_album_count(args.album)
    print(f'Album: "{args.album}"')
    print(f"Media items: {album_count}")
    print(f"Output: {output_dir}")

    if album_count == 0:
        print("Album is empty. Nothing to export.")
        return 0

    if args.dry_run:
        return 0

    output_dir = ensure_output_dir(output_dir, force=args.force)
    print("Exporting originals from Photos...")
    export_album(args.album, output_dir, args.timeout)

    exported_files = file_count(output_dir)
    exported_size = byte_size(output_dir)
    if exported_files == 0:
        raise CLIError(
            "Photos export completed without writing files. "
            "Make sure Photos has permission and the originals are available from iCloud."
        )

    print(
        f"Done. Exported {album_count} media items into {exported_files} files "
        f"({human_size(exported_size)})."
    )
    return 0


def handle_library_export(args: argparse.Namespace) -> int:
    output_dir = args.out.expanduser() if args.out else default_library_output_dir()

    if not args.no_open:
        open_photos_app()

    media_items = list_library_media_items(limit=args.limit)
    print("Mode: library export")
    return run_media_export(
        media_items=media_items,
        output_dir=output_dir,
        timeout_seconds=args.timeout,
        mode="library_export",
        max_new_exports=args.batch_size,
        dry_run=args.dry_run,
        force=args.force,
        json_summary=args.json,
    )


def prompt_choice(
    message: str,
    options: list[str],
    default: int = 1,
    input_func=input,
) -> int:
    while True:
        print(message)
        for index, option in enumerate(options, start=1):
            marker = " (default)" if index == default else ""
            print(f"  {index}. {option}{marker}")
        raw = input_func("> ").strip()
        if not raw:
            return default
        if raw.isdigit():
            value = int(raw)
            if 1 <= value <= len(options):
                return value
        print("Please enter one of the listed numbers.")


def prompt_text(message: str, default: str = "", input_func=input) -> str:
    suffix = f" [{default}]" if default else ""
    raw = input_func(f"{message}{suffix}: ").strip()
    return raw or default


def prompt_integer(message: str, default: int, minimum: int = 1, input_func=input) -> int:
    while True:
        raw = input_func(f"{message} [{default}]: ").strip()
        if not raw:
            return default
        if raw.isdigit() and int(raw) >= minimum:
            return int(raw)
        print(f"Please enter an integer greater than or equal to {minimum}.")


def choose_albums_interactively(input_func=input) -> list[str]:
    album_names = list_album_names()
    if not album_names:
        raise CLIError("No albums were found in Photos.")

    while True:
        filter_text = prompt_text(
            "Album filter keyword (leave empty to show all; use a short substring to narrow results)",
            default="",
            input_func=input_func,
        )
        matches = [
            name for name in album_names if not filter_text or filter_text.lower() in name.lower()
        ]
        if not matches:
            print("No albums matched that filter. Try again.")
            continue
        if len(matches) > 25:
            print(f"Found {len(matches)} albums. Narrow the filter before selecting.")
            continue

        print("Matching albums:")
        for index, name in enumerate(matches, start=1):
            print(f"  {index}. {name}")
        raw_selection = prompt_text(
            "Choose album numbers (example: 1 or 1,3-5)",
            input_func=input_func,
        )
        selection = parse_selection_list(raw_selection, max_index=len(matches))
        return [matches[index - 1] for index in selection]


def choose_output_path_interactively(
    mode: str,
    selected_albums: list[str],
    input_func=input,
) -> pathlib.Path:
    suggestions = recommend_output_paths(
        mode=mode,
        selected_albums=selected_albums,
        available_volumes=discover_available_volumes(),
    )
    options = [str(path) for path in suggestions]
    options.append("Enter a custom path")
    choice = prompt_choice("Where should exported files be stored?", options, default=1, input_func=input_func)
    if choice == len(options):
        custom = prompt_text("Custom output path", default=str(suggestions[0]), input_func=input_func)
        return pathlib.Path(custom).expanduser()
    return suggestions[choice - 1]


def handle_wizard(args: argparse.Namespace) -> int:
    print("iCloud Photo Export Wizard")
    print()

    report = doctor_report()
    overall_ok = all(item["status"] != "error" for item in report)
    for item in report:
        print(f"[{item['status']}] {item['check']}: {item['detail']}")
    print()
    if not overall_ok:
        raise CLIError("This Mac is not ready for Photos automation yet.")

    source_choice = prompt_choice(
        "What do you want to export?",
        [
            "One or more albums",
            "The full Photos library",
        ],
        default=1,
    )

    if not args.no_open:
        open_photos_app()

    timeout_seconds = 3600
    export_mode = "albums_export" if source_choice == 1 else "library_export"
    selected_albums: list[str] = []
    batch_size: int | None = None
    limit: int | None = None

    if export_mode == "albums_export":
        selected_albums = choose_albums_interactively()
        batch_choice = prompt_choice(
            "How should album export run?",
            [
                "Export all items now",
                "Export in batches (resume supported)",
            ],
            default=1,
        )
        if batch_choice == 2:
            batch_size = prompt_integer("How many new media items per album this run?", default=100)
    else:
        run_choice = prompt_choice(
            "How should full-library export run?",
            [
                "Export all pending items now",
                "Export a batch this run",
                "Dry-run only for the first N items",
            ],
            default=2,
        )
        if run_choice == 2:
            batch_size = prompt_integer("How many new media items this run?", default=250)
        if run_choice == 3:
            limit = prompt_integer("How many library items should the dry-run inspect?", default=100)

    output_path = choose_output_path_interactively(export_mode, selected_albums)

    final_choice = prompt_choice(
        "Next step?",
        [
            "Start export now",
            "Do a dry-run first",
            "Cancel",
        ],
        default=2 if args.dry_run else 1,
    )
    if final_choice == 3:
        print("Cancelled.")
        return 0

    dry_run = args.dry_run or final_choice == 2

    if export_mode == "albums_export":
        print()
        print(f"Albums selected: {len(selected_albums)}")
        for name in selected_albums:
            print(f"  - {name}")
        print(f"Output root: {output_path}")
        if batch_size is None:
            print("Mode: full album export")
        else:
            print(f"Mode: resumable batch export ({batch_size} new items per album)")
        print()

        for album_name in selected_albums:
            album_output = output_path / album_name if len(selected_albums) > 1 else output_path
            album_args = argparse.Namespace(
                album=album_name,
                out=album_output,
                timeout=timeout_seconds,
                dry_run=dry_run,
                no_open=True,
                force=False,
                batch_size=batch_size,
                limit=None,
                command="albums_export",
            )
            handle_albums_export(album_args)
        return 0

    print()
    print("Source: full Photos library")
    print(f"Output: {output_path}")
    if limit is not None:
        print(f"Mode: dry-run over the first {limit} library items")
    elif batch_size is None:
        print("Mode: export all pending items")
    else:
        print(f"Mode: export {batch_size} new items this run")
    print()

    library_args = argparse.Namespace(
        out=output_path,
        timeout=timeout_seconds,
        dry_run=dry_run or limit is not None,
        no_open=True,
        force=False,
        batch_size=batch_size,
        limit=limit,
        json=False,
        command="library_export",
    )
    return handle_library_export(library_args)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "wizard":
        return handle_wizard(args)
    if args.command == "doctor":
        return handle_doctor(args)
    if args.command == "albums_list":
        return handle_albums_list(args)
    if args.command == "albums_export":
        return handle_albums_export(args)
    if args.command == "library_export":
        return handle_library_export(args)
    raise CLIError(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CLIError as exc:
        print(f"icloud-photo-export-local: {exc}", file=sys.stderr)
        raise SystemExit(1)
