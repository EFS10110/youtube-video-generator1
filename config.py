"""
YouTube動画自動生成システム - 設定モジュール
"""

import os
from pathlib import Path

# プロジェクトのルートディレクトリ
PROJECT_ROOT = Path(__file__).parent.absolute()

# ============================================================
# 統合出力ディレクトリ（全ての生成データをここに集約）
# ============================================================
GENERATED_DIR = PROJECT_ROOT / "generated"

# 中間ファイル（作業用）
TEMP_DIR = GENERATED_DIR / "temp"
SCRIPTS_DIR = TEMP_DIR / "scripts"
AUDIO_DIR = TEMP_DIR / "audio"
IMAGES_DIR = TEMP_DIR / "images"
VIDEOS_DIR = TEMP_DIR / "videos"
SUBTITLES_DIR = TEMP_DIR / "subtitles"

# 最終成果物（ストーリーごとにフォルダ分け）
STORIES_DIR = GENERATED_DIR / "stories"

# 出力ディレクトリを自動生成
for d in [GENERATED_DIR, TEMP_DIR, SCRIPTS_DIR, AUDIO_DIR, IMAGES_DIR, VIDEOS_DIR, SUBTITLES_DIR, STORIES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# 動画設定
VIDEO_SETTINGS = {
    "width": 1920,           # フルHD
    "height": 1080,
    "fps": 24,
    "bitrate": "6000k",      # 10分対応のためビットレート調整（6000k→約450MB/10分）
}

# 日本語フォント設定（Windows標準フォントを試行）
FONT_PATHS = [
    "C:/Windows/Fonts/msgothic.ttc",      # MS ゴシック
    "C:/Windows/Fonts/msmincho.ttc",      # MS 明朝
    "C:/Windows/Fonts/yugothic.ttf",      # 游ゴシック
    "C:/Windows/Fonts/yumin.ttf",         # 游明朝
    "C:/Windows/Fonts/meiryo.ttc",        # メイリオ
    "C:/Windows/Fonts/notosanscjk.ttc",   # Noto Sans CJK
]

# 使用可能なフォントを特定
def get_available_font():
    """使用可能な日本語フォントを返す"""
    for font_path in FONT_PATHS:
        if os.path.exists(font_path):
            return font_path
    # フォールバック：デフォルトフォント
    return None

# TTS設定
TTS_SETTINGS = {
    "voice": "ja-JP-NanamiNeural",       # 日本語女性音声
    "rate": "+0%",                        # 話速調整
    "volume": "+0%",
}

# 背景設定
BACKGROUND_SETTINGS = {
    "default_color": (20, 24, 40),        # ダークネイビー
    "accent_color": (100, 180, 255),      # ライトブルー
    "text_color": (255, 255, 255),        # 白
    "subtitle_color": (200, 220, 255),    # 淡いブルー
}

# ストーリー設定（10分対応）
STORY_SETTINGS = {
    "min_words": 30,        # 最小単語数
    "max_words": 2000,      # 最大文字数（10分対応：日本語ナレーション約400字/分）
    "min_duration_sec": 30, # 最小動画長（秒）
    "max_duration_sec": 600,# 最大動画長（秒）= 10分
}

# 出力設定
OUTPUT_SETTINGS = {
    "thumbnail_size": (1280, 720),
}
