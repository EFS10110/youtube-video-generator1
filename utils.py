"""
ユーティリティモジュール - 共通ヘルパー関数
"""

import sys

# Windowsのcp932などの限られたエンコーディングでも
# 絵文字を含む文字列を安全に表示するためのラッパー
_EMOJI_MAP = {
    "🎬": "[FILM]",
    "✅": "[OK]",
    "📝": "[NOTE]",
    "📊": "[CHART]",
    "📁": "[FOLDER]",
    "📹": "[VIDEO]",
    "🎵": "[MUSIC]",
    "🎉": "[DONE]",
    "🎯": "[TARGET]",
    "🌟": "[STAR]",
    "🔧": "[TOOL]",
    "💡": "[IDEA]",
    "🚀": "[LAUNCH]",
    "📋": "[LIST]",
    "📖": "[BOOK]",
    "📚": "[BOOKS]",
    "📂": "[DIR]",
    "📄": "[FILE]",
    "❌": "[ERROR]",
    "🔄": "[SYNC]",
    "👋": "[BYE]",
    "🛠️": "[WIP]",
    "⏳": "[WAIT]",
    "📌": "[PIN]",
    "1️⃣": "[1]",
    "2️⃣": "[2]",
    "3️⃣": "[3]",
    "4️⃣": "[4]",
    "5️⃣": "[5]",
    "6️⃣": "[6]",
    "0️⃣": "[0]",
    "⚡": "[BOLT]",
    "💻": "[PC]",
    "🌐": "[NET]",
    "🤖": "[AI]",
    "📢": "[SPK]",
    "🔑": "[KEY]",
    "⚙️": "[GEAR]",
    "🧪": "[TEST]",
}


def safe_print(*args, **kwargs):
    """
    絵文字を安全なASCII文字に置き換えて表示するprint関数
    
    Windowsのcp932エンコーディングのターミナルでも
    文字化けせずに表示できるようにする。
    """
    # 変換が必要かチェック
    need_convert = False
    try:
        # 出力先のエンコーディングをチェック
        encoding = sys.stdout.encoding or "utf-8"
        if encoding.lower() in ("cp932", "shift_jis", "euc-jp"):
            need_convert = True
    except Exception:
        need_convert = True

    if need_convert:
        new_args = []
        for arg in args:
            if isinstance(arg, str):
                for emoji, replacement in _EMOJI_MAP.items():
                    arg = arg.replace(emoji, replacement)
                new_args.append(arg)
            else:
                new_args.append(arg)
        args = tuple(new_args)

    print(*args, **kwargs)
