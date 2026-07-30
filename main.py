#!/usr/bin/env python3
"""
YouTube動画自動生成システム - メインエントリポイント

このシステムは、AIが生成したストーリースクリプトから
音声・字幕・動画を自動生成し、整理して保存します。

使い方:
  python main.py                    # インタラクティブモード
  python main.py --status           # ステータス確認
  python main.py --story <path>     # 特定のストーリーから動画生成
  python main.py --list-voices      # 利用可能な音声一覧
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime
import json

from config import STORIES_DIR, PROJECT_ROOT
from script_interface import save_script, generate_video_from_script, list_stories, show_status
from utils import safe_print


def parse_args():
    """コマンドライン引数を解析"""
    parser = argparse.ArgumentParser(
        description="YouTube動画自動生成システム",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  python main.py                  # インタラクティブモード（推奨）
  python main.py --status         # 保存済みストーリーの一覧
  python main.py --list-voices    # 利用可能な日本語音声を表示
  python main.py --generate-all   # 未処理の全スクリプトから動画生成
        """
    )

    parser.add_argument("--status", action="store_true", help="保存済みストーリーの状態を表示")
    parser.add_argument("--list-voices", action="store_true", help="利用可能な音声一覧を表示")
    parser.add_argument("--story", type=str, help="指定したストーリーディレクトリから動画生成")
    parser.add_argument("--generate-all", action="store_true", help="未処理の全スクリプトから動画生成")
    parser.add_argument("--add-script", type=str, help="スクリプトファイルのパスを指定")

    return parser.parse_args()


def interactive_mode():
    """インタラクティブモードでシステムを操作"""
    safe_print("""
+---------------------------------------------+
|     YouTube動画自動生成システム              |
|         AIストーリ -> 動画化                 |
+---------------------------------------------+
    """)

    while True:
        safe_print("\n[LIST] メインメニュー:")
        safe_print("  [1] 新規スクリプトを登録（AIが生成したストーリー）")
        safe_print("  [2] 保存済みスクリプト一覧")
        safe_print("  [3] 特定のストーリーから動画生成")
        safe_print("  [4] 未処理の全スクリプトから動画生成")
        safe_print("  [5] 利用可能な音声一覧を表示")
        safe_print("  [6] システム状態を表示")
        safe_print("  [0] 終了")

        choice = input("\n選択してください (0-6): ").strip()

        if choice == "1":
            add_new_script_interactive()
        elif choice == "2":
            show_stories_list()
        elif choice == "3":
            generate_specific_story()
        elif choice == "4":
            generate_all_pending()
        elif choice == "5":
            from tts_generator import list_available_japanese_voices
            list_available_japanese_voices()
        elif choice == "6":
            show_status()
        elif choice == "0":
            safe_print("[BYE] 終了します。お疲れ様でした！")
            break
        else:
            safe_print("[ERROR] 無効な選択です。もう一度お試しください。")


def add_new_script_interactive():
    """新しいスクリプトをインタラクティブに登録"""
    safe_print("\n[NOTE] 新規スクリプト登録")
    safe_print("-" * 40)

    title = input("ストーリーのタイトル: ").strip()
    if not title:
        title = f"ストーリー_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    safe_print("\n[BOOK] スクリプト本文を入力してください（複数行可）")
    safe_print("   Ctrl+Z + Enter（Windows）または Ctrl+D で入力を終了")
    safe_print("   または、ファイルから読み込むには 'file:' に続けてパスを入力")
    safe_print("-" * 40)

    first_line = input().strip()

    # ファイルからの読み込み
    if first_line.startswith("file:"):
        file_path = first_line[5:].strip()
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                script_text = f.read()
            safe_print(f"[OK] ファイルから読み込み完了: {file_path}")
        except Exception as e:
            safe_print(f"[ERROR] ファイル読み込みエラー: {e}")
            return
    else:
        lines = [first_line]
        safe_print("（続けて入力、終了は Ctrl+Z + Enter）")
        try:
            while True:
                line = input()
                lines.append(line)
        except EOFError:
            pass
        script_text = "\n".join(lines)

    if not script_text.strip():
        safe_print("[ERROR] スクリプトが空です。")
        return

    tags_str = input("\nタグ（カンマ区切り、省略可）: ").strip()
    tags = [t.strip() for t in tags_str.split(",") if t.strip()]

    safe_print(f"\n[CHART] 概要:")
    safe_print(f"   タイトル: {title}")
    safe_print(f"   文字数: {len(script_text)}")
    safe_print(f"   タグ: {', '.join(tags) if tags else 'なし'}")

    confirm = input("\n保存しますか？ (y/N): ").strip().lower()
    if confirm == "y":
        story_dir = save_script(title, script_text, tags=tags)
        safe_print("[OK] 保存完了！")

        generate_now = input("このまま動画生成を開始しますか？ (y/N): ").strip().lower()
        if generate_now == "y":
            generate_video_from_script(story_dir)
    else:
        safe_print("キャンセルしました。")


def show_stories_list():
    """保存済みストーリー一覧を表示"""
    stories = list_stories()

    if not stories:
        safe_print("\n[FOLDER] 保存されたストーリーはありません。")
        safe_print("   メインメニューの [1] から新規スクリプトを登録できます。")
        return

    safe_print(f"\n[BOOKS] 保存済みストーリー（{len(stories)}件）")
    safe_print("-" * 60)

    for i, story in enumerate(stories, 1):
        status = "[OK] 動画完了" if story["has_video"] else "[NOTE] スクリプトのみ"
        safe_print(f"  {i:2d}. [{status}] {story['title'][:40]}")

    return stories


def generate_specific_story():
    """特定のストーリーを選択して動画生成"""
    stories = show_stories_list()
    if not stories:
        return

    choice = input(f"\n動画生成するストーリー番号を選択 (1-{len(stories)}): ").strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(stories):
            story = stories[idx]
            generate_video_from_script(story["path"])
        else:
            safe_print("[ERROR] 無効な番号です。")
    except ValueError:
        safe_print("[ERROR] 数値を入力してください。")


def generate_all_pending():
    """未処理の全スクリプトから一括動画生成"""
    stories = list_stories()
    pending = [s for s in stories if not s["has_video"]]

    if not pending:
        safe_print("\n[OK] 未処理のスクリプトはありません。")
        return

    safe_print(f"\n[SYNC] 未処理 {len(pending)}件のスクリプトから動画生成を開始します...")

    for i, story in enumerate(pending, 1):
        safe_print(f"\n--- [{i}/{len(pending)}] {story['title']} ---")
        generate_video_from_script(story["path"])

    safe_print(f"\n[DONE] 全ての動画生成が完了しました！")


def main():
    """メインエントリポイント"""
    args = parse_args()

    if args.status:
        show_status()
    elif args.list_voices:
        from tts_generator import list_available_japanese_voices
        list_available_japanese_voices()
    elif args.story:
        story_path = Path(args.story)
        if story_path.exists():
            generate_video_from_script(story_path)
        else:
            safe_print(f"[ERROR] パスが見つかりません: {story_path}")
    elif args.generate_all:
        generate_all_pending()
    elif args.add_script:
        file_path = Path(args.add_script)
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            title = file_path.stem
            save_script(title, content)
        else:
            safe_print(f"[ERROR] ファイルが見つかりません: {file_path}")
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
