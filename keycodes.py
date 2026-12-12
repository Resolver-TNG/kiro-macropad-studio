# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Resolver-TNG
"""QMK / Vial Protocol v6 keycode tables and bidirectional codecs."""

from __future__ import annotations

from typing import Any

# Basic QMK keycodes (0x0000 - 0x00FF)
BASIC_KEYCODES: dict[int, tuple[str, str, str]] = {
    # code: (qmk_name, short_label, category)
    0x0000: ("KC_NO", "None", "special"),
    0x0001: ("KC_TRNS", "▽", "special"),
    # Letters
    0x0004: ("KC_A", "A", "basic"),
    0x0005: ("KC_B", "B", "basic"),
    0x0006: ("KC_C", "C", "basic"),
    0x0007: ("KC_D", "D", "basic"),
    0x0008: ("KC_E", "E", "basic"),
    0x0009: ("KC_F", "F", "basic"),
    0x000A: ("KC_G", "G", "basic"),
    0x000B: ("KC_H", "H", "basic"),
    0x000C: ("KC_I", "I", "basic"),
    0x000D: ("KC_J", "J", "basic"),
    0x000E: ("KC_K", "K", "basic"),
    0x000F: ("KC_L", "L", "basic"),
    0x0010: ("KC_M", "M", "basic"),
    0x0011: ("KC_N", "N", "basic"),
    0x0012: ("KC_O", "O", "basic"),
    0x0013: ("KC_P", "P", "basic"),
    0x0014: ("KC_Q", "Q", "basic"),
    0x0015: ("KC_R", "R", "basic"),
    0x0016: ("KC_S", "S", "basic"),
    0x0017: ("KC_T", "T", "basic"),
    0x0018: ("KC_U", "U", "basic"),
    0x0019: ("KC_V", "V", "basic"),
    0x001A: ("KC_W", "W", "basic"),
    0x001B: ("KC_X", "X", "basic"),
    0x001C: ("KC_Y", "Y", "basic"),
    0x001D: ("KC_Z", "Z", "basic"),
    # Numbers
    0x001E: ("KC_1", "1", "basic"),
    0x001F: ("KC_2", "2", "basic"),
    0x0020: ("KC_3", "3", "basic"),
    0x0021: ("KC_4", "4", "basic"),
    0x0022: ("KC_5", "5", "basic"),
    0x0023: ("KC_6", "6", "basic"),
    0x0024: ("KC_7", "7", "basic"),
    0x0025: ("KC_8", "8", "basic"),
    0x0026: ("KC_9", "9", "basic"),
    0x0027: ("KC_0", "0", "basic"),
    # Controls & punctuation
    0x0028: ("KC_ENT", "Enter", "basic"),
    0x0029: ("KC_ESC", "Esc", "basic"),
    0x002A: ("KC_BSPC", "Bksp", "basic"),
    0x002B: ("KC_TAB", "Tab", "basic"),
    0x002C: ("KC_SPC", "Space", "basic"),
    0x002D: ("KC_MINS", "-", "symbol"),
    0x002E: ("KC_EQL", "=", "symbol"),
    0x002F: ("KC_LBRC", "[", "symbol"),
    0x0030: ("KC_RBRC", "]", "symbol"),
    0x0031: ("KC_BSLS", "\\", "symbol"),
    0x0032: ("KC_NUHS", "#", "symbol"),
    0x0033: ("KC_SCLN", ";", "symbol"),
    0x0034: ("KC_QUOT", "'", "symbol"),
    0x0035: ("KC_GRV", "`", "symbol"),
    0x0036: ("KC_COMM", ",", "symbol"),
    0x0037: ("KC_DOT", ".", "symbol"),
    0x0038: ("KC_SLSH", "/", "symbol"),
    0x0039: ("KC_CAPS", "Caps", "basic"),
    # Function keys
    0x003A: ("KC_F1", "F1", "function"),
    0x003B: ("KC_F2", "F2", "function"),
    0x003C: ("KC_F3", "F3", "function"),
    0x003D: ("KC_F4", "F4", "function"),
    0x003E: ("KC_F5", "F5", "function"),
    0x003F: ("KC_F6", "F6", "function"),
    0x0040: ("KC_F7", "F7", "function"),
    0x0041: ("KC_F8", "F8", "function"),
    0x0042: ("KC_F9", "F9", "function"),
    0x0043: ("KC_F10", "F10", "function"),
    0x0044: ("KC_F11", "F11", "function"),
    0x0045: ("KC_F12", "F12", "function"),
    0x0046: ("KC_PSCR", "PrtSc", "nav"),
    0x0047: ("KC_SCRL", "ScrLk", "nav"),
    0x0048: ("KC_PAUS", "Pause", "nav"),
    0x0049: ("KC_INS", "Ins", "nav"),
    0x004A: ("KC_HOME", "Home", "nav"),
    0x004B: ("KC_PGUP", "PgUp", "nav"),
    0x004C: ("KC_DEL", "Del", "nav"),
    0x004D: ("KC_END", "End", "nav"),
    0x004E: ("KC_PGDN", "PgDn", "nav"),
    0x004F: ("KC_RGHT", "→", "nav"),
    0x0050: ("KC_LEFT", "←", "nav"),
    0x0051: ("KC_DOWN", "↓", "nav"),
    0x0052: ("KC_UP", "↑", "nav"),
    # Numpad
    0x0053: ("KC_NUM", "NumLk", "numpad"),
    0x0054: ("KC_PSLS", "Num /", "numpad"),
    0x0055: ("KC_PAST", "Num *", "numpad"),
    0x0056: ("KC_PMNS", "Num -", "numpad"),
    0x0057: ("KC_PPLS", "Num +", "numpad"),
    0x0058: ("KC_PENT", "Num Ent", "numpad"),
    0x0059: ("KC_P1", "Num 1", "numpad"),
    0x005A: ("KC_P2", "Num 2", "numpad"),
    0x005B: ("KC_P3", "Num 3", "numpad"),
    0x005C: ("KC_P4", "Num 4", "numpad"),
    0x005D: ("KC_P5", "Num 5", "numpad"),
    0x005E: ("KC_P6", "Num 6", "numpad"),
    0x005F: ("KC_P7", "Num 7", "numpad"),
    0x0060: ("KC_P8", "Num 8", "numpad"),
    0x0061: ("KC_P9", "Num 9", "numpad"),
    0x0062: ("KC_P0", "Num 0", "numpad"),
    0x0063: ("KC_PDOT", "Num .", "numpad"),
    0x0064: ("KC_NUBS", "\\|", "symbol"),
    0x0065: ("KC_APP", "Menu", "nav"),
    0x0068: ("KC_F13", "F13", "function"),
    0x0069: ("KC_F14", "F14", "function"),
    0x006A: ("KC_F15", "F15", "function"),
    0x006B: ("KC_F16", "F16", "function"),
    0x006C: ("KC_F17", "F17", "function"),
    0x006D: ("KC_F18", "F18", "function"),
    0x006E: ("KC_F19", "F19", "function"),
    0x006F: ("KC_F20", "F20", "function"),
    0x0070: ("KC_F21", "F21", "function"),
    0x0071: ("KC_F22", "F22", "function"),
    0x0072: ("KC_F23", "F23", "function"),
    0x0073: ("KC_F24", "F24", "function"),
    # JIS / International
    0x0087: ("KC_INT1", "ろ \\_", "jis"),
    0x0088: ("KC_INT2", "かな", "jis"),
    0x0089: ("KC_INT3", "￥|", "jis"),
    0x008A: ("KC_INT4", "変換", "jis"),
    0x008B: ("KC_INT5", "無変換", "jis"),
    0x0090: ("KC_LNG1", "かな/英", "jis"),
    0x0091: ("KC_LNG2", "英数", "jis"),
    # System & Media (QMK v0.20+ / Vial Protocol v6)
    0x00A5: ("KC_PWR", "Power", "media"),
    0x00A6: ("KC_SLEP", "Sleep", "media"),
    0x00A7: ("KC_WAKE", "Wake", "media"),
    0x00A8: ("KC_MUTE", "Mute", "media"),
    0x00A9: ("KC_VOLU", "Vol +", "media"),
    0x00AA: ("KC_VOLD", "Vol -", "media"),
    0x00AB: ("KC_MNXT", "Next", "media"),
    0x00AC: ("KC_MPRV", "Prev", "media"),
    0x00AD: ("KC_MSTP", "Stop", "media"),
    0x00AE: ("KC_MPLY", "Play/Pause", "media"),
    0x00AF: ("KC_MSEL", "Media", "media"),
    0x00B0: ("KC_EJCT", "Eject", "media"),
    0x00B1: ("KC_MAIL", "Mail", "media"),
    0x00B2: ("KC_CALC", "Calc", "media"),
    0x00B3: ("KC_MYCM", "MyPC", "media"),
    0x00B4: ("KC_WSCH", "Search", "media"),
    0x00B5: ("KC_WHOM", "WebHome", "media"),
    0x00B6: ("KC_WBAK", "Back", "media"),
    0x00B7: ("KC_WFWD", "Forward", "media"),
    0x00B8: ("KC_WSTP", "WebStop", "media"),
    0x00B9: ("KC_WREF", "Refresh", "media"),
    0x00BA: ("KC_WFAV", "Fav", "media"),
    0x00BB: ("KC_MFFD", "FFwd", "media"),
    0x00BC: ("KC_MRWD", "Rewind", "media"),
    0x00BD: ("KC_BRIU", "Bright+", "media"),
    0x00BE: ("KC_BRID", "Bright-", "media"),
    # Mouse keys (QMK v0.20+ / Vial v6)
    0x00CD: ("KC_MS_U", "Mouse ↑", "mouse"),
    0x00CE: ("KC_MS_D", "Mouse ↓", "mouse"),
    0x00CF: ("KC_MS_L", "Mouse ←", "mouse"),
    0x00D0: ("KC_MS_R", "Mouse →", "mouse"),
    0x00D1: ("KC_BTN1", "Click L", "mouse"),
    0x00D2: ("KC_BTN2", "Click R", "mouse"),
    0x00D3: ("KC_BTN3", "Click M", "mouse"),
    0x00D4: ("KC_BTN4", "Mouse 4", "mouse"),
    0x00D5: ("KC_BTN5", "Mouse 5", "mouse"),
    0x00D9: ("KC_WH_U", "Wheel ↑", "mouse"),
    0x00DA: ("KC_WH_D", "Wheel ↓", "mouse"),
    0x00DB: ("KC_WH_L", "Wheel ←", "mouse"),
    0x00DC: ("KC_WH_R", "Wheel →", "mouse"),
    # Modifiers
    0x00E0: ("KC_LCTL", "LCtrl", "modifier"),
    0x00E1: ("KC_LSFT", "LShift", "modifier"),
    0x00E2: ("KC_LALT", "LAlt", "modifier"),
    0x00E3: ("KC_LGUI", "LWin", "modifier"),
    0x00E4: ("KC_RCTL", "RCtrl", "modifier"),
    0x00E5: ("KC_RSFT", "RShift", "modifier"),
    0x00E6: ("KC_RALT", "RAlt", "modifier"),
    0x00E7: ("KC_RGUI", "RWin", "modifier"),
}

NAME_TO_BASIC: dict[str, int] = {v[0]: k for k, v in BASIC_KEYCODES.items()}

# Vial Protocol v6 Quantum Ranges
QK_MODS_MIN = 0x0100
QK_MODS_MAX = 0x1FFF
QK_MOD_TAP_MIN = 0x2000
QK_MOD_TAP_MAX = 0x3FFF
QK_LAYER_TAP_MIN = 0x4000
QK_LAYER_TAP_MAX = 0x4FFF
QK_TO = 0x5200
QK_MOMENTARY = 0x5220
QK_DEF_LAYER = 0x5240
QK_TOGGLE_LAYER = 0x5260
QK_ONE_SHOT_LAYER = 0x5280
QK_ONE_SHOT_MOD = 0x52A0
QK_LAYER_TAP_TOGGLE = 0x52C0
QK_TAP_DANCE = 0x5700
QK_MACRO = 0x7700
QK_KB = 0x7E00

# RGB Matrix / VialRGB control keycodes (QMK v0.20+ / Vial v6)
RGB_KEYCODES: dict[int, tuple[str, str]] = {
    0x7820: ("RGB_TOG", "RGB On/Off"),
    0x7821: ("RGB_MOD", "RGB Mode+"),
    0x7822: ("RGB_RMOD", "RGB Mode-"),
    0x7823: ("RGB_HUI", "Hue +"),
    0x7824: ("RGB_HUD", "Hue -"),
    0x7825: ("RGB_SAI", "Sat +"),
    0x7826: ("RGB_SAD", "Sat -"),
    0x7827: ("RGB_VAI", "Val +"),
    0x7828: ("RGB_VAD", "Val -"),
    0x7829: ("RGB_SPI", "Speed +"),
    0x782A: ("RGB_SPD", "Speed -"),
}

VIALRGB_EFFECTS: dict[int, str] = {
    0: "Off (Disable)",
    1: "Direct Control",
    2: "Solid Color",
    3: "Alphas Mods",
    4: "Gradient Up Down",
    5: "Gradient Left Right",
    6: "Breathing",
    7: "Band Sat",
    8: "Band Val",
    9: "Band Pinwheel Sat",
    10: "Band Pinwheel Val",
    11: "Band Spiral Sat",
    12: "Band Spiral Val",
    13: "Cycle All",
    14: "Cycle Left Right",
    15: "Cycle Up Down",
    16: "Rainbow Moving Chevron",
    17: "Cycle Out In",
    18: "Cycle Out In Dual",
    19: "Cycle Pinwheel",
    20: "Cycle Spiral",
    21: "Dual Beacon",
    22: "Rainbow Beacon",
    23: "Rainbow Pinwheels",
    24: "Raindrops",
    25: "Jellybean Raindrops",
    26: "Hue Breathing",
    27: "Hue Pendulum",
    28: "Hue Wave",
    29: "Typing Heatmap",
    30: "Digital Rain",
    31: "Solid Reactive Simple",
    32: "Solid Reactive",
    33: "Solid Reactive Wide",
    34: "Solid Reactive Multiwide",
    35: "Solid Reactive Cross",
    36: "Solid Reactive Multicross",
    37: "Solid Reactive Nexus",
    38: "Solid Reactive Multinexus",
    39: "Splash",
    40: "Multisplash",
    41: "Solid Splash",
    42: "Solid Multisplash",
    43: "Pixel Rain",
    44: "Pixel Fractal",
}


def _mod_bits_to_parts(mod_bits: int) -> list[str]:
    right = bool(mod_bits & 0x10)
    prefix = "R" if right else ""
    parts: list[str] = []
    if mod_bits & 0x01:
        parts.append(f"{prefix}Ctrl")
    if mod_bits & 0x02:
        parts.append(f"{prefix}Shift")
    if mod_bits & 0x04:
        parts.append(f"{prefix}Alt")
    if mod_bits & 0x08:
        parts.append(f"{prefix}Win")
    return parts


def describe_keycode(code: int, custom_keycodes: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Return human-readable label, QMK code name, category, and hex representation."""
    code &= 0xFFFF
    if code in BASIC_KEYCODES:
        qmk, label, cat = BASIC_KEYCODES[code]
        return {"code": code, "hex": f"0x{code:04X}", "qmk": qmk, "label": label, "category": cat}

    if code in RGB_KEYCODES:
        qmk, label = RGB_KEYCODES[code]
        return {"code": code, "hex": f"0x{code:04X}", "qmk": qmk, "label": label, "category": "lighting"}

    # Modified keycode (e.g. LCTL(KC_C), C_S(KC_P), HYPR(KC_A))
    if QK_MODS_MIN <= code <= QK_MODS_MAX:
        mod_bits = (code >> 8) & 0x1F
        base_kc = code & 0xFF
        base_info = BASIC_KEYCODES.get(base_kc)
        base_label = base_info[1] if base_info else f"0x{base_kc:02X}"
        base_qmk = base_info[0] if base_info else f"0x{base_kc:02X}"
        mod_parts = _mod_bits_to_parts(mod_bits)
        label = "+".join(mod_parts + [base_label])
        return {
            "code": code,
            "hex": f"0x{code:04X}",
            "qmk": f"MOD(0x{mod_bits:02X},{base_qmk})",
            "label": label,
            "category": "shortcut",
            "mod_bits": mod_bits,
            "base_code": base_kc,
        }

    # Layer operations
    if QK_TO <= code < QK_TO + 32:
        layer = code - QK_TO
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"TO({layer})", "label": f"TO({layer})", "category": "layer"}
    if QK_MOMENTARY <= code < QK_MOMENTARY + 32:
        layer = code - QK_MOMENTARY
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"MO({layer})", "label": f"MO({layer})", "category": "layer"}
    if QK_DEF_LAYER <= code < QK_DEF_LAYER + 32:
        layer = code - QK_DEF_LAYER
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"DF({layer})", "label": f"DF({layer})", "category": "layer"}
    if QK_TOGGLE_LAYER <= code < QK_TOGGLE_LAYER + 32:
        layer = code - QK_TOGGLE_LAYER
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"TG({layer})", "label": f"TG({layer})", "category": "layer"}
    if QK_ONE_SHOT_LAYER <= code < QK_ONE_SHOT_LAYER + 32:
        layer = code - QK_ONE_SHOT_LAYER
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"OSL({layer})", "label": f"OSL({layer})", "category": "layer"}
    if QK_LAYER_TAP_TOGGLE <= code < QK_LAYER_TAP_TOGGLE + 32:
        layer = code - QK_LAYER_TAP_TOGGLE
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"TT({layer})", "label": f"TT({layer})", "category": "layer"}

    # Layer-Tap LT(layer, kc)
    if QK_LAYER_TAP_MIN <= code <= QK_LAYER_TAP_MAX:
        layer = (code >> 8) & 0x0F
        base_kc = code & 0xFF
        base_label = BASIC_KEYCODES.get(base_kc, ("", f"0x{base_kc:02X}", ""))[1]
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"LT({layer},{base_label})", "label": f"L{layer}/{base_label}", "category": "layer"}

    # Tap Dance
    if QK_TAP_DANCE <= code < QK_TAP_DANCE + 256:
        idx = code - QK_TAP_DANCE
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"TD({idx})", "label": f"TD({idx})", "category": "tapdance"}

    # Dynamic Macro (Vial Protocol v6)
    if QK_MACRO <= code < QK_MACRO + 128:
        idx = code - QK_MACRO
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"M{idx}", "label": f"Macro M{idx}", "category": "macro"}

    # Keyboard Custom Keycodes (QK_KB_0 ..)
    if QK_KB <= code < QK_KB + 64:
        idx = code - QK_KB
        if custom_keycodes and idx < len(custom_keycodes):
            ck = custom_keycodes[idx]
            short = ck.get("shortName", ck.get("name", f"KB{idx}")).replace("\n", " ").strip()
            return {
                "code": code,
                "hex": f"0x{code:04X}",
                "qmk": ck.get("name", f"QK_KB_{idx}"),
                "label": short,
                "title": ck.get("title", ""),
                "category": "custom",
            }
        return {"code": code, "hex": f"0x{code:04X}", "qmk": f"QK_KB_{idx}", "label": f"Custom {idx}", "category": "custom"}

    return {"code": code, "hex": f"0x{code:04X}", "qmk": f"0x{code:04X}", "label": f"0x{code:04X}", "category": "other"}


def build_shortcut_keycode(base_code: int, ctrl: bool = False, shift: bool = False, alt: bool = False, gui: bool = False, right: bool = False) -> int:
    """Compose a QMK single-key shortcut keycode (e.g., Ctrl+Shift+P -> 0x0313)."""
    mod = 0
    if ctrl:
        mod |= 0x01
    if shift:
        mod |= 0x02
    if alt:
        mod |= 0x04
    if gui:
        mod |= 0x08
    if right and mod:
        mod |= 0x10
    return ((mod & 0x1F) << 8) | (base_code & 0xFF)


def get_keycode_catalog(layer_count: int = 4, macro_count: int = 30, tap_dance_count: int = 32, custom_keycodes: list[dict[str, Any]] | None = None) -> dict[str, list[dict[str, Any]]]:
    """Build categorized keycode catalog for the UI picker."""
    catalog: dict[str, list[dict[str, Any]]] = {
        "shortcuts": [
            {"code": build_shortcut_keycode(0x0006, ctrl=True), "label": "Ctrl+C", "desc": "Copy"},
            {"code": build_shortcut_keycode(0x0019, ctrl=True), "label": "Ctrl+V", "desc": "Paste"},
            {"code": build_shortcut_keycode(0x001B, ctrl=True), "label": "Ctrl+X", "desc": "Cut"},
            {"code": build_shortcut_keycode(0x001D, ctrl=True), "label": "Ctrl+Z", "desc": "Undo"},
            {"code": build_shortcut_keycode(0x001C, ctrl=True), "label": "Ctrl+Y", "desc": "Redo"},
            {"code": build_shortcut_keycode(0x0016, ctrl=True), "label": "Ctrl+S", "desc": "Save"},
            {"code": build_shortcut_keycode(0x0004, ctrl=True), "label": "Ctrl+A", "desc": "Select All"},
            {"code": build_shortcut_keycode(0x0009, ctrl=True), "label": "Ctrl+F", "desc": "Find"},
            {"code": build_shortcut_keycode(0x0013, ctrl=True, shift=True), "label": "Ctrl+Shift+P", "desc": "Command Palette"},
            {"code": build_shortcut_keycode(0x000F, ctrl=True), "label": "Ctrl+L", "desc": "AI Chat / Focus"},
            {"code": build_shortcut_keycode(0x000C, ctrl=True), "label": "Ctrl+I", "desc": "Inline AI / Edit"},
            {"code": build_shortcut_keycode(0x0035, ctrl=True), "label": "Ctrl+`", "desc": "Toggle Terminal"},
            {"code": build_shortcut_keycode(0x0005, ctrl=True), "label": "Ctrl+B", "desc": "Toggle Sidebar"},
            {"code": build_shortcut_keycode(0x001A, ctrl=True), "label": "Ctrl+W", "desc": "Close Tab"},
            {"code": build_shortcut_keycode(0x0017, ctrl=True), "label": "Ctrl+T", "desc": "New Tab"},
            {"code": build_shortcut_keycode(0x0017, ctrl=True, shift=True), "label": "Ctrl+Shift+T", "desc": "Reopen Tab"},
            {"code": build_shortcut_keycode(0x002B, alt=True), "label": "Alt+Tab", "desc": "Switch Window"},
            {"code": build_shortcut_keycode(0x0016, gui=True, shift=True), "label": "Win+Shift+S", "desc": "Screenshot"},
            {"code": build_shortcut_keycode(0x0019, gui=True), "label": "Win+V", "desc": "Clipboard History"},
            {"code": build_shortcut_keycode(0x000F, gui=True), "label": "Win+L", "desc": "Lock PC"},
        ],
        "basic": [],
        "function": [],
        "nav": [],
        "modifier": [],
        "symbol": [],
        "jis": [],
        "media": [],
        "mouse": [],
        "layer": [],
        "macro": [],
        "lighting": [],
        "tapdance": [],
        "custom": [],
        "special": [],
    }

    for code, (qmk, label, cat) in BASIC_KEYCODES.items():
        if cat in catalog:
            catalog[cat].append({"code": code, "qmk": qmk, "label": label})

    for code, (qmk, label) in RGB_KEYCODES.items():
        catalog["lighting"].append({"code": code, "qmk": qmk, "label": label})

    for l in range(layer_count):
        catalog["layer"].append({"code": QK_MOMENTARY + l, "qmk": f"MO({l})", "label": f"MO({l})", "desc": f"押している間 Layer {l}"})
        catalog["layer"].append({"code": QK_TOGGLE_LAYER + l, "qmk": f"TG({l})", "label": f"TG({l})", "desc": f"Layer {l} トグル"})
        catalog["layer"].append({"code": QK_TO + l, "qmk": f"TO({l})", "label": f"TO({l})", "desc": f"Layer {l} へ切替"})
        catalog["layer"].append({"code": QK_ONE_SHOT_LAYER + l, "qmk": f"OSL({l})", "label": f"OSL({l})", "desc": f"1回だけ Layer {l}"})

    for m in range(macro_count):
        catalog["macro"].append({"code": QK_MACRO + m, "qmk": f"M{m}", "label": f"M{m}", "desc": f"Macro Slot {m}"})

    for td in range(min(tap_dance_count, 16)):
        catalog["tapdance"].append({"code": QK_TAP_DANCE + td, "qmk": f"TD({td})", "label": f"TD({td})", "desc": f"Tap Dance {td}"})

    if custom_keycodes:
        for idx, ck in enumerate(custom_keycodes):
            short = ck.get("shortName", ck.get("name", f"KB{idx}")).replace("\n", " ").strip()
            catalog["custom"].append({
                "code": QK_KB + idx,
                "qmk": ck.get("name", f"QK_KB_{idx}"),
                "label": short,
                "desc": ck.get("title", ""),
            })

    return catalog
