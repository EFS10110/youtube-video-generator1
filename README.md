<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/github/stars/EFS10110/youtube-video-generator1?style=social" alt="Stars">
  <img src="https://img.shields.io/github/last-commit/EFS10110/youtube-video-generator1" alt="Last Commit">
  <img src="https://img.shields.io/badge/YouTube-FF0000?logo=youtube&logoColor=white" alt="YouTube">
  <img src="https://img.shields.io/badge/status-active-success" alt="Status">
</p>

# 🎬 YouTube動画自動生成システム

AIが生成したストーリースクリプトから、音声・字幕・動画を自動生成するシステムです。

## 📥 台本の投入（inbox方式）

AIに動画を作ってもらう台本は `inbox/` フォルダに置いてください。

1. `inbox/` フォルダに `.txt` ファイルを作成（例: `my_story.txt`）
2. 1行目に `タイトル: 作品名` を書く（省略可）
3. 2行目以降に台本本文を書く
4. チャットで「inbox の台本から動画を生成して」と伝える

```
inbox/my_story.txt
├── 1行目: タイトル: 夏の思い出
└── 2行目以降: 台本本文…
```

> 💡 10分動画を目指すなら本文は約1800〜2000文字が目安です。

## 🌟 特徴

- **AIストーリー自動生成**: あなたの代わりにAIが創作ストーリーを執筆
- **高品質ナレーション**: edge-tts（Microsoft Neural TTS）による自然な日本語音声
- **自動字幕生成**: ナレーションに合わせたSRT字幕ファイルを自動生成
- **動画合成**: グラデーション背景＋テキスト表示＋ナレーションの動画を自動生成
- **フォルダ整理**: ストーリーごとに自動フォルダ分けして蓄積
- **一括処理**: 未処理の全スクリプトから一括動画生成可能

## 📋 必要環境

- Python 3.8以上
- Windows（日本語フォント対応のため）
- インターネット接続（edge-ttsの音声生成に必要）

## 🚀 インストール

```bash
# 必要なパッケージをインストール
pip install -r requirements.txt
```

## 📖 使い方

### 基本的な使い方

```bash
# インタラクティブモード（推奨）
python main.py
```

### コマンドラインオプション

```bash
# システム状態を表示
python main.py --status

# 保存済みストーリー一覧
python main.py --status

# 利用可能な日本語音声を表示
python main.py --list-voices

# 未処理の全スクリプトから動画生成
python main.py --generate-all

# 特定のストーリーから動画生成
python main.py --story "stories/20250101_120000_タイトル"

# スクリプトファイルを追加
python main.py --add-script "path/to/script.txt"
```

## 📁 フォルダ構成

```
youtube-video-generator/
├── main.py                     # メインエントリポイント
├── config.py                   # 設定ファイル
├── tts_generator.py            # 音声合成モジュール
├── image_generator.py          # 背景画像生成モジュール
├── subtitle_generator.py       # 字幕生成モジュール
├── video_compositor.py         # 動画合成モジュール
├── script_interface.py         # スクリプト入出力管理
├── requirements.txt            # 依存パッケージ一覧
├── output/                     # 中間出力
│   ├── scripts/                # スクリプト
│   ├── audio/                  # 音声ファイル
│   ├── images/                 # 背景画像
│   ├── videos/                 # 生成動画
│   └── subtitles/              # 字幕ファイル
└── stories/                    # ストーリー保存先（自動整理）
    └── YYYYMMDD_HHMMSS_タイトル/
        ├── metadata.json       # メタデータ
        ├── script.txt          # スクリプト本文
        ├── narration.mp3       # ナレーション音声
        ├── subtitles.srt       # 字幕ファイル
        └── final_video.mp4     # 完成動画
```

## 🎯 ワークフロー

1. **AIがストーリーを生成** → チャット上で生成したスクリプトをシステムに投入
2. **音声生成** → edge-ttsが自然な日本語ナレーションを作成
3. **字幕生成** → ナレーションに合わせた字幕を自動作成
4. **背景画像生成** → ストーリーの雰囲気に合ったグラデーション背景を生成
5. **動画合成** → 全ての要素を合成して1本の動画に
6. **フォルダ保存** → 整理された状態で保存・蓄積

## 🔧 カスタマイズ

`config.py` で以下の設定を変更できます：

- 動画解像度・FPS
- フォント設定
- TTS音声タイプ・話速
- 背景色・アクセントカラー
- ストーリー長の制限

## 📝 注意事項

- 音声生成にはインターネット接続が必要です
- 動画レンダリングには時間がかかる場合があります（目安：1分の動画に約2-3分）
- YouTubeアップロード機能はgoogle-api-python-clientを別途設定する必要があります
