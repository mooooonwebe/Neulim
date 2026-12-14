#!/usr/bin/env python3
"""Capacitor 안드로이드 프로젝트의 스플래시 이미지를 흰 배경 + 앱 로고로 교체한다.

res/drawable*/splash.png 각각의 원래 크기를 유지하면서, 가운데에 로고를
짧은 변의 30% 크기로 배치한다. (기본 Capacitor 파란 로고 제거)
"""
import sys
from pathlib import Path

from PIL import Image


def main(repo_root: Path, source: Path) -> int:
    res = repo_root / "android/app/src/main/res"
    if not res.is_dir():
        print(f"missing android res dir: {res}", file=sys.stderr)
        return 1

    logo = Image.open(source).convert("RGB")
    touched = 0
    for splash in sorted(res.glob("drawable*/splash.png")):
        width, height = Image.open(splash).size
        canvas = Image.new("RGB", (width, height), (255, 255, 255))
        target = round(min(width, height) * 0.30)
        small = logo.resize((target, target), Image.LANCZOS)
        canvas.paste(small, ((width - target) // 2, (height - target) // 2))
        canvas.save(splash)
        touched += 1
        print(f"{splash.relative_to(repo_root)}: {width}x{height}, logo {target}px")

    print(f"updated {touched} splash images")
    return 0


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    source = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "icon-512.png"
    raise SystemExit(main(root, source))
