"""
動画合成モジュール - MoviePy を使用して音声・画像・字幕を合成
"""

from pathlib import Path
from typing import List, Optional, Tuple
import random
import math

from config import (
    VIDEO_SETTINGS, STORY_SETTINGS,
    VIDEOS_DIR, get_available_font
)
from utils import safe_print

# MoviePy v2 imports
try:
    from moviepy import (
        VideoClip, ImageClip, AudioFileClip,
        TextClip, CompositeVideoClip, concatenate_videoclips,
        concatenate_audioclips
    )
    MOVIEPY_V2 = True
except ImportError:
    # Fallback to older MoviePy
    MOVIEPY_V2 = False

from image_generator import create_scene_image, create_story_background
from subtitle_generator import generate_srt


def create_title_clip(
    title: str,
    duration: float = 5.0,
    width: int = None,
    height: int = None,
) -> Optional[VideoClip]:
    """
    タイトル用のビデオクリップを作成する
    
    Args:
        title: タイトルテキスト
        duration: 表示時間（秒）
        width: フレーム幅
        height: フレーム高さ
    
    Returns:
        タイトルクリップ
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]

    # 背景画像生成
    bg_image_path = create_story_background(title)
    bg_clip = ImageClip(str(bg_image_path), duration=duration)
    bg_clip = bg_clip.resized((width, height))
    
    return bg_clip


def create_text_clip(
    text: str,
    duration: float,
    fontsize: int = 48,
    color: str = "white",
    width: int = None,
    height: int = None,
    scene_num: int = 1,
) -> VideoClip:
    """
    テキストオーバーレイ付きのビデオクリップを作成する
    
    Args:
        text: 表示テキスト
        duration: 表示時間（秒）
        fontsize: フォントサイズ
        color: 文字色
        width: フレーム幅
        height: フレーム高さ
        scene_num: シーン番号
    
    Returns:
        テキストオーバーレイ付きクリップ
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]

    # シーン背景画像生成
    bg_path = create_scene_image(text, scene_num=scene_num)
    bg_clip = ImageClip(str(bg_path), duration=duration)
    bg_clip = bg_clip.resized((width, height))

    return bg_clip


def create_audio_background(
    audio_path: Path,
    duration: float = None,
    width: int = None,
    height: int = None,
) -> VideoClip:
    """
    音声ファイルに合わせた背景動画クリップを作成する
    
    Args:
        audio_path: 音声ファイルのパス
        duration: 動画の長さ（Noneの場合は音声に合わせる）
        width: フレーム幅
        height: フレーム高さ
    
    Returns:
        音声付きビデオクリップ
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]

    audio = AudioFileClip(str(audio_path))
    
    if duration is None:
        duration = audio.duration

    # グラデーション背景
    from image_generator import create_gradient_background
    bg_path = create_gradient_background()
    bg_clip = ImageClip(str(bg_path), duration=duration)
    bg_clip = bg_clip.resized((width, height))
    bg_clip = bg_clip.with_audio(audio)
    
    return bg_clip


def compose_video(
    audio_path: Path,
    text_segments: List[Tuple[str, float]],
    output_path: Optional[Path] = None,
    title: str = "",
    width: int = None,
    height: int = None,
) -> Path:
    """
    音声とテキストセグメントから完全な動画を合成する
    
    Args:
        audio_path: ナレーション音声ファイルのパス
        text_segments: (テキスト, 表示時間[秒]) のタプルリスト
        output_path: 出力動画ファイルのパス
        title: 動画のタイトル
        width: フレーム幅
        height: フレーム高さ
    
    Returns:
        生成された動画ファイルのパス
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]

    audio = AudioFileClip(str(audio_path))
    total_duration = audio.duration
    
    safe_print(f"[FILM] 動画合成開始: 総再生時間 {total_duration:.1f}秒")

    clips = []

    # タイトルクリップ
    if title:
        title_duration = min(4.0, total_duration * 0.15)
        title_clip = create_title_clip(title, duration=title_duration)
        clips.append(title_clip)

    # テキストセグメントからシーンを生成
    remaining_duration = total_duration - (title_duration if title else 0)
    
    if text_segments:
        # セグメントの合計時間を計算
        total_seg_duration = sum(seg[1] for seg in text_segments)
        
        for i, (text, seg_duration) in enumerate(text_segments):
            # スケーリング
            scaled_duration = (seg_duration / total_seg_duration) * remaining_duration
            scene_clip = create_text_clip(
                text,
                duration=scaled_duration,
                scene_num=i + 1,
            )
            clips.append(scene_clip)
    else:
        # テキストセグメントがない場合は単一背景
        bg_clip = create_audio_background(audio_path)
        clips.append(bg_clip)

    # クリップを連結
    if len(clips) == 1:
        final_clip = clips[0]
    else:
        final_clip = concatenate_videoclips(clips, method="compose")

    # 音声を設定
    final_clip = final_clip.with_audio(audio)

    # FPS設定
    final_clip = final_clip.with_fps(VIDEO_SETTINGS["fps"])

    # 出力
    if output_path is None:
        safe_title = "".join(c for c in title if c.isalnum() or c in " _-") if title else "video"
        output_path = VIDEOS_DIR / f"{safe_title[:30]}_{random.randint(10000, 99999)}.mp4"

    safe_print(f"[GEAR] レンダリング中: {output_path}")
    final_clip.write_videofile(
        str(output_path),
        codec="libx264",
        audio_codec="aac",
        bitrate=VIDEO_SETTINGS["bitrate"],
    )

    # クリーンアップ
    final_clip.close()
    audio.close()

    safe_print(f"[OK] 動画生成完了: {output_path}")
    return output_path


def create_story_video(
    script: str,
    title: str,
    audio_path: Path,
    output_path: Optional[Path] = None,
) -> Path:
    """
    スクリプトテキストからストーリー動画を生成する
    
    Args:
        script: スクリプト全文
        title: 動画タイトル
        audio_path: ナレーション音声ファイルのパス
        output_path: 出力動画ファイルのパス
    
    Returns:
        生成された動画ファイルのパス
    """
    # スクリプトを段落に分割
    import re
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', script) if p.strip()]
    
    if not paragraphs:
        paragraphs = [script]

    # 音声ファイルから長さを取得
    audio = AudioFileClip(str(audio_path))
    total_duration = audio.duration
    audio.close()

    # 各段落の表示時間を計算
    total_chars = sum(len(p) for p in paragraphs)
    text_segments = []
    
    for p in paragraphs:
        char_ratio = len(p) / max(total_chars, 1)
        seg_duration = total_duration * char_ratio
        text_segments.append((p, seg_duration))

    return compose_video(
        audio_path=audio_path,
        text_segments=text_segments,
        output_path=output_path,
        title=title,
    )


if __name__ == "__main__":
    # テスト用
    test_script = """これはテスト用のストーリーです。
    
    最初の段落では、何か面白い話をします。
    
    2番目の段落では、さらに詳しい説明を加えます。
    
    最後に結論を述べて、動画を締めくくります。"""
    
    # テスト用の音声ファイルがあれば
    test_audio = AUDIO_DIR / "test.mp3"
    if test_audio.exists():
        create_story_video(test_script, "テスト動画", test_audio)
    else:
        print("テスト用音声ファイルがありません。先に tts_generator.py を実行してください。")
