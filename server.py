# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Resolver-TNG
"""Unofficial Configurator for Kiro 10-Key Macropad (Mir T10+) — Localhost-only Vial HID bridge & Web UI."""

from __future__ import annotations

import argparse
import datetime
import hmac
import json
import mimetypes
import re
import secrets
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from keycodes import build_shortcut_keycode, describe_keycode, get_keycode_catalog
from presets import BUILT_IN_PRESETS
from vial_hid import VialDeviceClient, enumerate_vial_devices

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
BACKUP_DIR = BASE_DIR / "backups"
PROFILE_DIR = BASE_DIR / "profiles"

BACKUP_DIR.mkdir(exist_ok=True)
PROFILE_DIR.mkdir(exist_ok=True)

client = VialDeviceClient()

# Per-process random token injected into index.html to prevent cross-origin CSRF
SESSION_TOKEN = secrets.token_urlsafe(32)
ALLOWED_HOSTS: set[str] = {"127.0.0.1:4190", "localhost:4190"}
ALLOWED_ORIGINS: set[str] = {"http://127.0.0.1:4190", "http://localhost:4190"}

CSP_HEADER = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "connect-src 'self'; "
    "font-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'"
)


def _safe_slug(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_\-\u3040-\u30ff\u4e00-\u9fff]+", "_", name.strip())
    return slug[:64].strip("_") or "profile"


def _ensure_initial_backup(state: dict[str, Any]) -> str | None:
    """Save an immutable snapshot the first time a device UID is seen."""
    uid = state.get("device", {}).get("uid")
    if not uid:
        return None
    backup_path = BACKUP_DIR / f"factory_backup_{uid}.json"
    if not backup_path.exists():
        snapshot = {
            "name": f"初回自動バックアップ ({state['device'].get('product', 'T10+')})",
            "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "uid": uid,
            "keymap": state["keymap"],
            "encoders": state["encoders"],
            "macros": state["macros"],
            "lighting": {
                "mode": state["lighting"]["mode"],
                "speed": state["lighting"]["speed"],
                "hsv": state["lighting"]["hsv"],
            },
        }
        backup_path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    return backup_path.name


def _enrich_state(state: dict[str, Any]) -> dict[str, Any]:
    """Attach human-readable keycode metadata and catalog for frontend rendering."""
    custom_kcs = state.get("custom_keycodes", [])
    keymap_info = [
        [[describe_keycode(kc, custom_kcs) for kc in row] for row in layer]
        for layer in state["keymap"]
    ]
    encoders_info = [
        {
            "ccw": describe_keycode(enc["ccw"], custom_kcs),
            "cw": describe_keycode(enc["cw"], custom_kcs),
        }
        for enc in state["encoders"]
    ]
    state["keymap_info"] = keymap_info
    state["encoders_info"] = encoders_info
    state["catalog"] = get_keycode_catalog(
        layer_count=state["layer_count"],
        macro_count=state["macros"]["count"],
        tap_dance_count=state["dynamic_entries"]["tap_dance"],
        custom_keycodes=custom_kcs,
    )
    state["initial_backup_file"] = _ensure_initial_backup(state)
    return state


def _list_saved_files(directory: Path, kind: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for p in sorted(directory.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            items.append(
                {
                    "id": p.stem,
                    "filename": p.name,
                    "kind": kind,
                    "name": data.get("name", p.stem),
                    "description": data.get("description", ""),
                    "created_at": data.get("created_at", ""),
                    "data": data,
                }
            )
        except Exception:
            continue
    return items


class KiroRequestHandler(BaseHTTPRequestHandler):
    server_version = "KiroMacropadStudio/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress noisy polling logs for /api/matrix
        if args and "/api/matrix" in str(args[0]):
            return
        super().log_message(format, *args)

    def _send_security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CSP_HEADER)

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._send_security_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _validate_host(self) -> bool:
        """Prevent DNS rebinding by enforcing exact loopback Host header."""
        host = (self.headers.get("Host") or "").strip().lower()
        if host not in ALLOWED_HOSTS:
            self._send_json({"ok": False, "error": "Forbidden Host header"}, status=403)
            return False
        return True

    def _validate_post_security(self) -> bool:
        """Enforce same-origin, JSON content-type, and per-session CSRF token on all writes."""
        if not self._validate_host():
            return False

        origin = (self.headers.get("Origin") or "").strip().lower()
        if origin and origin not in ALLOWED_ORIGINS:
            self._send_json({"ok": False, "error": "Forbidden Origin"}, status=403)
            return False

        fetch_site = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
        if fetch_site and fetch_site not in ("same-origin", "none"):
            self._send_json({"ok": False, "error": "Cross-site request blocked"}, status=403)
            return False

        ctype = (self.headers.get("Content-Type") or "").lower()
        if not ctype.startswith("application/json"):
            self._send_json({"ok": False, "error": "Content-Type must be application/json"}, status=415)
            return False

        token = self.headers.get("X-Session-Token") or ""
        if not hmac.compare_digest(token, SESSION_TOKEN):
            self._send_json({"ok": False, "error": "Invalid or missing session token"}, status=403)
            return False

        return True

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        if length > 2 * 1024 * 1024:
            raise ValueError("Payload too large")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        if not self._validate_host():
            return

        parsed = urlparse(self.path)
        path = parsed.path

        try:
            if path == "/api/devices":
                self._send_json({"devices": enumerate_vial_devices()})
                return

            if path == "/api/state":
                qs = parse_qs(parsed.query)
                force = qs.get("reconnect", ["0"])[0] == "1"
                state = _enrich_state(client.get_full_state(force_reconnect=force))
                self._send_json(state)
                return

            if path == "/api/matrix":
                pressed = client.get_matrix_state()
                self._send_json({"pressed": pressed})
                return

            if path == "/api/presets":
                custom_kcs = client._cached_meta.get("custom_keycodes", [])
                enriched_presets = []
                for p in BUILT_IN_PRESETS:
                    enriched_presets.append(
                        {
                            **p,
                            "preview_layer0": [
                                [describe_keycode(kc, custom_kcs)["label"] for kc in row]
                                for row in p["keymap"][0]
                            ],
                        }
                    )
                self._send_json(
                    {
                        "built_in": enriched_presets,
                        "backups": _list_saved_files(BACKUP_DIR, "backup"),
                        "profiles": _list_saved_files(PROFILE_DIR, "profile"),
                    }
                )
                return

            # Static files
            self._serve_static(path)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=500)

    def do_POST(self) -> None:
        if not self._validate_post_security():
            return

        parsed = urlparse(self.path)
        path = parsed.path
        try:
            body = self._read_json_body()

            if path == "/api/key":
                res = client.set_key(
                    layer=int(body["layer"]),
                    row=int(body["row"]),
                    col=int(body["col"]),
                    keycode=int(body["keycode"]),
                )
                self._send_json(res)
                return

            if path == "/api/encoder":
                res = client.set_encoder(
                    layer=int(body["layer"]),
                    index=int(body.get("index", 0)),
                    direction=int(body["direction"]),
                    keycode=int(body["keycode"]),
                )
                self._send_json(res)
                return

            if path == "/api/shortcut-code":
                kc = build_shortcut_keycode(
                    base_code=int(body["base_code"]),
                    ctrl=bool(body.get("ctrl")),
                    shift=bool(body.get("shift")),
                    alt=bool(body.get("alt")),
                    gui=bool(body.get("gui")),
                    right=bool(body.get("right")),
                )
                self._send_json({"keycode": kc, "info": describe_keycode(kc)})
                return

            if path == "/api/macros":
                res = client.set_macros(body["items"])
                self._send_json(res)
                return

            if path == "/api/lighting":
                hsv = body.get("hsv", {})
                res = client.set_lighting(
                    mode=int(body["mode"]),
                    speed=int(body["speed"]),
                    h=int(hsv["h"]),
                    s=int(hsv["s"]),
                    v=int(hsv["v"]),
                    save=bool(body.get("save", False)),
                )
                self._send_json(res)
                return

            if path == "/api/lighting/save":
                self._send_json(client.save_lighting())
                return

            if path == "/api/presets/apply":
                preset_id = body.get("preset_id")
                apply_lighting = bool(body.get("apply_lighting", True))
                profile_data = body.get("profile")

                if preset_id and not profile_data:
                    for p in BUILT_IN_PRESETS:
                        if p["id"] == preset_id:
                            profile_data = p
                            break
                if not profile_data:
                    raise ValueError("適用するプリセットまたはプロファイルデータが見つかりません。")

                res = client.apply_profile(profile_data, apply_lighting=apply_lighting, save_lighting=apply_lighting)
                state = _enrich_state(client.get_full_state())
                self._send_json({**res, "state": state})
                return

            if path == "/api/profiles/save":
                name = str(body.get("name", "My KIRO Profile")).strip() or "My KIRO Profile"
                desc = str(body.get("description", "")).strip()
                kind = "backup" if body.get("kind") == "backup" else "profile"
                target_dir = BACKUP_DIR if kind == "backup" else PROFILE_DIR
                state = client.get_full_state()
                ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{_safe_slug(name)}_{ts}.json"
                payload = {
                    "name": name,
                    "description": desc,
                    "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
                    "uid": state["device"]["uid"],
                    "keymap": state["keymap"],
                    "encoders": state["encoders"],
                    "macros": state["macros"],
                    "lighting": {
                        "mode": state["lighting"]["mode"],
                        "speed": state["lighting"]["speed"],
                        "hsv": state["lighting"]["hsv"],
                    },
                }
                (target_dir / filename).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
                self._send_json({"ok": True, "filename": filename, "profile": payload})
                return

            if path == "/api/profiles/delete":
                filename = Path(str(body.get("filename", ""))).name
                if not filename.endswith(".json") or filename.startswith("factory_backup_"):
                    raise ValueError("このファイルは削除できません（工場出荷バックアップは保護されています）。")
                target = (PROFILE_DIR / filename).resolve()
                if target.parent != PROFILE_DIR.resolve() or not target.exists():
                    raise FileNotFoundError("プロファイルが見つかりません。")
                target.unlink()
                self._send_json({"ok": True})
                return

            self._send_json({"ok": False, "error": "Not found"}, status=404)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)

    def _serve_static(self, req_path: str) -> None:
        rel = "index.html" if req_path in ("/", "") else req_path.lstrip("/")
        file_path = (WEB_DIR / rel).resolve()
        if not str(file_path).startswith(str(WEB_DIR.resolve())) or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        mime, _ = mimetypes.guess_type(str(file_path))
        if rel == "index.html":
            html = file_path.read_text(encoding="utf-8").replace("__KIRO_SESSION_TOKEN__", SESSION_TOKEN)
            content = html.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        else:
            content = file_path.read_bytes()
            ctype = (
                f"{mime or 'application/octet-stream'}; charset=utf-8"
                if (mime or "").startswith("text/") or mime == "application/javascript"
                else (mime or "application/octet-stream")
            )
        self.send_response(HTTPStatus.OK)
        self._send_security_headers()
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)


def main() -> None:
    parser = argparse.ArgumentParser(description="KIRO Macropad Studio local server (loopback only)")
    parser.add_argument("--port", type=int, default=4190, help="Port on 127.0.0.1 (default: 4190)")
    parser.add_argument("--open", action="store_true", help="Open browser automatically")
    args = parser.parse_args()

    host = "127.0.0.1"
    ALLOWED_HOSTS.clear()
    ALLOWED_HOSTS.update({f"127.0.0.1:{args.port}", f"localhost:{args.port}"})
    ALLOWED_ORIGINS.clear()
    ALLOWED_ORIGINS.update({f"http://127.0.0.1:{args.port}", f"http://localhost:{args.port}"})

    server = ThreadingHTTPServer((host, args.port), KiroRequestHandler)
    url = f"http://{host}:{args.port}"
    print(f"KIRO Macropad Studio listening on {url} (loopback-only, CSRF token enabled)", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...", flush=True)
    finally:
        client.close()
        server.server_close()


if __name__ == "__main__":
    main()
