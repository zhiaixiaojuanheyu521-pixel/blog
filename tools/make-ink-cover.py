#!/usr/bin/env python3
"""
水墨风文章封面生成器
给每篇文章生成一张 1920x640 (3:1) 的黑白水墨封面：
  宣纸底 + 远山 + 明月 + 墨树 + 人物剪影 + 淡墨飞白

用法:
    python3 tools/make-ink-cover.py            # 给所有文章生成
    python3 tools/make-ink-cover.py 某篇slug    # 只生成一篇
"""
import hashlib
import os
import random
import sys
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "source" / "_posts"
OUT = ROOT / "source" / "img" / "covers"
W, H = 1920, 640

PAPER = "#f4f1e8"
INK = "#1a1a1a"


def seed_of(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)


def mountain(rng, base_y, amp, peaks, w=W):
    """生成一条山脊路径（left→right），用于水墨远山"""
    pts = [(0, base_y)]
    step = w / peaks
    for i in range(peaks + 1):
        x = i * step + rng.uniform(-step * .2, step * .2)
        y = base_y - rng.uniform(.35, 1.0) * amp
        pts.append((x, y))
        # 山峰之间加个低谷
        if i < peaks:
            pts.append((x + step * .5, base_y - rng.uniform(0, .25) * amp))
    pts.append((w, base_y))
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f} " + " ".join(
        f"L{x:.0f} {y:.0f}" for x, y in pts[1:]) + f" L{w} {H} L0 {H} Z"
    return d


def figure(x, y_scale, flip=False):
    """背影人物剪影（长发 + 长裙），返回 SVG 片段。
    以 (0,0) 为脚底，向上 900 单位。"""
    s = y_scale
    return f'''
  <g transform="translate({x:.0f},{Y0 - 798*s:.0f}) scale({s:.3f})" opacity="0.93">
    <g fill="{INK}">
      <path d="M250 60
        C 224 60, 208 78, 208 104
        C 208 128, 202 150, 190 172
        C 172 204, 150 236, 132 276
        C 114 316, 100 358, 92 402
        C 88 426, 88 448, 92 466
        C 102 450, 110 430, 118 408
        C 128 380, 138 352, 148 326
        C 140 366, 134 408, 134 444
        C 146 410, 158 372, 168 336
        C 178 300, 186 268, 190 240
        L 310 240
        C 314 268, 322 300, 332 336
        C 342 372, 354 410, 366 444
        C 366 408, 360 366, 352 326
        C 362 352, 372 380, 382 408
        C 390 430, 398 450, 408 466
        C 412 448, 412 426, 408 402
        C 400 358, 386 316, 368 276
        C 350 236, 328 204, 310 172
        C 298 150, 292 128, 292 104
        C 292 78, 276 60, 250 60 Z"/>
      <path d="M238 226 L 262 226 L 264 248
        C 286 254, 302 266, 310 284
        C 304 312, 292 338, 284 362
        C 280 374, 278 386, 278 398
        C 290 424, 302 456, 310 492
        C 322 542, 330 600, 334 660
        C 337 706, 336 748, 332 786
        C 316 794, 292 798, 268 798
        C 246 798, 224 794, 208 786
        C 204 748, 203 706, 206 660
        C 210 600, 218 542, 230 492
        C 238 456, 250 424, 262 398
        C 262 386, 260 374, 256 362
        C 248 338, 236 312, 230 284
        C 238 266, 254 254, 236 248 Z"/>
      <path d="M262 396 L 286 396 L 288 414 L 260 414 Z" fill="{PAPER}"/>
    </g>
    <g stroke="{PAPER}" stroke-width="3" fill="none" opacity="0.7" stroke-linecap="round">
      <path d="M216 130 C 196 180, 170 230, 140 300"/>
      <path d="M232 120 C 214 170, 190 220, 166 280"/>
      <path d="M284 130 C 304 180, 330 230, 360 300"/>
      <path d="M268 120 C 286 170, 310 220, 334 280"/>
    </g>
  </g>'''


def cover_svg(slug, title):
    rng = random.Random(seed_of(slug))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']

    # 宣纸底
    parts.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

    # 月亮
    mx = rng.uniform(150, 620)
    my = rng.uniform(110, 230)
    mr = rng.uniform(72, 112)
    parts.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr:.0f}" fill="#e8e4d6" opacity="0.95"/>')
    parts.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr:.0f}" fill="none" stroke="#c9c3b2" stroke-width="2"/>')

    # 远山（三层，越近越深）
    parts.append(f'<path d="{mountain(rng, H*0.62, 150, rng.randint(5,8))}" fill="{INK}" opacity="0.10"/>')
    parts.append(f'<path d="{mountain(rng, H*0.76, 190, rng.randint(5,8))}" fill="{INK}" opacity="0.18"/>')
    parts.append(f'<path d="{mountain(rng, H*0.92, 220, rng.randint(4,7))}" fill="{INK}" opacity="0.30"/>')

    # 云雾带
    for _ in range(rng.randint(1, 3)):
        yy = rng.uniform(H*0.60, H*0.92)
        parts.append(
            f'<rect x="0" y="{yy:.0f}" width="{W}" height="{rng.uniform(20,60):.0f}" '
            f'fill="{PAPER}" opacity="0.55"/>')

    # 人物剪影
    right = rng.random() < 0.62
    fx = rng.uniform(1560, 1740) if right else rng.uniform(180, 360)
    fy = H - 40
    parts.append(figure(fx, 0.66, flip=False))

    # 墨点飞白
    for _ in range(rng.randint(14, 30)):
        cx = rng.uniform(0, W)
        cy = rng.uniform(0, H)
        r = rng.uniform(1.5, 7)
        parts.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.1f}" fill="{INK}" opacity="{rng.uniform(.05,.22):.2f}"/>')

    # 题字条（竖排的墨块，模仿题跋）
    bx = rng.choice([60, W - 90])
    parts.append(f'<rect x="{bx}" y="70" width="10" height="{rng.randint(120,200)}" fill="{INK}" opacity="0.30"/>')

    # 印章
    sx = W - 150 if right else 90
    parts.append(f'<rect x="{sx}" y="{H-120}" width="52" height="52" rx="4" '
                 f'fill="none" stroke="{INK}" stroke-width="3" opacity="0.55"/>')
    parts.append(f'<rect x="{sx+14}" y="{H-106}" width="24" height="24" fill="{INK}" opacity="0.35"/>')

    parts.append('</svg>')
    return "".join(parts)


def main():
    global Y0
    only = sys.argv[1] if len(sys.argv) > 1 else None
    OUT.mkdir(parents=True, exist_ok=True)
    posts = sorted(POSTS.glob("*.md"))
    done = 0
    for p in posts:
        global Y0
        Y0 = H - 40
        slug = p.stem
        if only and slug != only:
            continue
        svg = cover_svg(slug, slug)
        png = OUT / f"{slug}.png"
        webp = OUT / f"{slug}.webp"
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(png),
                         output_width=W, output_height=H)
        Image.open(png).convert("RGB").save(webp, "WEBP", quality=88, method=6)
        png.unlink()
        done += 1
        print(f"  ✅ {slug}.webp  ({webp.stat().st_size/1024:.0f} KB)")
    print(f"\n共生成 {done} 张封面 → source/img/covers/")


if __name__ == "__main__":
    Y0 = 0  # 由 main 前设定，这里先占位
    main()
