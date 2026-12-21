"""Render a Daily Text Reel locally with Pillow (text layer) and ffmpeg (video).

Format: 1080x1920, 30 fps, H.264, one block of text on screen the whole time,
over muted B-roll. Text stays below the top 14% and above the bottom 35%.

Styles:
  box      black text on white rounded boxes that hug each line (TikTok look),
           starts at 46px, block top at 17%.
  outline  white text with a black outline, starts at 52px.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
W, H = 1080, 1920
SAFE_TOP = int(H * 0.14)          # 268.8 -> text never above this
SAFE_BOTTOM = int(H * 0.65)       # bottom 35% kept clear
MAX_TEXT_W = 920                  # px, line width limit
_EB = "[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF]"
EMOJI_RE = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})|"
    f"(?:{_EB}\uFE0F?[\U0001F3FB-\U0001F3FF]?(?:\u200D{_EB}\uFE0F?[\U0001F3FB-\U0001F3FF]?)*)"
)

STYLES = {
    "box": {"size": 46, "weight": 600, "top_frac": 0.17, "line_gap": 1.5},
    "outline": {"size": 52, "weight": 700, "top_frac": None, "line_gap": 1.24, "word_space": 9},
}


def reel_length(words: int) -> float:
    """words x 0.3 + 3 s, kept between 7 and 15."""
    return max(7.0, min(15.0, round(words * 0.3 + 3, 1)))


def word_count(text: str) -> int:
    return len([w for w in EMOJI_RE.sub(" ", text).split() if re.search(r"\w", w)])


# ---------------------------------------------------------------- fonts
_font_cache: dict = {}


def text_font(size: int, weight: int) -> ImageFont.FreeTypeFont:
    key = ("t", size, weight)
    if key not in _font_cache:
        try:
            f = ImageFont.truetype(str(FONTS / "TikTokSans.ttf"), size,
                                   layout_engine=ImageFont.Layout.RAQM)
            f.set_variation_by_axes([36, 100, weight, 0])  # opsz, wdth, wght, slnt
        except Exception:
            f = ImageFont.truetype(str(FONTS / "Montserrat.ttf"), size,
                                   layout_engine=ImageFont.Layout.RAQM)
            f.set_variation_by_axes([weight])
        _font_cache[key] = f
    return _font_cache[key]


def emoji_font() -> ImageFont.FreeTypeFont:
    if "e" not in _font_cache:
        _font_cache["e"] = ImageFont.truetype(str(FONTS / "NotoColorEmoji.ttf"), 109)
    return _font_cache["e"]


def emoji_image(ch: str, px: int) -> Image.Image:
    f = emoji_font()
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    bbox = im.getbbox() or (0, 0, 1, 1)
    im = im.crop(bbox)
    scale = px / max(im.height, 1)
    return im.resize((max(1, int(im.width * scale)), px), Image.LANCZOS)


# ---------------------------------------------------------------- layout
def runs(s: str):
    """Split a string into ('t', text) and ('e', emoji) runs."""
    out, pos = [], 0
    for m in EMOJI_RE.finditer(s):
        if m.start() > pos:
            out.append(("t", s[pos:m.start()]))
        out.append(("e", m.group()))
        pos = m.end()
    if pos < len(s):
        out.append(("t", s[pos:]))
    return out


WORD_SPACE = {"v": 0}  # extra px per space (outline style needs air between words)


def tlen(val: str, font) -> float:
    return font.getlength(val) + val.count(" ") * WORD_SPACE["v"]


def measure(s: str, font, size: int) -> int:
    w = 0
    for kind, val in runs(s):
        if kind == "t":
            w += tlen(val, font)
        else:
            w += int(size * 1.15) + 4
    return int(w)


def wrap_paragraph(par: str, font, size: int, maxw: int) -> list[str]:
    words = par.split()
    lines, cur = [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and measure(trial, font, size) > maxw:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    # never end a line on a number/amount: keep "$8 flips" together
    for i in range(len(lines) - 1):
        ws = lines[i].split()
        if len(ws) >= 3 and re.match(r"^[$~]?\d", ws[-1]):
            moved = ws[-1] + " " + lines[i + 1]
            if measure(moved, font, size) <= maxw:
                lines[i] = " ".join(ws[:-1]); lines[i + 1] = moved
    # no single word alone on the last line: pull one word down
    real_words = [w for w in lines[-1].split() if not EMOJI_RE.fullmatch(w)] if lines else []
    if len(lines) >= 2 and len(real_words) <= 1:
        prev = lines[-2].split()
        if len(prev) >= 3:
            moved = " ".join([prev[-1], lines[-1]])
            if measure(moved, font, size) <= maxw:
                lines[-2] = " ".join(prev[:-1])
                lines[-1] = moved
    return lines


def layout(text: str, style: str):
    cfg = STYLES[style]
    WORD_SPACE["v"] = cfg.get("word_space", 0)
    size = cfg["size"]
    region_h = SAFE_BOTTOM - SAFE_TOP
    while size >= 30:
        font = text_font(size, cfg["weight"])
        lines: list[str] = []
        for par in text.strip().split("\n"):
            if par.strip():
                lines.extend(wrap_paragraph(par.strip(), font, size, MAX_TEXT_W))
            else:
                lines.append("")
        line_h = int(size * cfg["line_gap"])
        block_h = line_h * len(lines)
        if cfg["top_frac"] is not None:
            top = int(H * cfg["top_frac"])
            fits = top + block_h <= SAFE_BOTTOM
        else:
            top = SAFE_TOP + max(0, (region_h - block_h) // 2 - int(region_h * 0.08))
            top = max(SAFE_TOP, top)
            fits = block_h <= region_h
        if fits:
            return font, size, lines, line_h, top
        size -= 2
    raise ValueError("text too long to fit the safe area")


def draw_line(img: Image.Image, x: int, y: int, s: str, font, size: int, fill, stroke=0, emoji=True):
    d = ImageDraw.Draw(img)
    cx = x
    asc, desc = font.getmetrics()
    for kind, val in runs(s):
        if kind == "t":
            for j, part in enumerate(val.split(" ")):
                if j:
                    cx += font.getlength(" ") + WORD_SPACE["v"]
                if part:
                    d.text((cx, y), part, font=font, fill=fill, stroke_width=stroke,
                           stroke_fill=(0, 0, 0, 255))
                    cx += font.getlength(part)
        else:
            px = int(size * 1.15)
            if not emoji:
                cx += px + 4
                continue
            em = emoji_image(val, px)
            ey = y + (asc - px) // 2 + int(size * 0.12)
            img.alpha_composite(em, (int(cx) + 2, max(0, ey)))
            cx += px + 4


def text_layer(text: str, style: str) -> tuple[Image.Image, dict]:
    font, size, lines, line_h, top = layout(text, style)
    return draw_layout(font, size, lines, line_h, top, style)


def draw_layout(font, size, lines, line_h, top, style, shown=None) -> tuple[Image.Image, dict]:
    """Draw already-laid-out lines. `shown` (optional) replaces each line's text with the part
    visible in this frame (same positions, so nothing jumps while text types in)."""
    full = lines
    lines = shown if shown is not None else lines
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    asc, desc = font.getmetrics()
    if style == "box":
        pad_x, pad_y, radius = int(size * 0.42), int(size * 0.22), int(size * 0.36)
        d = ImageDraw.Draw(img)
        widths = [measure(l, font, size) for l in lines]
        fullw = [measure(l, font, size) for l in full]
        rects = []
        for i, (l, w) in enumerate(zip(lines, widths)):
            if not l:
                rects.append(None)
                continue
            y = top + i * line_h
            x0 = (W - fullw[i]) // 2 - pad_x
            y0 = y - (line_h - (asc + desc)) // 2 + int(size * 0.02)
            rects.append((x0, y0, x0 + w + 2 * pad_x, y0 + line_h + 1))
        for r in rects:
            if r:
                d.rounded_rectangle(r, radius=radius, fill=(255, 255, 255, 255))
        for i, (l, w) in enumerate(zip(lines, widths)):
            if l:
                draw_line(img, (W - fullw[i]) // 2, top + i * line_h, l, font, size, (0, 0, 0, 255))
        bottom = max([r[3] for r in rects if r] or [top])
        first_top = min([r[1] for r in rects if r] or [top])
    else:
        stroke = max(3, round(size * 0.065))
        for pass_ in ("stroke", "fill"):
            for i, l in enumerate(lines):
                if l:
                    w = measure(full[i], font, size)
                    draw_line(img, (W - w) // 2, top + i * line_h, l, font, size,
                              (0, 0, 0, 255) if pass_ == "stroke" else (255, 255, 255, 255),
                              stroke=stroke if pass_ == "stroke" else 0,
                              emoji=(pass_ == "fill"))
        first_top = top - stroke
        bottom = top + len(lines) * line_h
    info = {"font_px": size, "lines": lines, "top_px": first_top, "bottom_px": bottom,
            "safe": first_top >= SAFE_TOP and bottom <= SAFE_BOTTOM}
    return img, info


# ---------------------------------------------------------------- video
def probe(path: str) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json",
                          "-show_format", "-show_streams", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def render(clip: str, text: str, style: str, out: str, start: float = 0.0,
           duration: float | None = None, music: str | None = None,
           music_start: float = 0.0) -> dict:
    """Trim clip, cover-crop to 1080x1920 @30fps, mute it, lay text on top.

    music=None -> silent stereo track (SAVE mode: Rolland adds the trending
    sound in the app). music=path -> licensed track mixed in (AUTO-POST mode).
    """
    if duration is None:
        duration = reel_length(word_count(text))
    layer, info = text_layer(text, style)
    out = str(out)
    png = out + ".text.png"
    layer.save(png)
    vf = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"setsar=1,fps=30,format=yuv420p[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{duration:.3f}",
           "-i", clip, "-loop", "1", "-t", f"{duration:.3f}", "-i", png]
    if music:
        cmd += ["-ss", f"{music_start:.3f}", "-t", f"{duration:.3f}", "-i", music]
        afilter = ["-map", "2:a", "-af", f"afade=t=out:st={max(0, duration - 1):.2f}:d=1"]
    else:
        cmd += ["-f", "lavfi", "-t", f"{duration:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        afilter = ["-map", "2:a"]
    cmd += ["-filter_complex", vf, "-map", "[v]", *afilter,
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-profile:v", "high",
            "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", "-shortest", out]
    subprocess.run(cmd, check=True)
    p = probe(out)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    info.update({"duration": float(p["format"]["duration"]), "width": v["width"],
                 "height": v["height"], "codec": v["codec_name"],
                 "fps": v["r_frame_rate"], "bytes": os.path.getsize(out),
                 "words": word_count(text), "style": style, "start": start})
    os.remove(png)
    return info


def frames(video: str, outdir: str, times=None) -> list[str]:
    """Grab check frames (first second, middle, end) for the visual review."""
    d = float(probe(video)["format"]["duration"])
    times = times or [0.5, d / 2, max(0, d - 0.4)]
    os.makedirs(outdir, exist_ok=True)
    paths = []
    for i, t in enumerate(times):
        p = os.path.join(outdir, f"check_{i}_{t:.1f}s.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", video,
                        "-frames:v", "1", "-q:v", "3", p], check=True)
        paths.append(p)
    return paths


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("clip"); ap.add_argument("out")
    ap.add_argument("--text-file", required=True)
    ap.add_argument("--style", choices=list(STYLES), default="box")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--music")
    a = ap.parse_args()
    res = render(a.clip, Path(a.text_file).read_text(), a.style, a.out, a.start,
                 a.duration, a.music)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["safe"] else 2)
