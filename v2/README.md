# Voice Digit STT App v2 (Python Backend)

声で数字（0-9）を認識する Web アプリケーションの Python バックエンド版

## 🎯 v1 との違い

| 機能 | v1 (Pyodide) | v2 (Python Backend) |
|------|-------------|---------------------|
| 実行環境 | ブラウザ (WASM) | Python サーバー |
| 音声処理 | Pyodide + NumPy | ネイティブ NumPy |
| デプロイ | GitHub Pages | サーバー必要 |
| 認識速度 | やや遅い | 高速 |
| 対応ブラウザ | WASM 対応ブラウザ | すべてのブラウザ |

## 📁 プロジェクト構成

```
v2/
├── server.py           # FastAPI サーバー
├── voice_module.py     # 音声認識モジュール
├── index.html          # ユーザー用：数字認識画面
├── admin.html          # 管理者用：音声テンプレート登録
├── digits.json         # 数字の音声特徴量テンプレート
└── requirements.txt    # Python 依存パッケージ
```

## 🚀 クイックスタート

### 1. 依存パッケージのインストール

```bash
cd v2
pip install -r requirements.txt
```

### 2. サーバーの起動

```bash
python server.py
```

または uvicorn を直接使用：

```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

### 3. ブラウザでアクセス

```
http://localhost:8000
```

## 🔧 使い方

### 管理者ページで音声テンプレートを登録

1. `http://localhost:8000/admin.html` にアクセス
2. 各数字（0-9）を 3 回ずつ録音
3. サーバーに自動保存されます

### ユーザーページで認識

1. `http://localhost:8000` にアクセス
2. 「クリックして話す」ボタンをクリック
3. 数字を 1 つ発話（例：「さん」）
4. 認識された数字が表示される

## 📡 API エンドポイント

| メソッド | エンドポイント | 説明 |
|---------|---------------|------|
| GET | `/` | メインページ |
| GET | `/admin` | 管理者ページ |
| GET | `/api/health` | ヘルスチェック |
| GET | `/api/templates` | テンプレート取得 |
| POST | `/api/templates` | テンプレート保存 |
| POST | `/api/recognize` | 音声認識 |
| POST | `/api/register/{digit}` | デジタル登録（1 回） |
| POST | `/api/register/{digit}/average` | デジタル登録（3 回平均） |

## 🔬 音声認識の仕組み

1. **特徴量抽出**: 音声データを FFT（高速フーリエ変換）で周波数解析
2. **次元圧縮**: 16 個の周波数バンドに分割して平均化
3. **パターンマッチング**: コサイン類似度で登録済みテンプレートと比較
4. **閾値判定**: 類似度 80% 以上を有効と判定

## 📝 カスタマイズ

### 認識感度の調整

`server.py` の `recognize_digit` 関数のデフォルト閾値を変更：

```python
async def recognize_digit(file: UploadFile = File(...), threshold: float = 0.8):
    # 0.8 → 0.7 (甘く), 0.9 (厳しく)
```

### 録音時間の変更

`index.html` または `admin.html` の録音時間を変更：

```javascript
const audio = await recordAudio(2500);  // 2500ms → 3000ms (長く)
```

### 特徴量抽出の高度化

`voice_module.py` の `get_features_temporal` を使用：

```python
def get_features_temporal(self, audio_data: np.ndarray) -> list:
    # 音声を 3 区間に分割して特徴量抽出（24 次元ベクトル）
    ...
```

## ⚠️ 注意点

- **HTTPS 推奨**: `getUserMedia` (マイク) は HTTPS または localhost でのみ動作
- **ブラウザ互換**: Chrome, Firefox, Edge 推奨
- **初期データ**: `digits.json` が空だと認識できないため、必ず登録が必要
- **個人差**: 登録した人の声に近いほど精度が向上

## 🛠️ 開発

### 音声認識モジュールの単体テスト

```bash
# テンプレート状況を確認
python voice_module.py status

# テンプレートをリセット
python voice_module.py reset
```

### サーバーのデバッグ

```bash
# デバッグモードで起動
uvicorn server:app --reload --log-level debug
```

## 📊 精度向上のヒント

1. **静かな環境**: 背景ノイズが少ない場所で登録・認識
2. **はっきり発話**: 「いち」「に」「さん」と明確に
3. **同じトーン**: 登録時と同じ音量・距離で話す
4. **複数回登録**:  admin ページで各数字を 3 回録音（自動平均化）

## 🔄 v1 と v2 の使い分け

- **v1 (Pyodide)**: サーバー不要、GitHub Pages でデプロイ可能
- **v2 (Python)**: 高速処理、カスタマイズ容易、本番環境向け

## 📄 ライセンス

MIT License

## 🙏 謝辞

このプロジェクトは [FastAPI](https://fastapi.tiangolo.com/) と [NumPy](https://numpy.org/) のおかげで実現しています。
