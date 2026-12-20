# 中央大學校園路跑

國立中央大學校園的 3D 漫遊與路跑遊戲。網站：https://agenga0320.github.io/ncu-campus-run/

## 資料夾

| 資料夾 | 內容 | 進 git |
|---|---|---|
| `index.html` | 轉址頁，打開網站根目錄時跳到 `outputs/NCU-Walk.html` | ✓ |
| `outputs/NCU-Walk.html` | 遊戲網頁（只有畫面骨架和載入器） | ✓ |
| `game/` | 遊戲程式，依功能分檔，見下表 | ✓ |
| `data/` | `walk114.json` 校園資料（地形、道路、樹、碰撞）、`models.json` + `models/*.bin` 建築模型、`three.js`、`orbit.js`（鳥瞰操作） | ✓ |
| `pipeline/` | 產生校園資料的腳本和它們用的原始資料 | 腳本與小檔 |
| `pipeline/patches/` | 對 `data/walk114.json` 的修補，依編號順序套用 | ✓ |
| `tools/` | `release.py`：發佈前檢查＋更新版本號；`sync_models.py`：同步建築模型 | ✓ |
| `AGENTS.md` | 給 Codex 等 AI 代理的說明（改完建築模型要做什麼） | ✓ |
| `viewer/` | 校園模型（Blender、glb、`NCU-campus-viewer.html`）及其腳本 | ✗ |
| `scratch/` | 除錯腳本、截圖、暫存 | ✗ |

### game/ 各檔

網頁會依 `outputs/NCU-Walk.html` 裡 `FILES` 的順序把這些檔接成一段程式執行，所以檔案之間可以直接用彼此的變數和函式。新增檔案時要加進 `FILES`。

| 檔案 | 內容 |
|---|---|
| `style.css` | 所有樣式 |
| `core.js` | 場景、校園模型、地形高度、館舍招牌、碰撞判定、共用狀態 |
| `figure.js` | 角色網格、服裝、骨架與動作（玩家、NPC、工作人員及過場共用） |
| `storage.js` | 倉庫：紀念衫、悠遊卡 |
| `route.js` | 路跑路線（由 `pipeline/patches/02_runroute.py` 產生，別手改） |
| `race.js` | 拱門、印章、開跑、小地圖、NPC 跑者、集章站 |
| `cutscenes.js` | 動畫：開場、頒獎（含頒獎台）、推體保生被揍 |
| `rules.js` | 推人、蓋章、完賽、圈數與導引箭頭 |
| `view.js` | 鳥瞰、前往館舍、滑鼠／觸控／鍵盤操作、右上地圖 |
| `loop.js` | 每一格畫面的更新 |
| `menu.js` | 首頁、暫停、存檔 |

## 本機執行

網頁用 `fetch` 載入資料，所以要用網頁伺服器開，不能直接雙擊 html：

```
python -m http.server 28417 --bind 127.0.0.1
```

然後打開 http://127.0.0.1:28417/ （在專案根目錄執行）。

## 發佈

```
python tools/release.py
git add -A
git commit -m "..."
git push
```

`release.py` 會檢查遊戲程式語法，並把網頁引用的檔案換上新的版本號，讓瀏覽器抓新版。GitHub Pages 約一分鐘後更新。

## 修改校園資料

所有腳本都在專案根目錄執行。

- 修補：在 `pipeline/patches/` 新增下一個編號的腳本（例如 `07_xxx.py`），讀寫 `data/walk114.json`，然後執行
  `python pipeline/patches/run_all.py`。已套用的修補記在 `walk114.json` 的 `patches` 清單，重跑只會補跑還沒套用的。
  `python pipeline/patches/run_all.py --list` 可以看各修補是否已套用。
- 修補只能往前加，不要改已套用的腳本來修正舊資料；要修正就再加一支新的。

## 建築模型

建築模型由隔壁的 `taiwan-buildings-3d` 專案製作（`ncu-refined/ncu-<模型名>/appearance.3mf`）。改好或新增後執行：

```
python tools/sync_models.py          # 換算改過的模型，新模型自動加入
python tools/sync_models.py --check  # 確認每個 .bin 都和 3MF 一致
```

每棟的擺放參數（placement）、不畫的底座顏色、通道版模型都記在 `data/models.json`。換算規則寫在 `tools/sync_models.py` 開頭，細節見 `AGENTS.md`。

### 已知限制

- 女十四舍、曦望居與工程五館的通道版模型沒有 3MF 來源，照原樣保留在 `data/models/`，同步不會動到它們。
- `pipeline/patches/03_flatroads.py`、`04_passage.py` 改的是舊版內嵌在 `walk114.json` 的模型格式，已套用，不能再重跑。
- `15 地形接合面`、`16 司令台高差銜接` 是 2026-12-15 由 Codex 加的，產生方式不在專案裡。
- `pipeline/walkgeo.py` 產生的是較早的 `walk.json`，從它到 `walk114.json` 的轉換腳本不在專案裡，所以 `walk114.json` 不能從頭重新產生，現在把它當基準，之後用修補疊上去。
