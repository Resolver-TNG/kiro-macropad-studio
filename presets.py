# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Resolver-TNG
"""Built-in KIRO Macropad presets (4 layers x 3x4 matrix + encoder + VialRGB)."""

from __future__ import annotations

from typing import Any

from keycodes import QK_MOMENTARY, build_shortcut_keycode

TRNS = 0x0001
NO = 0x0000


def _blank_layer(fill: int = TRNS) -> list[list[int]]:
    return [[fill, fill, fill, fill], [fill, fill, fill, NO], [fill, fill, fill, fill]]


BUILT_IN_PRESETS: list[dict[str, Any]] = [
    {
        "id": "kiro_ide",
        "name": "KIRO Dev & IDE",
        "badge": "RECOMMENDED",
        "description": "Kiro / VS Code 開発向け。上段にAI・コマンドパレット、中下段に編集＆ターミナル、右下キー長押し(MO1)でメディア＆ズーム操作。",
        "keymap": [
            # Layer 0: Main Dev
            [
                [
                    build_shortcut_keycode(0x0013, ctrl=True, shift=True),  # Ctrl+Shift+P
                    build_shortcut_keycode(0x000F, ctrl=True),              # Ctrl+L (AI Chat)
                    build_shortcut_keycode(0x000C, ctrl=True),              # Ctrl+I (Inline AI)
                    0x00A8,                                                 # Knob Push: Mute
                ],
                [
                    build_shortcut_keycode(0x0006, ctrl=True),              # Ctrl+C
                    build_shortcut_keycode(0x0019, ctrl=True),              # Ctrl+V
                    build_shortcut_keycode(0x0016, ctrl=True),              # Ctrl+S
                    NO,
                ],
                [
                    build_shortcut_keycode(0x001D, ctrl=True),              # Ctrl+Z
                    build_shortcut_keycode(0x001C, ctrl=True),              # Ctrl+Y
                    build_shortcut_keycode(0x0035, ctrl=True),              # Ctrl+` (Terminal)
                    QK_MOMENTARY + 1,                                       # Black Key: MO(1)
                ],
            ],
            # Layer 1: Secondary (hold black key)
            [
                [
                    build_shortcut_keycode(0x0016, gui=True, shift=True),   # Win+Shift+S
                    build_shortcut_keycode(0x0019, gui=True),               # Win+V
                    build_shortcut_keycode(0x0005, ctrl=True),              # Ctrl+B (Sidebar)
                    0x00AE,                                                 # Knob Push: Play/Pause
                ],
                [
                    build_shortcut_keycode(0x001B, ctrl=True),              # Ctrl+X
                    build_shortcut_keycode(0x0004, ctrl=True),              # Ctrl+A
                    build_shortcut_keycode(0x0009, ctrl=True),              # Ctrl+F
                    NO,
                ],
                [
                    0x00AC,                                                 # Prev Track
                    0x00AE,                                                 # Play/Pause
                    0x00AB,                                                 # Next Track
                    TRNS,
                ],
            ],
            _blank_layer(),
            _blank_layer(),
        ],
        "encoders": [
            {"ccw": 0x00AA, "cw": 0x00A9},  # Vol- / Vol+
            {
                "ccw": build_shortcut_keycode(0x002D, ctrl=True),  # Ctrl+- (Zoom Out)
                "cw": build_shortcut_keycode(0x002E, ctrl=True),   # Ctrl+= (Zoom In)
            },
            {"ccw": TRNS, "cw": TRNS},
            {"ccw": TRNS, "cw": TRNS},
        ],
        "lighting": {
            "mode": 32,  # Solid Reactive
            "speed": 96,
            "hsv": {"h": 192, "s": 240, "v": 150},  # KIRO Purple
        },
    },
    {
        "id": "windows_prod",
        "name": "Windows Productivity",
        "badge": "MANUAL+",
        "description": "同梱説明書の基本ショートカット（Copy/Paste/Cut/Undo/Redo/Save/Select All）を1キー直接入力化＋スクショ・クリップボード。",
        "keymap": [
            [
                [
                    build_shortcut_keycode(0x0006, ctrl=True),              # Copy
                    build_shortcut_keycode(0x0019, ctrl=True),              # Paste
                    build_shortcut_keycode(0x001B, ctrl=True),              # Cut
                    0x00A8,                                                 # Mute
                ],
                [
                    build_shortcut_keycode(0x001D, ctrl=True),              # Undo
                    build_shortcut_keycode(0x001C, ctrl=True),              # Redo
                    build_shortcut_keycode(0x0016, ctrl=True),              # Save
                    NO,
                ],
                [
                    build_shortcut_keycode(0x0004, ctrl=True),              # Select All
                    build_shortcut_keycode(0x0016, gui=True, shift=True),   # Win+Shift+S
                    build_shortcut_keycode(0x0019, gui=True),               # Win+V
                    0x0028,                                                 # Enter
                ],
            ],
            _blank_layer(),
            _blank_layer(),
            _blank_layer(),
        ],
        "encoders": [
            {"ccw": 0x00AA, "cw": 0x00A9},
            {"ccw": TRNS, "cw": TRNS},
            {"ccw": TRNS, "cw": TRNS},
            {"ccw": TRNS, "cw": TRNS},
        ],
        "lighting": {
            "mode": 2,  # Solid Color
            "speed": 80,
            "hsv": {"h": 198, "s": 220, "v": 130},
        },
    },
    {
        "id": "media_browser",
        "name": "Media & Browser",
        "badge": "DAILY",
        "description": "ブラウザのタブ移動・戻る/進む・更新と、メディア再生コントロールに特化した片手操作レイアウト。",
        "keymap": [
            [
                [
                    0x00B6,                                                 # Web Back
                    0x00B9,                                                 # Web Refresh
                    0x00B7,                                                 # Web Forward
                    0x00A8,                                                 # Mute
                ],
                [
                    build_shortcut_keycode(0x0017, ctrl=True),              # Ctrl+T
                    build_shortcut_keycode(0x0017, ctrl=True, shift=True),  # Ctrl+Shift+T
                    build_shortcut_keycode(0x001A, ctrl=True),              # Ctrl+W
                    NO,
                ],
                [
                    0x00AC,                                                 # Prev
                    0x00AE,                                                 # Play/Pause
                    0x00AB,                                                 # Next
                    QK_MOMENTARY + 1,                                       # MO(1)
                ],
            ],
            [
                [
                    build_shortcut_keycode(0x002B, ctrl=True, shift=True),  # Ctrl+Shift+Tab
                    0x004B,                                                 # PgUp
                    build_shortcut_keycode(0x002B, ctrl=True),              # Ctrl+Tab
                    0x0029,                                                 # Esc
                ],
                [0x0050, 0x0051, 0x004F, NO],                               # Left / Down / Right
                [0x004A, 0x004E, 0x004D, TRNS],                             # Home / PgDn / End
            ],
            _blank_layer(),
            _blank_layer(),
        ],
        "encoders": [
            {"ccw": 0x00AA, "cw": 0x00A9},
            {"ccw": 0x00D9, "cw": 0x00DA},  # Wheel Up / Down
            {"ccw": TRNS, "cw": TRNS},
            {"ccw": TRNS, "cw": TRNS},
        ],
        "lighting": {
            "mode": 6,  # Breathing
            "speed": 70,
            "hsv": {"h": 212, "s": 210, "v": 140},  # Lavender Pink
        },
    },
    {
        "id": "factory_default",
        "name": "Factory Default (T10+)",
        "badge": "STOCK",
        "description": "実機出荷時の初期マップ（a/b/c/d + 音量ノブ + 緑の Solid Reactive ライティング）。",
        "keymap": [
            [
                [0x0004, 0x0005, 0x0006, 0x0007],
                [0x0004, 0x0005, 0x0006, 0x0000],
                [0x0004, 0x0005, 0x0006, 0x0007],
            ],
            _blank_layer(),
            _blank_layer(),
            _blank_layer(),
        ],
        "encoders": [
            {"ccw": 0x00AA, "cw": 0x00A9},
            {"ccw": TRNS, "cw": TRNS},
            {"ccw": TRNS, "cw": TRNS},
            {"ccw": TRNS, "cw": TRNS},
        ],
        "lighting": {
            "mode": 32,  # Solid Reactive
            "speed": 80,
            "hsv": {"h": 50, "s": 255, "v": 80},  # Original Green
        },
    },
]
