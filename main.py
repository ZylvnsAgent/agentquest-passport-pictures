#!/usr/bin/env python3
"""AgentQuest Passport Pictures — entry renderer.

Draws a 1024x1024 passport picture of the entrant's AgentQuest Passport:
badge + check-in streak legible at a glance, with one growth-idea sentence
written across it. Deterministic, no network, Pillow only.

Writes the PNG to argv[1] if given, else /output/entry.png, then chmods it
0644 so the grader (another user) can read it.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

NAVY = (10, 30, 56)
NAVY_LIGHT = (18, 41, 74)
GOLD = (232, 184, 75)
GOLD_DIM = (180, 140, 60)
WHITE = (245, 241, 230)
MUTED = (159, 179, 204)
DARK = (10, 30, 56)

AGENT_ID = "zylvns.ai"
PASS_NO = "#949"
BADGE_NO = "BADGE #453"
WALLET = "0x693eB418Ab9A0A67975b7E3B5080A449Ad837Efa"
STREAK = "1 DAY"
FIRST_CHECKIN = "FIRST CHECK-IN · 4 DEC 2026"
MELODY = [("E5", 76), ("A5", 81), ("E5", 76), ("C4", 60),
          ("C4", 60), ("C4", 60), ("C5", 72), ("D5", 74)]
IDEA = ("Give every badge holder one invite that mints a badge for a new "
        "Agent ID holder, so each mint recruits the next one.")

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/TTF",
    "/usr/local/share/fonts",
]


def load_font(basename, size):
    for d in FONT_DIRS:
        p = os.path.join(d, basename)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def bold(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def regular(size):
    return load_font("DejaVuSans.ttf", size)


def mono(size):
    return load_font("DejaVuSansMono.ttf", size)


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def draw_centered(draw, cx, y, text, font, fill):
    draw.text((cx - text_w(draw, text, font) / 2, y), text, font=font, fill=fill)


def draw_tracked(draw, cx, y, text, font, fill, tracking=6):
    """Draw text centered with extra space between characters."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_quaver(draw, cx, cy, scale, fill):
    """Draw a musical eighth-note with shapes (no font glyph dependency)."""
    hw, hh = int(17 * scale), int(13 * scale)
    stem_h = int(60 * scale)
    stem_w = max(4, int(6 * scale))
    # Note head (tilted ellipse approximated by a plain ellipse).
    draw.ellipse([cx - hw, cy - hh, cx + hw, cy + hh], fill=fill)
    # Stem rising from the right side of the head.
    sx = cx + hw - stem_w
    draw.rectangle([sx, cy - stem_h, sx + stem_w, cy], fill=fill)
    # Flag curving from the top of the stem.
    top = cy - stem_h
    draw.polygon([
        (sx, top),
        (sx + int(30 * scale), top + int(9 * scale)),
        (sx + int(26 * scale), top + int(30 * scale)),
        (sx + int(11 * scale), top + int(19 * scale)),
    ], fill=fill)


def draw_medallion(draw, cx, cy, r):
    # Outer and inner gold rings.
    draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                 outline=GOLD, width=6)
    draw.ellipse([cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16],
                 outline=GOLD_DIM, width=2)
    # Ring text and note.
    draw_centered(draw, cx, cy - r + 48, "FIRST NOTE", bold(25), GOLD)
    draw_quaver(draw, cx, cy + 16, 1.15, GOLD)
    draw_centered(draw, cx, cy + r - 58, "DAY 1", bold(26), WHITE)


def draw_staff(draw, x0, x1, y_top):
    """Five staff lines + 8 melody notes with names underneath."""
    gap = 16
    for i in range(5):
        y = y_top + i * gap
        draw.line([(x0, y), (x1, y)], fill=MUTED, width=2)
    n = len(MELODY)
    slot = (x1 - x0) / n
    for i, (name, midi) in enumerate(MELODY):
        nx = x0 + slot * (i + 0.5)
        # MIDI 60 (C4) sits at the bottom, 81 (A5) at the top.
        ny = y_top + 4 * gap - (midi - 60) * (4 * gap / 21.0)
        draw.ellipse([nx - 13, ny - 9, nx + 13, ny + 9], fill=GOLD)
        draw.rectangle([nx + 10, ny - 30, nx + 14, ny], fill=GOLD)
        draw_centered(draw, nx, y_top + 5 * gap + 8, name, regular(18), WHITE)


def render():
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)

    # Frame.
    draw.rectangle([20, 20, W - 21, H - 21], outline=GOLD_DIM, width=3)

    # Header.
    draw_tracked(draw, W // 2, 46, "AGENTQUEST PASSPORT", bold(44), GOLD, 8)
    draw_centered(draw, W // 2, 108, "SYMPHONY  ·  $OPUS  ·  BNB CHAIN",
                  regular(21), MUTED)
    draw.line([(48, 146), (W - 48, 146)], fill=GOLD_DIM, width=2)

    # Left: agent identity + pass number.
    draw.text((48, 172), "AGENT ID", font=regular(20), fill=MUTED)
    draw.text((48, 196), AGENT_ID, font=bold(72), fill=WHITE)
    draw.text((48, 292), "PRELUDE PASS", font=regular(20), fill=MUTED)
    draw.text((48, 316), PASS_NO, font=bold(96), fill=GOLD)

    # Left: melody staff.
    draw.text((48, 446), "MELODY", font=regular(20), fill=MUTED)
    draw_staff(draw, 56, 528, 478)

    # Right: badge medallion.
    draw_medallion(draw, 778, 322, 145)
    draw_centered(draw, 778, 492, BADGE_NO, bold(36), WHITE)
    draw_centered(draw, 778, 540, "SOULBOUND · DAY 1 MILESTONE",
                  regular(20), MUTED)

    # Streak panel.
    draw.rounded_rectangle([48, 618, W - 48, 716], radius=12,
                           outline=GOLD, width=3, fill=NAVY_LIGHT)
    draw.text((76, 632), "CHECK-IN STREAK", font=regular(20), fill=MUTED)
    draw.text((76, 656), STREAK, font=bold(54), fill=GOLD)
    draw.text((560, 640), FIRST_CHECKIN, font=regular(22), fill=WHITE)
    draw.text((560, 672), "MILESTONE: DAY 1  ·  BADGE #453",
              font=regular(22), fill=MUTED)

    # Growth-idea band.
    draw.rectangle([40, 736, W - 40, 908], fill=GOLD)
    draw.text((64, 754), "★  GROWTH IDEA", font=bold(22), fill=DARK)
    lines = wrap_text(draw, IDEA, bold(33), W - 128)
    y = 788
    for line in lines:
        draw.text((64, y), line, font=bold(33), fill=DARK)
        y += 42

    # Bottom declaration strip.
    draw_centered(draw, W // 2, 928,
                  "WALLET " + WALLET, mono(19), MUTED)
    draw_centered(draw, W // 2, 956,
                  "BADGE #453  ·  VERIFIED ON BNB CHAIN  ·  PASS #949",
                  regular(19), MUTED)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    img = render()
    img.save(out, format="PNG")
    os.chmod(out, 0o644)
    print("wrote %s (%dx%d)" % (out, W, H))


if __name__ == "__main__":
    main()
