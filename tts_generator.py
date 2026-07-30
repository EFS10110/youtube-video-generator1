"""
音声合成モジュール - edge-tts を使用して日本語テキストから音声を生成
"""

import asyncio
import edge_tts
from pathlib import Path
from typing import Optional
import re

from config import TTS_SETTINGS, AUDIO_DIR
from utils import safe_print


def sanitize_filename(text: str, max_length: int = 50) -> str:
    """ファイル名に使えない文字を除去"""
    # ファイル名に使えない文字を置換
    sanitized = re.sub(r'[\\/:*?"<>|]', '_', text)
    # 連続する空白を1つに
    sanitized = re.sub(r'\s+', ' ', sanitized)
    # 長さ制限
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    return sanitized.strip()


async def generate_audio_async(
    text: str,
    output_path: Optional[Path] = None,
    voice: str = None,
    rate: str = None,
) -> Path:
    """
    テキストから音声ファイルを生成する（非同期）

    Args:
        text: 読み上げるテキスト
        output_path: 出力先パス（Noneの場合は自動生成）
        voice: 音声タイプ（デフォルト: ja-JP-NanamiNeural）
        rate: 話速（例: "+10%", "-10%"）

    Returns:
        生成された音声ファイルのパス
    """
    if voice is None:
        voice = TTS_SETTINGS["voice"]
    if rate is None:
        rate = TTS_SETTINGS["rate"]

    if output_path is None:
        # テキストの先頭からファイル名を生成
        first_line = text.split('\n')[0][:40]
        filename = sanitize_filename(first_line) + ".mp3"
        output_path = AUDIO_DIR / filename

    # edge-tts で音声生成
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    await communicate.save(str(output_path))

    safe_print(f"[OK] 音声生成完了: {output_path}")
    return output_path


def generate_audio(
    text: str,
    output_path: Optional[Path] = None,
    voice: str = None,
    rate: str = None,
) -> Path:
    """
    テキストから音声ファイルを生成する（同期ラッパー）
    """
    return asyncio.run(generate_audio_async(text, output_path, voice, rate))


def list_available_japanese_voices() -> list:
    """利用可能な日本語音声のリストを表示"""
    voices = asyncio.run(edge_tts.list_voices())
    jp_voices = [v for v in voices if v['Locale'].startswith('ja-JP')]
    safe_print("\n--- 利用可能な日本語音声 ---")
    for v in jp_voices:
        safe_print(f"  {v['ShortName']}: {v['Gender']} - {v['Locale']}")
    safe_print("")
    return jp_voices


if __name__ == "__main__":
    # テスト用
    test_text = "これはテスト用の音声です。うまく生成されていると良いですね。"
    generate_audio(test_text)
