"""
字幕生成モジュール - SRT形式の字幕ファイルを生成
"""
import math
from pathlib import Path
from typing import List, Tuple, Optional

import re

from config import SUBTITLES_DIR
from utils import safe_print


def seconds_to_srt_time(seconds: float) -> str:
    """秒数をSRT形式のタイムスタンプ (HH:MM:SS,mmm) に変換"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def split_text_into_chunks(
    text: str,
    max_chars_per_chunk: int = 30
) -> List[str]:
    """
    テキストを字幕用の適切なサイズに分割する
    
    Args:
        text: 分割するテキスト
        max_chars_per_chunk: 1チャンクあたりの最大文字数
    
    Returns:
        分割されたテキストチャンクのリスト
    """
    # 句読点で分割
    sentences = re.split(r'(?<=[。！？、])', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) <= max_chars_per_chunk:
            current_chunk += sentence
        else:
            if current_chunk:
                chunks.append(current_chunk)
            # 長い文はさらに分割
            while len(sentence) > max_chars_per_chunk:
                chunks.append(sentence[:max_chars_per_chunk])
                sentence = sentence[max_chars_per_chunk:]
            current_chunk = sentence

    if current_chunk:
        chunks.append(current_chunk)

    return chunks if chunks else [text]


def generate_srt(
    text: str,
    total_duration_sec: float,
    num_chunks: Optional[int] = None,
    output_path: Optional[Path] = None,
) -> Path:
    """
    テキストからSRT字幕ファイルを生成する
    
    Args:
        text: 字幕テキスト
        total_duration_sec: 動画の総再生時間（秒）
        num_chunks: 字幕チャンク数（Noneの場合は自動）
        output_path: 出力先パス
    
    Returns:
        生成されたSRTファイルのパス
    """
    # テキストをチャンクに分割
    chunks = split_text_into_chunks(text)
    
    if num_chunks is None:
        num_chunks = len(chunks)
    else:
        # 指定されたチャンク数に調整
        chunks = _adjust_chunks(chunks, num_chunks)

    # 各チャンクの表示時間を計算
    if len(chunks) == 0:
        chunks = [text]
    
    duration_per_chunk = total_duration_sec / len(chunks)

    # SRTコンテンツ生成
    srt_lines = []
    start_time = 0.0

    for i, chunk in enumerate(chunks):
        end_time = start_time + duration_per_chunk
        if i == len(chunks) - 1:
            end_time = total_duration_sec

        srt_lines.append(str(i + 1))
        srt_lines.append(
            f"{seconds_to_srt_time(start_time)} --> {seconds_to_srt_time(end_time)}"
        )
        srt_lines.append(chunk)
        srt_lines.append("")

        start_time = end_time

    srt_content = "\n".join(srt_lines)

    if output_path is None:
        # テキストの先頭からファイル名生成
        title_part = text[:30].replace('\n', ' ').replace('/', '_').replace('\\', '_')
        output_path = SUBTITLES_DIR / f"{title_part[:40]}.srt"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(srt_content)

    safe_print(f"[OK] 字幕ファイル生成完了: {output_path}")
    return output_path


def _adjust_chunks(chunks: List[str], target_count: int) -> List[str]:
    """チャンク数を指定数に調整"""
    if len(chunks) >= target_count:
        return chunks[:target_count]
    
    # 足りない分は最後のチャンクを分割
    while len(chunks) < target_count:
        longest_idx = max(range(len(chunks)), key=lambda i: len(chunks[i]))
        longest = chunks[longest_idx]
        if len(longest) >= 4:
            mid = len(longest) // 2
            chunks[longest_idx:longest_idx+1] = [longest[:mid], longest[mid:]]
        else:
            break
    
    return chunks


if __name__ == "__main__":
    # テスト用
    test_text = "これはテスト用の字幕です。この文章は動画内で表示されます。複数の文に分けて字幕を生成します。"
    generate_srt(test_text, total_duration_sec=30.0)
