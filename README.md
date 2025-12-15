# Minutes AI System

音声をローカルで文字起こしし、ユーザ操作をトリガとしてローカル SLM（Ollama）が議事録を生成するシステム。

## 特徴

- **クラウド不使用**: 全ローカル処理（Whisper + Ollama）
- **責務分離**: FastAPI（薄い API）、STT ワーカー（推論）を分離
- **堅牢性**: STT 失敗時もシステム全体は停止しない
- **拡張性**: プロンプトテンプレート（YAML）で議事録/講義/会話など切り替え可能（自作テンプレートで更なる拡張も可）

## 技術スタック

- Python 3.12（3.11 でも可）
- FastAPI + uvicorn
- faster-whisper（ローカル文字起こし）
- Ollama（ローカル LLM）
- PyYAML（プロンプト管理）

## ディレクトリ構成

```
minutes-ai/
├─ app/
│  ├─ main.py              # FastAPI エントリポイント + ログ出力
│  ├─ config.py            # 環境設定
│  ├─ api/
│  │  ├─ record.py         # 録音開始/停止エンドポイント
│  │  ├─ transcript.py     # ログ取得エンドポイント
│  │  └─ minutes.py        # 要約生成エンドポイント
│  ├─ stt/
│  │  ├─ recorder.py       # マイク入力（I/Oのみ）
│  │  ├─ worker.py         # STT ワーカースレッド
│  │  └─ model.py          # Whisper ラッパー
│  ├─ llm/
│  │  ├─ ollama.py         # Ollama HTTP クライアント
│  │  ├─ prompt.py         # プロンプトビルダ
│  │  └─ presets.yaml      # プリセットテンプレート
│  ├─ service/
│  │  ├─ stt_service.py    # STT ライフサイクル管理
│  │  └─ minutes_service.py # 要約生成オーケストレーション
│  └─ state/
│     └─ buffer.py         # スレッドセーフなトランスクリプトバッファ
├─ requirements.txt
└─ README.md
```

## アーキテクチャ

### スレッド構成

```
[ Microphone ]
     ↓
[ AudioRecorder Thread ]  ← I/O のみ
     ↓
[ STTWorker Thread ]      ← Whisper 推論
     ↓
[ TranscriptBuffer ]      ← スレッドセーフ
     ↓
[ FastAPI ]               ← ユーザ操作トリガ
     ↓
[ MinutesService ]        ← ビジネスロジック
     ↓
[ Ollama ]                ← 要約生成
```

### 設計原則

- **Main Thread**: FastAPI（重い処理禁止）
- **Thread 1**: AudioRecorder（音声入力のみ）
- **Thread 2**: STTWorker（Whisper 推論、失敗時も全体停止しない）
- **禁止事項**: FastAPI ハンドラ内で Whisper/Ollama を直接呼ばない

## API

| Method | Endpoint        | 説明     |
| ------ | --------------- | -------- |
| POST   | `/record/start` | 録音開始 |
| POST   | `/record/stop`  | 録音停止 |
| GET    | `/transcript`   | ログ取得 |
| POST   | `/minutes`      | 要約生成 |

## セットアップ（macOS）

### 1. 事前準備

```bash
# Ollama インストール & 起動
brew install ollama || true
ollama serve &

# モデル取得（例）
ollama pull llama3.1
```

**注意**: macOS の「設定 > プライバシーとセキュリティ > マイク」で使用ターミナル/IDE にマイク権限を付与してください。

### 2. Python 環境セットアップ

```bash
cd /Users/k23118kk/project/minutes-ai
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

### 3. アプリ起動

```bash
python -m uvicorn app.main:app --reload
```

起動時に以下が表示されます：

```
INFO uvicorn.server: Application startup complete
INFO app.main: Prompt preset: minutes (set PROMPT_PRESET env to change)
```

### 4. 動作確認（別ターミナル）

```bash
# 録音開始
curl -X POST http://127.0.0.1:8000/record/start

# 話しかける（5秒ごとにチャンク化し文字起こし）

# ログ確認
curl http://127.0.0.1:8000/transcript

# 要約生成
curl -X POST http://127.0.0.1:8000/minutes

# 結果取得
curl http://127.0.0.1:8000/minutes | jq -r .minutes

# 録音停止
curl -X POST http://127.0.0.1:8000/record/stop
```

## プロンプトテンプレート切り替え

デフォルト: `minutes`（議事録形式）

### 利用可能なプリセット

- `minutes`: 社内ミーティング議事録（デフォルト）
- `lecture`: 大学講義の要約
- `conversation`: 一般会話の要約

### 切り替え方法

```bash
export PROMPT_PRESET=lecture
python -m uvicorn app.main:app --reload
```

### カスタムプリセット追加

`app/llm/presets.yaml` に新規エントリを追加：

```yaml
my_preset:
  name: "カスタム"
  description: "説明"
  system_prompt: |
    あなたは...
    制約:
    - ...
```

その後、環境変数で指定：

```bash
export PROMPT_PRESET=my_preset
python -m uvicorn app.main:app --reload
```

## 環境変数

| 変数                  | 既定値                   | 説明                      |
| --------------------- | ------------------------ | ------------------------- |
| `PROMPT_PRESET`       | `minutes`                | プロンプトプリセット      |
| `AUDIO_SAMPLE_RATE`   | `16000`                  | サンプリングレート (Hz)   |
| `AUDIO_CHUNK_SECONDS` | `5.0`                    | チャンク時間 (秒)         |
| `WHISPER_MODEL`       | `small`                  | small/medium              |
| `WHISPER_DEVICE`      | `auto`                   | auto/cpu/cuda/metal       |
| `WHISPER_LANGUAGE`    | （未設定）               | ja など指定で自動検出不要 |
| `OLLAMA_BASE_URL`     | `http://localhost:11434` | Ollama エンドポイント     |
| `OLLAMA_MODEL`        | `llama3.1`               | Ollama モデル名           |

## 完成条件（Done Definition）

- ✅ 音声を話すとログが時系列で溜まる
- ✅ HTTP で議事録/要約が生成される
- ✅ ネットワーク遮断時も動作（ローカル完結）
