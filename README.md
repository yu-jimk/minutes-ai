# Minutes AI System – Design & Implementation Spec

## 概要（Purpose）

社内ミーティングの音声をローカルで文字起こしし、ユーザ操作をトリガとしてローカル SLM（Ollama）が議事録を生成するシステム。

- クラウド AI は使用しない
- 音声・テキストはローカルで完結
- PoC から本番運用を見据えた責務分離

## システム要件（Requirements）

### 機能要件

- 文字起こし結果を時系列ログとして保持
- ユーザ操作（ボタン/HTTP）で議事録を生成
- ローカル SLM（Ollama）を用いた要約

### 非機能要件

- FastAPI は重い処理を行わない
- 音声認識と要約は別スレッド/別プロセスで実施
- 音声認識が失敗してもシステム全体は停止しない
- 実装は macOS 単体で完結

## 技術スタック（Fixed）

- Python 3.11
- FastAPI
- faster-whisper
- Ollama（HTTP API / `http://localhost:11434` 既定）

# Minutes AI System

ローカルで音声を文字起こしし、ユーザ操作でローカル LLM（Ollama）に要約させるシステムです。クラウドは使わず、macOS 単体で完結します。

## 1. 要件

- 文字起こしを時系列で保持し、ユーザ操作で議事録/要約を生成
- FastAPI は薄い API のみ（重い処理はワーカースレッド）
- STT ワーカーと FastAPI を分離し、失敗しても全体を止めない
- ローカル SLM（Ollama）とローカル Whisper（faster-whisper）を利用

## 2. 技術スタック

- Python 3.12（3.11 でも可）
- FastAPI / uvicorn
- faster-whisper
- Ollama（HTTP API `http://localhost:11434`）

## 3. ディレクトリ

```
minutes-ai/
├─ app/
│  ├─ main.py              # FastAPI エントリポイント
│  ├─ config.py            # 設定値
│  ├─ api/                 # API 層（ロジック禁止）
│  ├─ stt/                 # 音声認識 (Recorder/Worker/Model)
│  ├─ llm/                 # LLM連携 (Ollama/Preset Prompt)
│  ├─ service/             # ビジネスロジック
│  └─ state/               # TranscriptBuffer
├─ requirements.txt
└─ README.md
```

## 4. アーキテクチャ

```
[ Microphone ]
	↓
[ AudioRecorder Thread ]
	↓
[ STTWorker Thread (Whisper) ]
	↓
[ TranscriptBuffer ]
	↓ (User Action)
[ MinutesService ]
	↓
[ Ollama (SLM) ]
```

### スレッド設計と禁止事項

- Main Thread: FastAPI（重い処理禁止）
- Thread 1: AudioRecorder（I/O のみ）
- Thread 2: STTWorker（Whisper 推論）
- FastAPI ハンドラ内で Whisper/Ollama を直接呼ばない

## 5. コアクラス要点

- `TranscriptBuffer`: スレッドセーフなメモリバッファ
- `AudioRecorder`: マイク入力 → チャンク取得のみ
- `STTWorker`: 録音チャンクを Whisper で文字起こし → バッファ追加
- `OllamaClient`: `/api/generate` `stream=false`
- `MinutesService`: バッファ全文＋プロンプトで要約生成

## 6. プロンプト管理

- YAML: `app/llm/presets.yaml`（minutes / lecture / conversation ほか拡張可）
- 各プリセット: `name`, `description`, `system_prompt`
- 発言ログは時系列そのまま渡す（前処理しない）

## 7. API

| Method | Path            | 説明            |
| ------ | --------------- | --------------- |
| POST   | `/record/start` | 録音開始        |
| POST   | `/record/stop`  | 録音停止        |
| GET    | `/transcript`   | 発言ログ取得    |
| POST   | `/minutes`      | 議事録/要約生成 |

## 8. 使い方（ローカル）

### 事前準備

- macOS のマイク権限を許可
- Ollama を起動しモデルを用意（例: llama3.1）

```bash
brew install ollama || true
ollama serve &
ollama pull llama3.1
```

### セットアップと起動

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### プロンプト切替（プリセット）

- デフォルト: `minutes`（議事録）
- 講義要約: `lecture`
- 会話要約: `conversation`

```bash
export PROMPT_PRESET=conversation
python -m uvicorn app.main:app --reload
```

### 動作確認

```bash
curl -X POST http://127.0.0.1:8000/record/start
curl http://127.0.0.1:8000/transcript
curl -X POST http://127.0.0.1:8000/minutes
curl -X POST http://127.0.0.1:8000/record/stop
```

## 9. 環境変数

- `AUDIO_SAMPLE_RATE` (default 16000)
- `AUDIO_CHUNK_SECONDS` (default 5.0)
- `WHISPER_MODEL` (default small)
- `WHISPER_DEVICE` (auto/cpu/cuda/metal)
- `WHISPER_LANGUAGE` (例: ja)
- `OLLAMA_BASE_URL` (default `http://localhost:11434`)
- `OLLAMA_MODEL` (default `llama3.1`)
- `PROMPT_PRESET` (`minutes`/`lecture`/`conversation` 他)

## 10. Done Definition

- 音声を話すとログが溜まる
- ボタン/HTTP を押すと議事録/要約が生成される
- ネットワークを切っても動作（ローカル Ollama + Whisper）
  python3.12 -m venv .venv
  source .venv/bin/activate
  python -m pip install -r requirements.txt
  python -m uvicorn app.main:app --reload

````

### プロンプトの切替（議事録 / 講義要約など）

- デフォルト: `PROMPT_PRESET=minutes`（議事録）
- 講義要約: `PROMPT_PRESET=lecture`
- 会話要約: `PROMPT_PRESET=conversation`

```bash
export PROMPT_PRESET=conversation
python -m uvicorn app.main:app --reload
````

独自テンプレートを使いたい場合は `llm/prompt.py` の `PROMPT_PRESETS` にエントリを追加するか、
`build_prompt(..., custom_template="...")` を使うラッパー関数を追加してください。

### 動作確認（別ターミナル）

```bash
# 録音開始（話しかけるとログが溜まる）
curl -X POST http://127.0.0.1:8000/record/start

# ログ取得
curl http://127.0.0.1:8000/transcript

# 議事録生成（Ollama 経由）
curl -X POST http://127.0.0.1:8000/minutes

# 録音停止
curl -X POST http://127.0.0.1:8000/record/stop
```

## 設定（環境変数）

- `AUDIO_SAMPLE_RATE`（既定: 16000）
- `AUDIO_CHUNK_SECONDS`（既定: 5.0）
- `WHISPER_MODEL`（`small`/`medium` など、既定: `small`）
- `WHISPER_DEVICE`（`auto`/`cpu`/`cuda`/`metal`、既定: `auto`）
- `WHISPER_LANGUAGE`（例: `ja`。未設定で自動）
- `OLLAMA_BASE_URL`（既定: `http://localhost:11434`）
- `OLLAMA_MODEL`（既定: `llama3.1`）

## Done Definition（完成条件）

- 音声を話すとログが溜まる
- ボタン/HTTP を押すと議事録が生成される
- ネットワークを切っても動作（Ollama/Whisper をローカルで完結）
