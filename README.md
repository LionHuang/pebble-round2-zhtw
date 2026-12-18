# Pebble Round 2｜更好的繁體中文語言包

為台灣使用者製作的社群語言包。系統介面採台灣繁體中文，通知支援**繁體中文、簡體中文和日文**，依手機傳來的文字顯示。字級和留白針對 Round 2 的圓形螢幕調整。繁中與日文通知已在 Round 2 實機驗證，簡中已核對字庫覆蓋。文字大小與睡眠畫面已在 Gabbro 模擬器驗證。

**[下載 v16 安裝檔](https://github.com/LionHuang/pebble-round2-zhtw/releases/download/v16/pebble_round2_zhtw_v16_noto.pbl)**

[獅子說書實測文章](https://www.liontalks.tw/featured/pebble-round-2-better-zh-tw-fonts/) · [Lion 的 Threads](https://www.threads.com/@lionhuang)

| 預設字級 | 文字大小選項 | 睡眠統計 |
| --- | --- | --- |
| ![繁中顯示設定](preview/text-size.png) | ![較小、預設和較大](preview/text-options.png) | ![睡眠摘要](preview/sleep-summary.png) |

以上畫面來自模擬器。[實機照片與更多示意圖](preview/README.md)

## 安裝

1. 先在手機的 Pebble App 配對 Pebble Round 2。
2. 用手機下載上方的 `.pbl` 檔。在下載清單或檔案 App 開啟，並選擇用 Pebble App 開啟或分享給 Pebble App。
3. 等待語言包傳送完成。若介面沒有自動切換，請在手錶的「設定 → 顯示 → 語言」選擇「繁體中文 (台灣)」。
4. 建議從「設定 → 顯示 → 文字大小」的「預設」開始。要切回英文，在語言選單選擇 English。

自訂語言包的安裝流程見 [Pebble 官方說明](https://developer.repebble.com/blog/2026/10/07/Take-PebbleOS-To-The-World/)。

## v16 變更

- 用 Noto Sans CJK TC Regular 2.004 的原始字型重建，保留 v15 的字級和字元範圍。每種字型有 10,374 個字元項目，包含缺字時使用的替代符號。
- 保留睡眠畫面時間單位修正。同時更新了部分舊版相容字串的台灣繁中譯法。
- 安裝檔為 2,340,114 bytes。SHA-256 為 `602752513e6fd3bd4cda8a27b495fba14b3594ffbbadd8f487183a0cb5f95917`。

若遇到問題，回報手錶型號、韌體版本、手機作業系統和出現問題的選單，附上處理過個人資訊的截圖。

## 重建與授權

使用 Python 3.11、GNU gettext `msgfmt` 和 [Noto Sans CJK TC Regular 2.004](https://github.com/notofonts/noto-cjk/blob/Sans2.004/Sans/OTF/TraditionalChinese/NotoSansCJKtc-Regular.otf)。

```powershell
python -m pip install -r requirements.txt
python build.py --font NotoSansCJKtc-Regular.otf
```

若 `msgfmt` 不在 PATH，可用 `--msgfmt` 指定執行檔。程式會產出 `.pbl` 和同名的 JSON 驗證報告。

- 介面譯文源自 [Core Devices PebbleOS translations](https://github.com/coredevices/pebbleos-translations)，包含台灣用語、相容字串及睡眠顯示修訂。打包工具源自 [PebbleOS](https://github.com/coredevices/PebbleOS)。見 [Apache License 2.0](Apache-2.0.txt)。
- 字型取自 Noto Sans CJK TC Regular 2.004。Copyright © 2014–2021 Adobe. 字型及重繪資源適用 [SIL Open Font License 1.1](NotoSansCJK-LICENSE.txt)。
