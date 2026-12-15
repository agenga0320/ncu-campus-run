# 給 AI 代理（Codex 等）的說明

這個專案是國立中央大學校園路跑遊戲（網站 https://agenga0320.github.io/ncu-campus-run/ ）。結構與一般流程見 README.md。

## 建築模型改好或新增之後

建築模型在隔壁的 `../taiwan-buildings-3d/ncu-refined/ncu-<模型名>/appearance.3mf`。做好之後在本專案根目錄執行：

```
python tools/sync_models.py
python tools/sync_models.py --check
```

- 第一行會把 sha256 有變的 3MF 重新換算成 `data/models/<模型名>.bin`，並更新 `data/models.json`。不要手動改 `.bin`，也不要把模型寫進 `data/walk114.json`。
- 第二行確認每個 `.bin` 都和 3MF 一致（應顯示「不一致 0」）。
- 用 `python -m http.server 28417 --bind 127.0.0.1` 開 http://127.0.0.1:28417/ 看結果。

### 新建築
`ncu-refined/ncu-<模型名>/` 裡要有 `info.json`，含 `center_m`（[東, 北] 公尺）、`angle_deg`、`ground_m`、`scale_mm_per_m`，同步時會自動加進 `data/models.json`。缺這些就要在 `data/models.json` 手動加一筆 `placement`：

`placement = [中心東, 中心北, 底部高度(公尺), 旋轉角度(度), 縮放(公尺/mm), 底座厚度(mm)]`，底座厚度填 `null` 會自動從底座顏色（`52616A`、`B5BDA6`）的面量出來。

新建築在遊戲裡沒有碰撞範圍（人會穿過去）；需要的話在 `pipeline/patches/` 加一支修補，把外框加進 `data/walk114.json` 的 `collision`。

### 一樓可以穿過的通道
另外做一份挖開一樓的模型放在同一資料夾，命名 `passage.3mf`，用同一組 placement。同步時會轉成 `<模型名>.passage.bin`。遊戲何時換成通道版寫在 `game/view.js` 的 `showCampusParts()`。

### 換算規則（改 tools/sync_models.py 前先看）
3MF 單位 mm；模型中心取頂點外框中心，高度從最低點算起，再扣掉底座厚度；依 placement 縮放、旋轉、移到校園座標。少數幾棟另有 `shift`（公尺）修正中心。規則對現有 117 棟逐點驗證過，誤差 0。

## 其他
- 遊戲程式在 `game/`，資料修補在 `pipeline/patches/`（照編號新增，不改舊的），發佈前跑 `python tools/release.py`。
- `viewer/`、`scratch/` 不進 git。
