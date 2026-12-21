"""Loop formats (Rolland, 2026-12-21). Both are ~4.3 s so viewers watch them on a loop.

typed         The headline (first paragraph of the text) is on screen from frame 1.
              The rest types in, character by character, with a cursor, and is all
              there for the last ~0.6 s. Too much to read in one pass, so people loop.
              Studied from maria.wendt DhLLL9ppj6I.
caption-loop  Only the headline is on screen, promising information, and a hand-drawn
              arrow draws itself down toward the caption, which holds the information.
              Reading the caption keeps the reel looping. Studied from maria.wendt
              Dg-TN2pRers (54K plays, 302 comments).

Both can cut to a second clip halfway (both examples do).
"""
from __future__ import annotations

import math
import os
import re
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw

from . import render as R

LOOP_SECONDS = 4.3
FPS = 30
TYPE_START = 0.35       # s: typing starts
HOLD_END = 0.6          # s: everything visible for the end of the loop
FORMATS = ["classic", "typed", "caption-loop"]


def split_text(text: str) -> tuple[str, list[str]]:
    """First paragraph = headline; every other non-empty line = a typed line."""
    paras = [p.strip() for p in text.strip().split("\n\n") if p.strip()]
    head = paras[0] if paras else ""
    rest = [l.strip() for p in paras[1:] for l in p.split("\n") if l.strip()]
    return head, rest


def tokens(s: str) -> list[str]:
    return re.findall(R.EMOJI_RE.pattern + r"|.", s, flags=re.S)


def _typed_frames(text: str, style: str, dur: float, outdir: str) -> dict:
    font, size, lines, line_h, top = R.layout(text, style)
    head, _ = split_text(text)
    # which laid-out lines belong to the headline (first paragraph)?
    head_font_lines = []
    for par in head.split("\n"):
        head_font_lines += R.wrap_paragraph(par.strip(), font, size, R.MAX_TEXT_W)
    n_head = len(head_font_lines)
    body = [(i, tokens(l)) for i, l in enumerate(lines) if i >= n_head and l]
    total = sum(len(t) for _, t in body)
    window = max(0.5, dur - TYPE_START - HOLD_END)
    n = int(round(dur * FPS))
    info = None
    for f in range(n):
        t = f / FPS
        k = total if t >= dur - HOLD_END else max(0, min(total, int((t - TYPE_START) / window * total)))
        shown = [l if i < n_head or not l else "" for i, l in enumerate(lines)]
        left, cursor_line = k, None
        for i, toks in body:
            take = min(left, len(toks))
            shown[i] = "".join(toks[:take]).rstrip()
            left -= take
            if take < len(toks):
                cursor_line = i
                break
        if cursor_line is not None and (f // 8) % 2 == 0:
            shown[cursor_line] = shown[cursor_line] + "|"
        img, inf = R.draw_layout(font, size, lines, line_h, top, style, shown=shown)
        info = info or inf
        img.save(os.path.join(outdir, f"{f:04d}.png"))
    _, full_info = R.draw_layout(font, size, lines, line_h, top, style)
    full_info.update(typed_chars=total, chars_per_s=round(total / window, 1))
    return full_info


def _arrow_points(y0: int, y1: int, steps: int = 60) -> list[tuple[float, float]]:
    """A slightly wobbly hand-drawn line down the left-center of the frame."""
    x0 = R.W * 0.30
    pts = []
    for i in range(steps + 1):
        u = i / steps
        x = x0 + 26 * math.sin(u * math.pi * 1.3) - 10 * u
        pts.append((x, y0 + (y1 - y0) * u))
    return pts


def _caption_frames(text: str, style: str, dur: float, outdir: str) -> dict:
    base, info = R.text_layer(text, style)
    y0 = int(info["bottom_px"]) + 70
    y1 = int(R.H * 0.70)
    pts = _arrow_points(y0, y1)
    draw_s, draw_e = 0.25, 1.15
    n = int(round(dur * FPS))
    for f in range(n):
        t = f / FPS
        u = 0 if t < draw_s else min(1.0, (t - draw_s) / (draw_e - draw_s))
        img = base.copy()
        d = ImageDraw.Draw(img)
        k = max(2, int(len(pts) * u))
        seg = pts[:k]
        if u > 0:
            for w, col in ((30, (0, 0, 0, 200)), (18, (255, 255, 255, 255))):
                d.line(seg, fill=col, width=w, joint="curve")
                ex, ey = seg[-1]
                d.ellipse((ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2), fill=col)
            if u >= 1:
                ex, ey = pts[-1]
                for w, col in ((30, (0, 0, 0, 200)), (18, (255, 255, 255, 255))):
                    for dx in (-70, 70):
                        d.line([(ex + dx, ey - 75), (ex, ey)], fill=col, width=w, joint="curve")
                        d.ellipse((ex + dx - w / 2, ey - 75 - w / 2, ex + dx + w / 2, ey - 75 + w / 2), fill=col)
        img.save(os.path.join(outdir, f"{f:04d}.png"))
    info.update(arrow_from=y0, arrow_to=y1)
    return info


def render_loop(fmt: str, clip: str, text: str, style: str, out: str, start: float = 0.0,
                clip2: str | None = None, start2: float = 0.0, duration: float = LOOP_SECONDS) -> dict:
    tmp = tempfile.mkdtemp(prefix="loop_")
    try:
        if fmt == "typed":
            info = _typed_frames(text, style, duration, tmp)
        elif fmt == "caption-loop":
            info = _caption_frames(text, style, duration, tmp)
        else:
            raise ValueError(fmt)
        half = round(duration / 2, 3)
        vfit = (f"scale={R.W}:{R.H}:force_original_aspect_ratio=increase,crop={R.W}:{R.H},"
                f"setsar=1,fps={FPS},format=yuv420p")
        cmd = ["ffmpeg", "-y", "-v", "error"]
        if clip2:
            cmd += ["-ss", f"{start:.3f}", "-t", f"{half:.3f}", "-i", clip,
                    "-ss", f"{start2:.3f}", "-t", f"{duration - half:.3f}", "-i", clip2]
            bg = f"[0:v]{vfit}[a];[1:v]{vfit}[b];[a][b]concat=n=2:v=1:a=0[bg]"
            txt_i, aud_i = 2, 3
        else:
            cmd += ["-ss", f"{start:.3f}", "-t", f"{duration:.3f}", "-i", clip]
            bg = f"[0:v]{vfit}[bg]"
            txt_i, aud_i = 1, 2
        cmd += ["-framerate", str(FPS), "-i", os.path.join(tmp, "%04d.png"),
                "-f", "lavfi", "-t", f"{duration:.3f}", "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", f"{bg};[bg][{txt_i}:v]overlay=0:0:format=auto,format=yuv420p[v]",
                "-map", "[v]", "-map", f"{aud_i}:a", "-t", f"{duration:.3f}",
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-profile:v", "high",
                "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    p = R.probe(out)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    info.update({"format": fmt, "duration": float(p["format"]["duration"]), "width": v["width"],
                 "height": v["height"], "codec": v["codec_name"], "fps": v["r_frame_rate"],
                 "bytes": os.path.getsize(out), "words": R.word_count(text), "style": style,
                 "start": start, "two_clips": bool(clip2)})
    return info
