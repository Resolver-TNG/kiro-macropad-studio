# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Resolver-TNG
"""Windows native Raw HID transport and Vial Protocol v6 driver (zero external dependencies)."""

from __future__ import annotations

import ctypes
import ctypes.wintypes as w
import json
import lzma
import struct
import threading
import time
from typing import Any

from keycodes import VIALRGB_EFFECTS, describe_keycode

# VIA / Vial Protocol Constants
CMD_VIA_GET_PROTOCOL_VERSION = 0x01
CMD_VIA_GET_KEYBOARD_VALUE = 0x02
CMD_VIA_SET_KEYCODE = 0x05
CMD_VIA_LIGHTING_SET_VALUE = 0x07
CMD_VIA_LIGHTING_GET_VALUE = 0x08
CMD_VIA_LIGHTING_SAVE = 0x09
CMD_VIA_MACRO_GET_COUNT = 0x0C
CMD_VIA_MACRO_GET_BUFFER_SIZE = 0x0D
CMD_VIA_MACRO_GET_BUFFER = 0x0E
CMD_VIA_MACRO_SET_BUFFER = 0x0F
CMD_VIA_GET_LAYER_COUNT = 0x11
CMD_VIA_KEYMAP_GET_BUFFER = 0x12
CMD_VIA_VIAL_PREFIX = 0xFE

VIA_SWITCH_MATRIX_STATE = 0x03

VIALRGB_GET_INFO = 0x40
VIALRGB_GET_MODE = 0x41
VIALRGB_GET_SUPPORTED = 0x42
VIALRGB_GET_NUMBER_LEDS = 0x43
VIALRGB_SET_MODE = 0x41

CMD_VIAL_GET_KEYBOARD_ID = 0x00
CMD_VIAL_GET_SIZE = 0x01
CMD_VIAL_GET_DEFINITION = 0x02
CMD_VIAL_GET_ENCODER = 0x03
CMD_VIAL_SET_ENCODER = 0x04
CMD_VIAL_GET_UNLOCK_STATUS = 0x05
CMD_VIAL_DYNAMIC_ENTRY_OP = 0x0D
DYNAMIC_VIAL_GET_NUMBER_OF_ENTRIES = 0x00

BUFFER_FETCH_CHUNK = 28

# Macro v2 opcodes
SS_QMK_PREFIX = 0x01
SS_TAP_CODE = 0x01
SS_DOWN_CODE = 0x02
SS_UP_CODE = 0x03
SS_DELAY_CODE = 0x04
VIAL_MACRO_EXT_TAP = 0x05
VIAL_MACRO_EXT_DOWN = 0x06
VIAL_MACRO_EXT_UP = 0x07

# Win32 setup
_setupapi = ctypes.windll.setupapi
_hid = ctypes.windll.hid
_kernel32 = ctypes.windll.kernel32

_INVALID_HANDLE = ctypes.c_void_p(-1).value
_GENERIC_READ = 0x80000000
_GENERIC_WRITE = 0x40000000
_FILE_SHARE_READ = 0x00000001
_FILE_SHARE_WRITE = 0x00000002
_OPEN_EXISTING = 3


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", w.DWORD),
        ("Data2", w.WORD),
        ("Data3", w.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class _SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", w.DWORD),
        ("InterfaceClassGuid", _GUID),
        ("Flags", w.DWORD),
        ("Reserved", ctypes.POINTER(w.ULONG)),
    ]


class _HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", w.ULONG),
        ("VendorID", w.USHORT),
        ("ProductID", w.USHORT),
        ("VersionNumber", w.USHORT),
    ]


class _HIDP_CAPS(ctypes.Structure):
    _fields_ = [
        ("Usage", w.USHORT),
        ("UsagePage", w.USHORT),
        ("InputReportByteLength", w.USHORT),
        ("OutputReportByteLength", w.USHORT),
        ("FeatureReportByteLength", w.USHORT),
        ("Reserved", w.USHORT * 17),
        ("NumberLinkCollectionNodes", w.USHORT),
        ("NumberInputButtonCaps", w.USHORT),
        ("NumberInputValueCaps", w.USHORT),
        ("NumberInputDataIndices", w.USHORT),
        ("NumberOutputButtonCaps", w.USHORT),
        ("NumberOutputValueCaps", w.USHORT),
        ("NumberOutputDataIndices", w.USHORT),
        ("NumberFeatureButtonCaps", w.USHORT),
        ("NumberFeatureValueCaps", w.USHORT),
        ("NumberFeatureDataIndices", w.USHORT),
    ]


_setupapi.SetupDiGetClassDevsW.restype = ctypes.c_void_p
_setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(_GUID), w.LPCWSTR, w.HWND, w.DWORD]
_setupapi.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]
_setupapi.SetupDiEnumDeviceInterfaces.argtypes = [
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.POINTER(_GUID),
    w.DWORD,
    ctypes.POINTER(_SP_DEVICE_INTERFACE_DATA),
]
_setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(_SP_DEVICE_INTERFACE_DATA),
    ctypes.c_void_p,
    w.DWORD,
    ctypes.POINTER(w.DWORD),
    ctypes.c_void_p,
]
_kernel32.CreateFileW.restype = ctypes.c_void_p
_kernel32.CreateFileW.argtypes = [
    w.LPCWSTR,
    w.DWORD,
    w.DWORD,
    ctypes.c_void_p,
    w.DWORD,
    w.DWORD,
    ctypes.c_void_p,
]
_kernel32.ReadFile.argtypes = [ctypes.c_void_p, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), ctypes.c_void_p]
_kernel32.WriteFile.argtypes = [ctypes.c_void_p, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), ctypes.c_void_p]
_kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
_hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(_GUID)]
_hid.HidD_GetPreparsedData.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
_hid.HidP_GetCaps.argtypes = [ctypes.c_void_p, ctypes.POINTER(_HIDP_CAPS)]
_hid.HidD_FreePreparsedData.argtypes = [ctypes.c_void_p]
_hid.HidD_GetAttributes.argtypes = [ctypes.c_void_p, ctypes.POINTER(_HIDD_ATTRIBUTES)]
_hid.HidD_GetProductString.argtypes = [ctypes.c_void_p, ctypes.c_void_p, w.ULONG]
_hid.HidD_GetManufacturerString.argtypes = [ctypes.c_void_p, ctypes.c_void_p, w.ULONG]
_hid.HidD_GetSerialNumberString.argtypes = [ctypes.c_void_p, ctypes.c_void_p, w.ULONG]


def enumerate_vial_devices() -> list[dict[str, Any]]:
    """List all connected Vial/QMK Raw HID interfaces (UsagePage 0xFF60, Usage 0x0061)."""
    guid = _GUID()
    _hid.HidD_GetHidGuid(ctypes.byref(guid))
    hdev = _setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None, 0x12)
    if not hdev or hdev == _INVALID_HANDLE:
        return []

    devices: list[dict[str, Any]] = []
    try:
        idx = 0
        while True:
            did = _SP_DEVICE_INTERFACE_DATA()
            did.cbSize = ctypes.sizeof(_SP_DEVICE_INTERFACE_DATA)
            if not _setupapi.SetupDiEnumDeviceInterfaces(hdev, None, ctypes.byref(guid), idx, ctypes.byref(did)):
                break
            idx += 1
            req = w.DWORD(0)
            _setupapi.SetupDiGetDeviceInterfaceDetailW(hdev, ctypes.byref(did), None, 0, ctypes.byref(req), None)
            if req.value == 0:
                continue
            buf = ctypes.create_string_buffer(req.value)
            ctypes.cast(buf, ctypes.POINTER(w.DWORD))[0] = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
            if not _setupapi.SetupDiGetDeviceInterfaceDetailW(hdev, ctypes.byref(did), buf, req.value, None, None):
                continue
            path = ctypes.wstring_at(ctypes.addressof(buf) + 4)

            h = _kernel32.CreateFileW(path, 0, _FILE_SHARE_READ | _FILE_SHARE_WRITE, None, _OPEN_EXISTING, 0, None)
            if not h or h == _INVALID_HANDLE:
                continue
            try:
                attr = _HIDD_ATTRIBUTES()
                attr.Size = ctypes.sizeof(_HIDD_ATTRIBUTES)
                _hid.HidD_GetAttributes(h, ctypes.byref(attr))
                pp = ctypes.c_void_p()
                up = u = inlen = outlen = 0
                if _hid.HidD_GetPreparsedData(h, ctypes.byref(pp)):
                    caps = _HIDP_CAPS()
                    if _hid.HidP_GetCaps(pp, ctypes.byref(caps)) == 0x00110000:
                        up, u = caps.UsagePage, caps.Usage
                        inlen, outlen = caps.InputReportByteLength, caps.OutputReportByteLength
                    _hid.HidD_FreePreparsedData(pp)

                if up == 0xFF60 and u == 0x0061:
                    pbuf = ctypes.create_unicode_buffer(256)
                    mbuf = ctypes.create_unicode_buffer(256)
                    sbuf = ctypes.create_unicode_buffer(256)
                    prod = pbuf.value if _hid.HidD_GetProductString(h, pbuf, 512) else ""
                    mfg = mbuf.value if _hid.HidD_GetManufacturerString(h, mbuf, 512) else ""
                    ser = sbuf.value if _hid.HidD_GetSerialNumberString(h, sbuf, 512) else ""
                    devices.append(
                        {
                            "vid": attr.VendorID,
                            "pid": attr.ProductID,
                            "vid_hex": f"0x{attr.VendorID:04X}",
                            "pid_hex": f"0x{attr.ProductID:04X}",
                            "manufacturer": mfg,
                            "product": prod,
                            "serial": ser,
                            "in_len": inlen,
                            "out_len": outlen,
                            "path": path,
                        }
                    )
            finally:
                _kernel32.CloseHandle(h)
    finally:
        _setupapi.SetupDiDestroyDeviceInfoList(hdev)

    # Prefer Mir T10+ (0xFCAA:0x0111) first
    devices.sort(key=lambda d: (0 if (d["vid"] == 0xFCAA and d["pid"] == 0x0111) else 1, d["product"]))
    return devices


def decode_macro_v2(raw: bytes) -> list[dict[str, Any]]:
    """Decode Vial Protocol v2+ binary macro bytes into structured UI action steps."""
    actions: list[dict[str, Any]] = []
    i = 0
    n = len(raw)
    text_buf = bytearray()

    def flush_text() -> None:
        if text_buf:
            actions.append({"type": "text", "text": text_buf.decode("utf-8", errors="replace")})
            text_buf.clear()

    while i < n:
        b = raw[i]
        if b == SS_QMK_PREFIX and i + 1 < n:
            flush_text()
            op = raw[i + 1]
            if op in (SS_TAP_CODE, SS_DOWN_CODE, SS_UP_CODE) and i + 2 < n:
                kc = raw[i + 2]
                kind = {SS_TAP_CODE: "tap", SS_DOWN_CODE: "down", SS_UP_CODE: "up"}[op]
                actions.append({"type": kind, "keycode": kc})
                i += 3
                continue
            if op in (VIAL_MACRO_EXT_TAP, VIAL_MACRO_EXT_DOWN, VIAL_MACRO_EXT_UP) and i + 3 < n:
                kc = struct.unpack("<H", raw[i + 2 : i + 4])[0]
                if (kc & 0xFF00) == 0xFF00:
                    kc = (kc & 0x00FF) << 8
                kind = {VIAL_MACRO_EXT_TAP: "tap", VIAL_MACRO_EXT_DOWN: "down", VIAL_MACRO_EXT_UP: "up"}[op]
                actions.append({"type": kind, "keycode": kc})
                i += 4
                continue
            if op == SS_DELAY_CODE and i + 3 < n:
                lo = raw[i + 2]
                hi = raw[i + 3]
                delay_ms = (lo - 1) + (hi - 1) * 255
                actions.append({"type": "delay", "ms": max(0, delay_ms)})
                i += 4
                continue
            i += 2
        else:
            text_buf.append(b)
            i += 1

    flush_text()
    return actions


def encode_macro_v2(actions: list[dict[str, Any]]) -> bytes:
    """Encode structured UI action steps into Vial Protocol v2+ binary macro bytes."""
    out = bytearray()
    for act in actions:
        kind = act.get("type")
        if kind == "text":
            txt = str(act.get("text", "")).replace("\x00", "")
            out.extend(txt.encode("utf-8"))
        elif kind in ("tap", "down", "up"):
            kc = int(act.get("keycode", 0)) & 0xFFFF
            out.append(SS_QMK_PREFIX)
            if kc < 256:
                op = {"tap": SS_TAP_CODE, "down": SS_DOWN_CODE, "up": SS_UP_CODE}[kind]
                out.append(op)
                out.append(kc)
            else:
                op = {"tap": VIAL_MACRO_EXT_TAP, "down": VIAL_MACRO_EXT_DOWN, "up": VIAL_MACRO_EXT_UP}[kind]
                out.append(op)
                enc_kc = (0xFF00 | (kc >> 8)) if (kc & 0xFF) == 0 else kc
                out.extend(struct.pack("<H", enc_kc))
        elif kind == "delay":
            ms = max(0, min(65025, int(act.get("ms", 50))))
            out.extend(struct.pack("BBBB", SS_QMK_PREFIX, SS_DELAY_CODE, (ms % 255) + 1, (ms // 255) + 1))
    return bytes(out)


class VialDeviceClient:
    """Thread-safe Vial Raw HID controller with auto-reconnect."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._handle: int | None = None
        self._device_info: dict[str, Any] | None = None
        self._definition: dict[str, Any] | None = None
        self._cached_meta: dict[str, Any] = {}

    def close(self) -> None:
        with self._lock:
            if self._handle is not None:
                _kernel32.CloseHandle(self._handle)
                self._handle = None

    def connect(self, force: bool = False) -> dict[str, Any]:
        with self._lock:
            if self._handle is not None and not force:
                return self._device_info or {}
            self.close()
            devs = enumerate_vial_devices()
            if not devs:
                raise RuntimeError("Vial対応デバイスが見つかりません。USB接続を確認してください。")
            dev = devs[0]
            h = _kernel32.CreateFileW(
                dev["path"],
                _GENERIC_READ | _GENERIC_WRITE,
                _FILE_SHARE_READ | _FILE_SHARE_WRITE,
                None,
                _OPEN_EXISTING,
                0,
                None,
            )
            if not h or h == _INVALID_HANDLE:
                err = ctypes.GetLastError()
                raise RuntimeError(f"HIDデバイスを開けませんでした (Win32 Error {err})。他アプリ（Vial等）が占有していないか確認してください。")
            self._handle = h
            self._device_info = dev
            return dev

    def _send_recv(self, payload: bytes, retries: int = 3) -> bytes:
        with self._lock:
            last_err: Exception | None = None
            for attempt in range(retries):
                if self._handle is None:
                    self.connect()
                assert self._handle is not None
                out_buf = bytes([0x00]) + payload.ljust(32, b"\x00")[:32]
                written = w.DWORD(0)
                ok = _kernel32.WriteFile(self._handle, out_buf, 33, ctypes.byref(written), None)
                if not ok:
                    last_err = OSError(f"HID WriteFile failed: {ctypes.GetLastError()}")
                    self.close()
                    time.sleep(0.05)
                    continue
                in_buf = ctypes.create_string_buffer(33)
                read = w.DWORD(0)
                ok = _kernel32.ReadFile(self._handle, in_buf, 33, ctypes.byref(read), None)
                if not ok:
                    last_err = OSError(f"HID ReadFile failed: {ctypes.GetLastError()}")
                    self.close()
                    time.sleep(0.05)
                    continue
                return in_buf.raw[1:33]
            raise last_err or RuntimeError("HID communication failed")

    def get_full_state(self, force_reconnect: bool = False) -> dict[str, Any]:
        """Read entire device state: definition, keymap, encoders, macros, VialRGB, metadata."""
        with self._lock:
            dev = self.connect(force=force_reconnect)

            via_proto = struct.unpack(">H", self._send_recv(bytes([CMD_VIA_GET_PROTOCOL_VERSION]))[1:3])[0]
            layer_count = self._send_recv(bytes([CMD_VIA_GET_LAYER_COUNT]))[1]
            r_id = self._send_recv(bytes([CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_KEYBOARD_ID]))
            vial_proto, uid = struct.unpack("<IQ", r_id[0:12])
            flags = r_id[12]

            # Definition JSON (cache per UID)
            if self._definition is None or self._cached_meta.get("uid") != f"{uid:016X}":
                def_size = struct.unpack("<I", self._send_recv(bytes([CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_SIZE]))[0:4])[0]
                blocks = (def_size + 31) // 32
                raw_lzma = bytearray()
                for blk in range(blocks):
                    raw_lzma.extend(self._send_recv(struct.pack("<BBI", CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_DEFINITION, blk)))
                self._definition = json.loads(lzma.decompress(bytes(raw_lzma[:def_size])).decode("utf-8"))

            definition = self._definition
            rows = int(definition["matrix"]["rows"])
            cols = int(definition["matrix"]["cols"])
            custom_keycodes = definition.get("customKeycodes", [])

            # Keymap buffer
            total_bytes = layer_count * rows * cols * 2
            km_raw = bytearray()
            offset = 0
            while offset < total_bytes:
                chunk = min(BUFFER_FETCH_CHUNK, total_bytes - offset)
                r = self._send_recv(struct.pack(">BHB", CMD_VIA_KEYMAP_GET_BUFFER, offset, chunk))
                km_raw.extend(r[4 : 4 + chunk])
                offset += chunk

            keymap: list[list[list[int]]] = []
            for layer in range(layer_count):
                layer_rows: list[list[int]] = []
                for row in range(rows):
                    row_vals: list[int] = []
                    for col in range(cols):
                        idx = (layer * rows * cols + row * cols + col) * 2
                        kc = struct.unpack(">H", km_raw[idx : idx + 2])[0]
                        row_vals.append(kc)
                    layer_rows.append(row_vals)
                keymap.append(layer_rows)

            # Encoder keymap (encoder 0: dir 0 = CCW, dir 1 = CW)
            encoders: list[dict[str, int]] = []
            for layer in range(layer_count):
                r_enc = self._send_recv(bytes([CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_ENCODER, layer, 0]))
                ccw, cw = struct.unpack(">HH", r_enc[0:4])
                encoders.append({"ccw": ccw, "cw": cw})

            # Macros
            macro_count = self._send_recv(bytes([CMD_VIA_MACRO_GET_COUNT]))[1]
            macro_buf_size = struct.unpack(">H", self._send_recv(bytes([CMD_VIA_MACRO_GET_BUFFER_SIZE]))[1:3])[0]
            macro_raw = bytearray()
            offset = 0
            while offset < macro_buf_size:
                chunk = min(BUFFER_FETCH_CHUNK, macro_buf_size - offset)
                r = self._send_recv(struct.pack(">BHB", CMD_VIA_MACRO_GET_BUFFER, offset, chunk))
                macro_raw.extend(r[4 : 4 + chunk])
                offset += chunk
                if macro_raw.count(b"\x00") > macro_count:
                    break
            parts = bytes(macro_raw).split(b"\x00")
            parts = (parts + [b""] * macro_count)[:macro_count]
            macros = [decode_macro_v2(p) for p in parts]
            macro_used_bytes = sum(len(p) + 1 for p in parts)

            # Dynamic entry counts
            r_dyn = self._send_recv(bytes([CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, DYNAMIC_VIAL_GET_NUMBER_OF_ENTRIES]))
            tap_dance_count, combo_count, key_override_count = r_dyn[0], r_dyn[1], r_dyn[2]

            # Unlock status
            r_unl = self._send_recv(bytes([CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_UNLOCK_STATUS]))
            unlocked = bool(r_unl[0])

            # VialRGB state
            r_rgb_info = self._send_recv(bytes([CMD_VIA_LIGHTING_GET_VALUE, VIALRGB_GET_INFO]))
            rgb_version = struct.unpack("<H", r_rgb_info[2:4])[0]
            rgb_max_brightness = r_rgb_info[4]

            r_rgb_mode = self._send_recv(bytes([CMD_VIA_LIGHTING_GET_VALUE, VIALRGB_GET_MODE]))
            rgb_mode = struct.unpack("<H", r_rgb_mode[2:4])[0]
            rgb_speed = r_rgb_mode[4]
            rgb_h, rgb_s, rgb_v = r_rgb_mode[5], r_rgb_mode[6], r_rgb_mode[7]

            r_leds = self._send_recv(bytes([CMD_VIA_LIGHTING_GET_VALUE, VIALRGB_GET_NUMBER_LEDS]))
            rgb_led_count = struct.unpack("<H", r_leds[2:4])[0]

            supported_effects: list[dict[str, Any]] = [{"id": 0, "name": VIALRGB_EFFECTS[0]}]
            cur = 0
            while cur < 0xFFFF:
                r_sup = self._send_recv(struct.pack("<BBH", CMD_VIA_LIGHTING_GET_VALUE, VIALRGB_GET_SUPPORTED, cur))
                vals = struct.unpack("<15H", r_sup[2:32])
                stop = False
                for v in vals:
                    if v == 0xFFFF:
                        stop = True
                        break
                    supported_effects.append({"id": v, "name": VIALRGB_EFFECTS.get(v, f"Effect #{v}")})
                    cur = v
                if stop or not vals:
                    break

            self._cached_meta = {
                "uid": f"{uid:016X}",
                "rows": rows,
                "cols": cols,
                "layer_count": layer_count,
                "macro_count": macro_count,
                "macro_buf_size": macro_buf_size,
                "custom_keycodes": custom_keycodes,
            }

            return {
                "connected": True,
                "device": {
                    "manufacturer": dev["manufacturer"],
                    "product": dev["product"],
                    "serial": dev["serial"],
                    "vid": dev["vid_hex"],
                    "pid": dev["pid_hex"],
                    "uid": f"{uid:016X}",
                    "via_protocol": via_proto,
                    "vial_protocol": vial_proto,
                    "flags": flags,
                    "unlocked": unlocked,
                },
                "matrix": {"rows": rows, "cols": cols},
                "layer_count": layer_count,
                "keymap": keymap,
                "encoders": encoders,
                "macros": {
                    "count": macro_count,
                    "buffer_size": macro_buf_size,
                    "used_bytes": macro_used_bytes,
                    "items": macros,
                },
                "dynamic_entries": {
                    "tap_dance": tap_dance_count,
                    "combo": combo_count,
                    "key_override": key_override_count,
                },
                "lighting": {
                    "protocol": definition.get("lighting", "vialrgb"),
                    "version": rgb_version,
                    "max_brightness": rgb_max_brightness,
                    "led_count": rgb_led_count,
                    "mode": rgb_mode,
                    "mode_name": VIALRGB_EFFECTS.get(rgb_mode, f"Effect #{rgb_mode}"),
                    "speed": rgb_speed,
                    "hsv": {"h": rgb_h, "s": rgb_s, "v": rgb_v},
                    "supported_effects": supported_effects,
                },
                "custom_keycodes": custom_keycodes,
                "definition": definition,
            }

    def set_key(self, layer: int, row: int, col: int, keycode: int) -> dict[str, Any]:
        with self._lock:
            kc = int(keycode) & 0xFFFF
            self._send_recv(struct.pack(">BBBBH", CMD_VIA_SET_KEYCODE, int(layer), int(row), int(col), kc))
            return {
                "ok": True,
                "layer": layer,
                "row": row,
                "col": col,
                "keycode": kc,
                "info": describe_keycode(kc, self._cached_meta.get("custom_keycodes")),
            }

    def set_encoder(self, layer: int, index: int, direction: int, keycode: int) -> dict[str, Any]:
        with self._lock:
            kc = int(keycode) & 0xFFFF
            self._send_recv(
                struct.pack(
                    ">BBBBBH",
                    CMD_VIA_VIAL_PREFIX,
                    CMD_VIAL_SET_ENCODER,
                    int(layer),
                    int(index),
                    int(direction),
                    kc,
                )
            )
            return {
                "ok": True,
                "layer": layer,
                "index": index,
                "direction": direction,
                "keycode": kc,
                "info": describe_keycode(kc, self._cached_meta.get("custom_keycodes")),
            }

    def set_macros(self, macro_items: list[list[dict[str, Any]]]) -> dict[str, Any]:
        with self._lock:
            macro_count = int(self._cached_meta.get("macro_count") or self._send_recv(bytes([CMD_VIA_MACRO_GET_COUNT]))[1])
            buf_size = int(
                self._cached_meta.get("macro_buf_size")
                or struct.unpack(">H", self._send_recv(bytes([CMD_VIA_MACRO_GET_BUFFER_SIZE]))[1:3])[0]
            )
            normalized = (macro_items + [[] for _ in range(macro_count)])[:macro_count]
            encoded = [encode_macro_v2(m) for m in normalized]
            blob = b"\x00".join(encoded) + b"\x00"
            if len(blob) > buf_size:
                raise ValueError(f"マクロ容量オーバー: {len(blob)} bytes > 上限 {buf_size} bytes")

            for offset in range(0, len(blob), BUFFER_FETCH_CHUNK):
                chunk = blob[offset : offset + BUFFER_FETCH_CHUNK]
                self._send_recv(struct.pack(">BHB", CMD_VIA_MACRO_SET_BUFFER, offset, len(chunk)) + chunk)

            return {"ok": True, "used_bytes": len(blob), "buffer_size": buf_size}

    def set_lighting(self, mode: int, speed: int, h: int, s: int, v: int, save: bool = False) -> dict[str, Any]:
        with self._lock:
            mode_i = int(mode) & 0xFFFF
            speed_i = max(0, min(255, int(speed)))
            h_i = max(0, min(255, int(h)))
            s_i = max(0, min(255, int(s)))
            v_i = max(0, min(255, int(v)))
            self._send_recv(
                struct.pack("<BBHBBBB", CMD_VIA_LIGHTING_SET_VALUE, VIALRGB_SET_MODE, mode_i, speed_i, h_i, s_i, v_i)
            )
            if save:
                self._send_recv(bytes([CMD_VIA_LIGHTING_SAVE]))
            return {
                "ok": True,
                "mode": mode_i,
                "mode_name": VIALRGB_EFFECTS.get(mode_i, f"Effect #{mode_i}"),
                "speed": speed_i,
                "hsv": {"h": h_i, "s": s_i, "v": v_i},
                "saved": save,
            }

    def save_lighting(self) -> dict[str, Any]:
        with self._lock:
            self._send_recv(bytes([CMD_VIA_LIGHTING_SAVE]))
            return {"ok": True}

    def get_matrix_state(self) -> list[list[int]]:
        """Poll hardware switch matrix state for real-time keypress visualization."""
        with self._lock:
            rows = int(self._cached_meta.get("rows", 3))
            cols = int(self._cached_meta.get("cols", 4))
            r = self._send_recv(bytes([CMD_VIA_GET_KEYBOARD_VALUE, VIA_SWITCH_MATRIX_STATE]))
            bytes_per_row = (cols + 7) // 8
            pressed: list[list[int]] = []
            for row in range(rows):
                row_bytes = r[2 + row * bytes_per_row : 2 + (row + 1) * bytes_per_row]
                val = int.from_bytes(row_bytes, "big")
                for col in range(cols):
                    if val & (1 << col):
                        pressed.append([row, col])
            return pressed

    def apply_profile(self, profile: dict[str, Any], apply_lighting: bool = True, save_lighting: bool = True) -> dict[str, Any]:
        """Batch-apply keymap, encoders, macros, and optionally lighting."""
        with self._lock:
            changes = 0
            keymap = profile.get("keymap")
            if isinstance(keymap, list):
                for l_idx, layer in enumerate(keymap):
                    for r_idx, row in enumerate(layer):
                        for c_idx, kc in enumerate(row):
                            # Skip unused matrix slot (1,3) on Mir T10+
                            if r_idx == 1 and c_idx == 3:
                                continue
                            self.set_key(l_idx, r_idx, c_idx, int(kc))
                            changes += 1

            encoders = profile.get("encoders")
            if isinstance(encoders, list):
                for l_idx, enc in enumerate(encoders):
                    if "ccw" in enc:
                        self.set_encoder(l_idx, 0, 0, int(enc["ccw"]))
                        changes += 1
                    if "cw" in enc:
                        self.set_encoder(l_idx, 0, 1, int(enc["cw"]))
                        changes += 1

            macros = profile.get("macros")
            if isinstance(macros, dict) and isinstance(macros.get("items"), list):
                self.set_macros(macros["items"])
            elif isinstance(macros, list):
                self.set_macros(macros)

            lighting = profile.get("lighting")
            if apply_lighting and isinstance(lighting, dict):
                hsv = lighting.get("hsv", {})
                self.set_lighting(
                    mode=lighting.get("mode", 2),
                    speed=lighting.get("speed", 128),
                    h=hsv.get("h", 190),
                    s=hsv.get("s", 255),
                    v=hsv.get("v", 120),
                    save=save_lighting,
                )

            return {"ok": True, "changes": changes}
