# KIRO Macropad Studio (Unofficial)

**Kiro 10-Key Macropad（ハードウェア識別名: `Mir T10+` / Vial Protocol v6 対応）** 向けの、非公式ローカルキーマッピング＆VialRGB 設定ツールです。

> **Disclaimer / 免責事項**
> This is an **unofficial, community-built** configurator for the Kiro 10-Key Macropad (`Mir T10+`).
> It is **not affiliated with, endorsed by, or sponsored by Amazon Web Services, Inc. or Kiro**.
> 本ツールは有志による非公式ツールであり、Amazon Web Services, Inc. および Kiro 公式とは一切関係ありません。実機への書き込みは自己責任にてご利用ください（初回接続時に工場出荷状態の自動バックアップが作成されます）。

---

## 主な特徴

- **ゼロ依存（Python 標準ライブラリのみ）**: Windows 純正 `hid.dll` / `setupapi.dll`（`ctypes`）で Vial Raw HID（UsagePage `0xFF60` / Usage `0x0061`）へ直接通信します。`pip install` や `npm install` は不要です。
- **実機レイアウト準拠 UI**: 左 3×3 キーキャップ、右上ロータリーエンコーダー（CCW / CW / Push）、右下ブラックキー、実機の VialRGB カラーと連動するアンダーグローを再現。
- **1キーショートカット書込 & 直接キャプチャ**: マクロ枠を消費せず、QMK 修飾キーコード（`Ctrl+Shift+P`、`Win+Shift+S` など）を 1キーへ直接割り当て可能。PC キーボードからの直接キーキャプチャにも対応。
- **Macro Studio（M0–M29 / 最大 3,303 bytes）**: `Down / Tap / Up / Text / Delay(ms)` ブロックの組み立て・並び替え・テンプレート生成。
- **VialRGB Studio**: 実機対応の 42 エフェクト切替、HSV / カラーピッカー即時反映、EEPROM 永続保存。
- **プリセット & 自動バックアップ**: 初回接続時に実機の初期設定を `backups/factory_backup_<UID>.json` へ自動退避。いつでもワンクリック復元可能。
- **Live Matrix Tester**: 実機のスイッチマトリクスをポーリングし、押下中のキーを UI 上でリアルタイム表示。

---

## 動作環境・対応デバイス

- **OS**: Windows 10 / 11（Win32 HID API 使用）
- **ランタイム**: Python 3.10 以上（標準ライブラリのみ）
- **確認済みデバイス**: `Mir T10+`（`VID: 0xFCAA`, `PID: 0x0111`, VIA v9 / Vial v6, 3×4 マトリクス + エンコーダー 1基 + VialRGB 10 LED）
  - 他の Vial Protocol v6 デバイスも Raw HID 経由で検出可能ですが、UI キャンバスは 10-Key + 1 Encoder 構成向けです。

---

## クイックスタート

1. Kiro 10-Key Macropad を USB で PC に接続します。
2. 公式 Vial（ブラウザ版・デスクトップ版）が実機を開いている場合は閉じます（Raw HID の排他競合防止）。
3. 以下のいずれかで起動します：
   - `start.bat` をダブルクリック
   - PowerShell で実行:
     ```powershell
     .\start.ps1
     ```
   - 直接起動:
     ```powershell
     python server.py --open
     ```
4. ブラウザで `http://127.0.0.1:4190` が開き、自動接続されます。

---

## セキュリティ設計

USB HID マクロパッドは任意のキー入力・マクロを書き込めるデバイスであるため、ローカルサーバーは以下の防御を標準実装しています。

- **ループバック固定バインド**: `127.0.0.1` のみにバインドし、LAN や外部ネットワークへは一切公開しません。
- **DNS Rebinding 対策**: 全リクエストで `Host` ヘッダを `127.0.0.1:<port>` / `localhost:<port>` に厳格限定。
- **CSRF 対策**: 全書き込み `POST` API に対し、`Origin` / `Sec-Fetch-Site` 検証、`Content-Type: application/json` 強制、および起動ごとにランダム生成するセッショントークン（`X-Session-Token`）を検証。
- **セキュリティヘッダ**: `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` を付与。
- **バックアップ保護**: `backups/*.json` および `profiles/*.json` は `.gitignore` で除外され、実機固有 UID やカスタムマクロの誤コミットを防止します。

---

## クレジット・ライセンス

- 本ツールは **QMK Firmware / VIA / Vial Protocol v6** 仕様に準拠して独立実装しています。
  - [QMK Firmware](https://qmk.fm/)
  - [Vial](https://get.vial.today/)
- ライセンス: **GNU General Public License v2.0 or later (`GPL-2.0-or-later`)** — 詳細は [LICENSE](LICENSE) を参照してください。

---

## ライセンス告知 / License notice

Copyright (C) 2026 Resolver-TNG

このプログラムはフリーソフトウェアです。Free Software Foundation が公表した **GNU General Public License のバージョン 2、または(お好みで)それ以降のいずれかのバージョン** の条項に従って、再配布および/または改変することができます。

このプログラムは有用であることを願って配布されていますが、**いかなる保証もありません**。商品性や特定目的への適合性についての黙示の保証も含みません。詳細は GNU General Public License を参照してください。

This program is free software; you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation; either version 2 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with this program (see [LICENSE](LICENSE)); if not, see <https://www.gnu.org/licenses/>.
