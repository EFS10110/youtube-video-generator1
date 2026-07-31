"""
スクリプト投入インターフェース - AIが生成したストーリースクリプトをシステムに取り込む
"""

from pathlib import Path
from datetime import datetime
from typing import Optional
import json
import re

from config import SCRIPTS_DIR, STORIES_DIR
from tts_generator import generate_audio
from subtitle_generator import generate_srt
from video_compositor import create_story_video
from moviepy import AudioFileClip
from utils import safe_print


def save_script(
    title: str,
    script_text: str,
    author: str = "AI",
    tags: list = None,
) -> Path:
    """
    スクリプトをファイルに保存する

    Args:
        title: ストーリーのタイトル
        script_text: スクリプト本文
        author: 作者名
        tags: タグリスト

    Returns:
        保存先ディレクトリのパス
    """
    if tags is None:
        tags = []

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c for c in title if c.isalnum() or c in " _-").strip()
    if not safe_title:
        safe_title = "untitled"
    
    safe_title = safe_title[:50]

    # ストーリー専用フォルダを作成
    story_dir = STORIES_DIR / f"{timestamp}_{safe_title}"
    story_dir.mkdir(parents=True, exist_ok=True)

    # スクリプトファイル保存
    script_path = story_dir / "script.txt"
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(f"タイトル: {title}\n")
        f.write(f"作成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"作者: {author}\n")
        f.write(f"タグ: {', '.join(tags)}\n")
        f.write("=" * 50 + "\n\n")
        f.write(script_text)

    # メタデータ保存
    metadata = {
        "title": title,
        "created_at": datetime.now().isoformat(),
        "author": author,
        "tags": tags,
        "word_count": len(script_text),
        "char_count": len(script_text),
    }
    meta_path = story_dir / "metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    safe_print(f"[OK] スクリプト保存完了: {story_dir}")
    return story_dir


def generate_video_from_script(
    story_dir: Path,
    voice: str = None,
    rate: str = None,
) -> bool:
    """
    保存済みスクリプトから音声・動画を生成する

    Args:
        story_dir: ストーリーディレクトリのパス
        voice: TTS音声タイプ
        rate: TTS話速

    Returns:
        成功したらTrue
    """
    script_path = story_dir / "script.txt"
    if not script_path.exists():
        safe_print(f"[ERROR] スクリプトファイルが見つかりません: {script_path}")
        return False

    # スクリプト読み込み
    with open(script_path, "r", encoding="utf-8") as f:
        content = f.read()

    # メタデータ読み込み
    meta_path = story_dir / "metadata.json"
    title = "Untitled Story"
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)
            title = metadata.get("title", title)

    # ヘッダー部分を除去して本文のみ取得
    lines = content.split("\n")
    script_start = 0
    for i, line in enumerate(lines):
        if line.strip().startswith("=" * 10):
            script_start = i + 1
            break
    
    script_text = "\n".join(lines[script_start:]).strip()
    if not script_text:
        script_text = content

    # 先頭の「タイトル:」行を本文から除去（inbox方式の台本対応）
    body_lines = script_text.split("\n")
    while body_lines and body_lines[0].strip().startswith("タイトル:"):
        body_lines.pop(0)
    script_text = "\n".join(body_lines).strip()
    if not script_text:
        script_text = content


    safe_print(f"\n[FILM] 「{title}」の動画生成を開始します...")

    # 1. 音声生成
    safe_print("\n[1] 音声生成中...")
    audio_path = story_dir / "narration.mp3"
    generate_audio(script_text, output_path=audio_path, voice=voice, rate=rate)

    # 2. 字幕生成
    safe_print("\n[2] 字幕生成中...")
    audio_clip = AudioFileClip(str(audio_path))
    total_duration = audio_clip.duration
    audio_clip.close()
    
    subtitle_path = story_dir / "subtitles.srt"
    generate_srt(script_text, total_duration_sec=total_duration, output_path=subtitle_path)

    # 3. 動画生成
    safe_print("\n[3] 動画生成中...")
    video_path = story_dir / "final_video.mp4"
    create_story_video(
        script=script_text,
        title=title,
        audio_path=audio_path,
        output_path=video_path,
    )

    safe_print(f"\n[DONE] 動画生成完了！")
    safe_print(f"[FOLDER] 保存先: {story_dir}")
    safe_print(f"   [VIDEO] 動画: {video_path}")
    safe_print(f"   [MUSIC] 音声: {audio_path}")
    safe_print(f"   [NOTE] 字幕: {subtitle_path}")
    
    return True


def list_stories() -> list:
    """保存済みのストーリー一覧を表示"""
    stories = []
    for story_dir in sorted(STORIES_DIR.iterdir()):
        if story_dir.is_dir():
            meta_path = story_dir / "metadata.json"
            script_path = story_dir / "script.txt"
            video_path = story_dir / "final_video.mp4"
            
            info = {
                "path": story_dir,
                "name": story_dir.name,
                "has_script": script_path.exists(),
                "has_video": video_path.exists(),
                "title": story_dir.name,
            }
            
            if meta_path.exists():
                with open(meta_path, "r", encoding="utf-8") as f:
                    metadata = json.load(f)
                    info["title"] = metadata.get("title", story_dir.name)
                    info["tags"] = metadata.get("tags", [])
                    info["created_at"] = metadata.get("created_at", "")
            
            stories.append(info)
    
    return stories


def show_status():
    """システムの状態を表示"""
    stories = list_stories()
    
    safe_print("\n" + "=" * 60)
    safe_print("[CHART] YouTube動画自動生成システム - ステータス")
    safe_print("=" * 60)
    safe_print(f"\n[FOLDER] 保存ストーリー数: {len(stories)}")
    
    if stories:
        safe_print("\n--- ストーリー一覧 ---")
        for story in stories:
            status = "[OK] 動画済" if story["has_video"] else "[NOTE] スクリプトのみ"
            safe_print(f"  {status} | {story['title'][:40]}")
    
    print()
    return stories
