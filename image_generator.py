"""
背景画像生成モジュール - Pillow を使用して動画の背景画像を生成
"""

from PIL import Image, ImageDraw, ImageFont
import random
from pathlib import Path
from typing import Optional, Tuple

from config import (
    VIDEO_SETTINGS, BACKGROUND_SETTINGS,
    IMAGES_DIR, get_available_font
)
from utils import safe_print


def _make_gradient_line_based(
    width: int, height: int, color1: Tuple[int, int, int], color2: Tuple[int, int, int],
    diagonal: bool = False
) -> Image.Image:
    """
    グラデーション画像を高速なライン描画で生成する
    
    Args:
        width: 画像の幅
        height: 画像の高さ
        color1: 開始色
        color2: 終了色
        diagonal: Trueで対角グラデーション
    
    Returns:
        生成されたImageオブジェクト
    """
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)

    if diagonal:
        # 対角グラデーション - 水平ラインで近似
        for y in range(height):
            ratio_y = y / height
            for x in range(0, width, 8):  # 8ピクセル間隔で色を変える（高速化）
                ratio_x = x / width
                ratio = (ratio_x + ratio_y) / 2
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                draw.line([(x, y), (min(x + 8, width), y)], fill=(r, g, b))
    else:
        # 縦方向グラデーション（高速）
        for y in range(height):
            ratio = y / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

    return image


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """日本語フォントをロード（見つからなければデフォルト）"""
    font_path = get_available_font()
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def _wrap_text(text: str, font, max_width: int, draw: ImageDraw) -> list:
    """テキストを指定幅で折り返す"""
    lines = []
    current_line = ""

    for char in text:
        test_line = current_line + char
        bbox = draw.textbbox((0, 0), test_line, font=font)
        test_width = bbox[2] - bbox[0]
        if test_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = char

    if current_line:
        lines.append(current_line)

    if not lines:
        lines = [text]

    return lines


def create_gradient_background(
    width: int = None,
    height: int = None,
    color1: Tuple[int, int, int] = None,
    color2: Tuple[int, int, int] = None,
    output_path: Optional[Path] = None,
) -> Path:
    """
    グラデーション背景画像を生成する

    Args:
        width: 画像の幅
        height: 画像の高さ
        color1: 開始色 (R, G, B)
        color2: 終了色 (R, G, B)
        output_path: 出力先パス

    Returns:
        生成された画像のパス
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]
    if color1 is None:
        color1 = BACKGROUND_SETTINGS["default_color"]
    if color2 is None:
        color2 = (60, 40, 80)  # パープル系

    image = _make_gradient_line_based(width, height, color1, color2, diagonal=False)

    if output_path is None:
        output_path = IMAGES_DIR / f"gradient_bg_{random.randint(1000, 9999)}.png"

    image.save(output_path)
    safe_print(f"[OK] 背景画像生成完了: {output_path}")
    return output_path


def create_story_background(
    title: str,
    subtitle: str = "",
    width: int = None,
    height: int = None,
    output_path: Optional[Path] = None,
) -> Path:
    """
    ストーリー動画用の背景画像（タイトル付き）を生成する

    Args:
        title: タイトルテキスト
        subtitle: サブタイトル
        width: 画像の幅
        height: 画像の高さ
        output_path: 出力先パス

    Returns:
        生成された画像のパス
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]

    bg_color1 = (20, 24, 40)
    bg_color2 = (40, 30, 60)

    image = _make_gradient_line_based(width, height, bg_color1, bg_color2, diagonal=False)
    draw = ImageDraw.Draw(image)

    # 装飾的な円を描く
    accent_color = BACKGROUND_SETTINGS["accent_color"]
    for _ in range(5):
        cx = random.randint(100, width - 100)
        cy = random.randint(100, height - 100)
        radius = random.randint(50, 200)
        alpha = random.randint(10, 30)
        accent_with_alpha = (accent_color[0], accent_color[1], accent_color[2])
        draw.ellipse(
            [(cx - radius, cy - radius), (cx + radius, cy + radius)],
            outline=accent_with_alpha + (alpha,),
            width=2,
        )

    # フォントのロード
    font_title = _load_font(72)
    font_subtitle = _load_font(36)

    # タイトルの描画（中央寄せ）
    text_color = BACKGROUND_SETTINGS["text_color"]
    subtitle_color = BACKGROUND_SETTINGS["subtitle_color"]

    max_width = width - 200
    lines = _wrap_text(title, font_title, max_width, draw)

    total_text_height = len(lines) * 80
    start_y = (height - total_text_height) // 2 - 40

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font_title)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        y = start_y + i * 80
        draw.text((x + 2, y + 2), line, font=font_title, fill=(0, 0, 0, 128))
        draw.text((x, y), line, font=font_title, fill=text_color)

    # サブタイトル
    if subtitle:
        sub_bbox = draw.textbbox((0, 0), subtitle, font=font_subtitle)
        sub_width = sub_bbox[2] - sub_bbox[0]
        sub_x = (width - sub_width) // 2
        sub_y = start_y + len(lines) * 80 + 30
        draw.text((sub_x + 1, sub_y + 1), subtitle, font=font_subtitle, fill=(0, 0, 0, 128))
        draw.text((sub_x, sub_y), subtitle, font=font_subtitle, fill=subtitle_color)

    if output_path is None:
        output_path = IMAGES_DIR / f"story_bg_{random.randint(1000, 9999)}.png"

    image.save(output_path)
    safe_print(f"[OK] ストーリー背景画像生成完了: {output_path}")
    return output_path


def create_scene_image(
    text: str,
    scene_num: int = 1,
    width: int = None,
    height: int = None,
    output_path: Optional[Path] = None,
) -> Path:
    """
    各シーン用の画像を生成する（テキストを重ねたビジュアル）

    Args:
        text: 表示するテキスト
        scene_num: シーン番号
        width: 画像の幅
        height: 画像の高さ
        output_path: 出力先パス

    Returns:
        生成された画像のパス
    """
    if width is None:
        width = VIDEO_SETTINGS["width"]
    if height is None:
        height = VIDEO_SETTINGS["height"]

    # シーンごとに異なる配色
    color_schemes = [
        ((20, 24, 40), (60, 40, 80)),     # パープル
        ((20, 40, 30), (30, 70, 50)),      # グリーン
        ((40, 24, 20), (70, 40, 30)),      # レッド
        ((20, 30, 50), (30, 50, 80)),      # ブルー
        ((40, 35, 20), (70, 55, 30)),      # オレンジ
    ]

    scheme = color_schemes[scene_num % len(color_schemes)]

    # 対角グラデーション（ライン方式で高速）
    image = _make_gradient_line_based(width, height, scheme[0], scheme[1], diagonal=True)
    draw = ImageDraw.Draw(image)

    # テキスト描画
    font = _load_font(48)
    max_width = width - 200
    lines = _wrap_text(text, font, max_width, draw)

    total_height = len(lines) * 60
    start_y = (height - total_height) // 2

    text_color = BACKGROUND_SETTINGS["text_color"]
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        x = (width - line_width) // 2
        y = start_y + i * 60
        draw.text((x + 2, y + 2), line, font=font, fill=(0, 0, 0, 100))
        draw.text((x, y), line, font=font, fill=text_color)

    if output_path is None:
        output_path = IMAGES_DIR / f"scene_{scene_num:03d}_{random.randint(1000, 9999)}.png"

    image.save(output_path)
    return output_path


if __name__ == "__main__":
    # テスト用
    create_gradient_background()
    create_story_background("星の王子さま", "サン・テグジュペリ")
