---
title: Voice Digit STT
emoji: 🎤
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
license: mit
---

# Voice Digit STT (声当て)

声で数字（0-9）を認識する Web アプリケーション

## 🎯 機能

- **音声認識**: 0 から 9 の数字を声で認識
- **リアルタイム処理**: 音声を入力すると即座に認識
- **テンプレート登録**: 管理者ページで音声パターンを登録可能
- **永続化ストレージ**: Hugging Face Spaces のストレージにデータ保存

## 🚀 使い方

### 1. 数字の登録（管理者）

1. 右上の「Admin」または `/admin` にアクセス
2. 各数字（0-9）の「録音」ボタンをクリック
3. カウントダウン後に数字を発話（例：「さん」）
4. 3 回録音すると自動で登録完了

### 2. 音声認識（ユーザー）

1. トップページに戻る
2. 「クリックして話す」ボタンをクリック
3. 登録した数字を発話
4. 認識された数字が表示される

## 🔧 技術スタック

- **Backend**: FastAPI + NumPy
- **Frontend**: Vanilla JavaScript
- **音声処理**: Web Audio API + FFT
- **デプロイ**: Hugging Face Spaces (Docker)

## 📡 API エンドポイント

| メソッド | エンドポイント | 説明 |
|---------|---------------|------|
| GET | `/` | メインページ |
| GET | `/admin` | 管理者ページ |
| GET | `/api/health` | ヘルスチェック |
| GET | `/api/templates` | テンプレート取得 |
| POST | `/api/templates` | テンプレート保存 |
| POST | `/api/recognize` | 音声認識 |
| POST | `/api/register/{digit}/average` | デジタル登録（3 回平均） |

## 📝 注意事項

- **マイク権限**: 初回アクセス時にマイク権限を許可してください
- **HTTPS**: Hugging Face Spaces 経由で HTTPS で提供されます
- **データ永続化**: 音声テンプレートは `/app/data/digits.json` に保存されます

## 🛠️ ローカル開発

```bash
# クローン
git clone https://huggingface.co/spaces/[YOUR_USERNAME]/voice-digit-stt
cd voice-digit-stt

# 依存インストール
pip install -r requirements.txt

# 実行
python app.py

# アクセス
# http://localhost:7860
```

## 📊 認識精度を上げるには

1. **静かな環境**で登録・認識
2. **はっきり発話**（「いち」「に」「さん」）
3. **同じ音量・距離**で話す
4. **各数字 3 回**登録（自動平均化）

## 📄 ライセンス

MIT License
