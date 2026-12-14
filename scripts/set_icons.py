#!/usr/bin/env python3
"""Capacitor 안드로이드 프로젝트의 런처 아이콘을 저장소의 icon-512.png로 교체한다.

- mipmap-*/ic_launcher.png       : 레거시 아이콘 48dp 기준
- mipmap-*/ic_launcher_round.png : 원형 마스크 적용
- mipmap-*/ic_launcher_foreground.png : 적응형 아이콘 전경(108dp 캔버스, 로고 60%)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}


def main(repo_root: Path, source: Path) -> int:
    res = repo_root / "android/app/src/main/res"
    if not res.is_dir():
        print(f"missing android res dir: {res}", file=sys.stderr)
        return 1

    src = Image.open(source).convert("RGB")
    # 흰 배경 위 로고 → RGBA로 통일
    src = src.convert("RGBA")

    touched = 0
    for name, scale in DENSITIES.items():
        folder = res / f"mipmap-{name}"
        if not folder.is_dir():
            print(f"skip (no folder): {folder}")
            continue

        legacy = round(48 * scale)
        flat = src.resize((legacy, legacy), Image.LANCZOS)
        base = Image.new("RGBA", (legacy, legacy), (255, 255, 255, 255))
        base.alpha_composite(flat)
        base.convert("RGB").save(folder / "ic_launcher.png")

        # 원형 아이콘
        mask = Image.new("L", (legacy * 4, legacy * 4), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, legacy * 4 - 1, legacy * 4 - 1), fill=255)
        mask = mask.resize((legacy, legacy), Image.LANCZOS)
        round_img = Image.new("RGBA", (legacy, legacy), (255, 255, 255, 0))
        round_img.paste(base, (0, 0), mask)
        round_img.save(folder / "ic_launcher_round.png")

        # 적응형 전경: 108dp 흰 캔버스 가운데에 로고 60%
        fg = round(108 * scale)
        inner = round(fg * 0.6)
        canvas = Image.new("RGBA", (fg, fg), (255, 255, 255, 255))
        logo = base.resize((inner, inner), Image.LANCZOS)
        offset = (fg - inner) // 2
        canvas.alpha_composite(logo, (offset, offset))
        canvas.save(folder / "ic_launcher_foreground.png")

        touched += 1
        print(f"mipmap-{name}: legacy {legacy}px, foreground {fg}px")

    print(f"updated {touched} densities")
    return 0


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    source = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "icon-512.png"
    raise SystemExit(main(root, source))
