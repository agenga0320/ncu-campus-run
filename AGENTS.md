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
另外做一份挖開一樓的模型放在同一資料夾，命名 `passage.3mf`，用同一組 placement。同步時會轉成 `<模型名>.passage.bin`。有通道版的建築，遊戲固定顯示通道版（`game/core.js` 載入模型那段），不做切換。

### 換算規則（改 tools/sync_models.py 前先看）
3MF 單位 mm；模型中心取頂點外框中心，高度從最低點算起，再扣掉底座厚度；依 placement 縮放、旋轉、移到校園座標。少數幾棟另有 `shift`（公尺）修正中心。規則對現有 117 棟逐點驗證過，誤差 0。

## 其他
- 遊戲程式在 `game/`，資料修補在 `pipeline/patches/`（照編號新增，不改舊的），發佈前跑 `python tools/release.py`。
- `viewer/`、`scratch/` 不進 git。

## 建築周邊驗收

每棟新建、重建、移位或修改過的模型都要逐棟完成以下檢查。模型同步一致只證明資料相符。

1. 開始前記錄原有道路中心線、鋪面邊界、鄰棟入口和導覽落點。依校方照片、地圖或空拍核對位置、方位、尺度及高差。
2. 在 NCU-Campus 根目錄執行「python tools/sync_models.py」和「python tools/sync_models.py --check」。同步有變更時會自動呼叫「node tools/check_surroundings.cjs <模型代號>」。多棟可列多個代號。若只改碰撞、道路、地形或周邊物件，請對每棟受影響建築另外執行。查明所有警示並修正後重測。
3. 以實機俯視和行人視角逐面檢查建築與地面銜接、地基懸空、穿模、出入口、階梯、騎樓、穿堂，以及鄰棟、樹木、燈柱、長椅、圍牆、裝置藝術、球場和路面。目視與碰撞範圍須一致。
4. 沿原有鋪面中心、左右可行走區雙向測到路口和鄰棟入口，另走新建築各入口。確認連續、可轉彎、無突兀高差，不能只測草地繞行路線，也不可單靠刪除碰撞或縮小抽查範圍通過。若調整道路，需核對原路與改線理由並同步鋪面和通行資料。
5. 完成後更新漫遊、圖鑑、檢視器、Blender 和 GLB 等受影響成品。記錄實際檢查區域、測試結果、實機畫面與推估部分。自動抽樣只涵蓋資料中已標示的路線與部分物件，仍須人工檢視未標示路段與立體淨空。
