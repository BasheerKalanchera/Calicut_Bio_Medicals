"""Generic Cabio Sales OS onboarding explainer video builder.

Reads a bundle directory containing `storyboard.json` (kept in the repo) and a
folder of mobile screenshots (default 390 px CSS width @ 2x = 780x1688), synthesizes
per-scene Indian English voiceover clips with edge-tts, renders blue framing/
checklist slides and framed mobile walkthrough screens with timed orange callout
boxes and tap-and-pulse animations, and assembles the final MP4 with ffmpeg.

Only storyboard.json lives in the repo (Explainer Videos plan D16). By default
screenshots are read from SHOTS_ROOT/<bundle name>, and voice clips, working
files and the draft MP4 go to DRAFTS_ROOT/<bundle name>; a finished video is
moved up to EXPLAINERS_ROOT by hand once Basheer is happy with it.

Usage:
    python scripts/build_explainer_video.py docs/explainer-storyboards/01-my-work-rep
    python scripts/build_explainer_video.py docs/explainer-storyboards/01-my-work-rep --only 01_why 10_outcome
    python scripts/build_explainer_video.py docs/explainer-storyboards/01-my-work-rep --work-dir <folder> --shots-dir <folder>
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any, Optional

import cv2
import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# =============================================================================
# Top-level settings (paths, voice, canvas & visual styling)
# =============================================================================
FFMPEG_PATH = os.environ.get("FFMPEG_PATH", r"C:\ffmpeg-7.1.1-full_build\bin\ffmpeg.exe")
FFPROBE_PATH = os.environ.get("FFPROBE_PATH", r"C:\ffmpeg-7.1.1-full_build\bin\ffprobe.exe")

FONT_REGULAR_PATH = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SEMIBOLD_PATH = r"C:\Windows\Fonts\seguisb.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\segoeuib.ttf"

EXPLAINERS_ROOT = Path(os.environ.get("EXPLAINERS_ROOT", Path.home() / "Desktop" / "Cabio" / "Explainers"))
DRAFTS_ROOT = EXPLAINERS_ROOT / "drafts"
SHOTS_ROOT = EXPLAINERS_ROOT / "screenshots"

DEFAULT_VOICE = "en-IN-NeerjaExpressiveNeural"
DEFAULT_RATE = "+12%"

CANVAS_WIDTH = 780
CANVAS_HEIGHT = 1688
FPS = 30

# Default source screenshot size: 390 px wide at 2x (780x1688)
DEFAULT_SHOT_WIDTH = 780
DEFAULT_SHOT_HEIGHT = 1688
PHONE_SCALE = 0.80
PHONE_Y = 20
FOOTER_Y = 1388

BLUE_BG = (22, 101, 216)
SLATE_BG = (239, 244, 251)
BORDER_CLR = (203, 213, 225)
WHITE = (255, 255, 255)
BULLET_DIM = (108, 154, 230)  # white at ~40 % over BLUE_BG: a bullet not yet read
DARK_TEXT = (17, 24, 39)
BODY_TEXT = (55, 65, 81)
MUTED_TEXT = (107, 114, 128)
ORANGE = (234, 88, 12)
ACCENT_BLUE = (37, 99, 235)


def resolve_binary(configured: str, fallback_name: str) -> str:
    if os.path.exists(configured):
        return configured
    found = shutil.which(fallback_name)
    if found:
        return found
    raise FileNotFoundError(f"Could not find {fallback_name} at '{configured}' or on PATH.")


def resolve_font(path: str, fallback: str) -> str:
    return path if os.path.exists(path) else fallback


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def get_audio_duration(ffprobe_bin: str, mp3_path: Path) -> float:
    res = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp3_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


@dataclass
class TimedBox:
    start_frac: float
    end_frac: float
    boxes: list[tuple[int, int, int, int]]


@dataclass
class TapAction:
    start_pt: tuple[int, int]
    end_pt: tuple[int, int]
    duration_sec: float = 0.65


@dataclass
class Scene:
    scene_id: str
    kind: str  # "intro", "why", "app", "outcome"
    kicker: str
    title: str
    voiceover: str
    body: str = ""
    bullets: list[str] = field(default_factory=list)
    # Optional: when (fraction of the scene) each bullet lights up; until then it is dimmed.
    bullet_fracs: list[float] = field(default_factory=list)
    screenshot: Optional[str] = None
    timed_boxes: list[TimedBox] = field(default_factory=list)
    tap: Optional[TapAction] = None
    pad_after: float = 0.25


@dataclass
class Storyboard:
    title: str
    footer_label: str
    output_filename: str
    voice: str
    rate: str
    source_width: int
    source_height: int
    scenes: list[Scene]


def parse_storyboard(path: Path) -> Storyboard:
    raw: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    source_size = raw.get("source_size", [DEFAULT_SHOT_WIDTH, DEFAULT_SHOT_HEIGHT])
    scenes: list[Scene] = []
    for item in raw["scenes"]:
        timed_boxes = [
            TimedBox(
                start_frac=float(tb["start_frac"]),
                end_frac=float(tb["end_frac"]),
                boxes=[tuple(int(v) for v in b) for b in tb["boxes"]],
            )
            for tb in item.get("timed_boxes", [])
        ]
        tap_raw = item.get("tap")
        tap = (
            TapAction(
                start_pt=(int(tap_raw["start_pt"][0]), int(tap_raw["start_pt"][1])),
                end_pt=(int(tap_raw["end_pt"][0]), int(tap_raw["end_pt"][1])),
                duration_sec=float(tap_raw.get("duration_sec", 0.65)),
            )
            if tap_raw
            else None
        )
        scenes.append(
            Scene(
                scene_id=item["id"],
                kind=item["kind"],
                kicker=item["kicker"],
                title=item["title"],
                voiceover=item["voiceover"],
                body=item.get("body", ""),
                bullets=list(item.get("bullets", [])),
                bullet_fracs=[float(f) for f in item.get("bullet_fracs", [])],
                screenshot=item.get("screenshot"),
                timed_boxes=timed_boxes,
                tap=tap,
                pad_after=float(item.get("pad_after", 0.25)),
            )
        )

    title = raw["title"]
    return Storyboard(
        title=title,
        footer_label=raw.get("footer_label", title),
        output_filename=raw.get("output_filename", f"{path.parent.name}.mp4"),
        voice=raw.get("voice", DEFAULT_VOICE),
        rate=raw.get("rate", DEFAULT_RATE),
        source_width=int(source_size[0]),
        source_height=int(source_size[1]),
        scenes=scenes,
    )


def phone_geometry(source_width: int, source_height: int) -> tuple[int, int, int, float]:
    """Compute centered phone frame (phone_x, phone_w, phone_h, scale) above the footer."""
    target_w = int(CANVAS_WIDTH * PHONE_SCALE)
    scale = target_w / source_width
    phone_h = int(source_height * scale)
    max_h = FOOTER_Y - PHONE_Y - 16
    if phone_h > max_h:
        scale = max_h / source_height
        target_w = int(source_width * scale)
        phone_h = int(source_height * scale)
    phone_x = (CANVAS_WIDTH - target_w) // 2
    return phone_x, target_w, phone_h, scale


def to_canvas_box(orig_box: tuple[int, int, int, int], phone_x: int, scale: float) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = orig_box
    return (
        int(phone_x + x1 * scale),
        int(PHONE_Y + y1 * scale),
        int(phone_x + x2 * scale),
        int(PHONE_Y + y2 * scale),
    )


def to_canvas_pt(orig_pt: tuple[int, int], phone_x: int, scale: float) -> tuple[int, int]:
    x, y = orig_pt
    return int(phone_x + x * scale), int(PHONE_Y + y * scale)


async def _synthesize_clip(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(text, voice, rate=rate)
    await comm.save(str(out_mp3))


def ensure_audio_clips(
    storyboard: Storyboard,
    audio_dir: Path,
    only_scenes: Optional[list[str]],
    regen_audio: bool,
) -> None:
    audio_dir.mkdir(parents=True, exist_ok=True)
    for scene in storyboard.scenes:
        if only_scenes is not None and scene.scene_id not in only_scenes:
            mp3_path = audio_dir / f"{scene.scene_id}.mp3"
            if mp3_path.exists():
                continue

        mp3_path = audio_dir / f"{scene.scene_id}.mp3"
        sig_path = audio_dir / f"{scene.scene_id}.sha256"
        sig = hashlib.sha256(
            f"{storyboard.voice}|{storyboard.rate}|{scene.voiceover}".encode("utf-8")
        ).hexdigest()

        if not regen_audio and mp3_path.exists() and sig_path.exists():
            if sig_path.read_text(encoding="utf-8").strip() == sig:
                continue

        asyncio.run(_synthesize_clip(scene.voiceover, storyboard.voice, storyboard.rate, mp3_path))
        sig_path.write_text(sig, encoding="utf-8")
        print(f"Synthesized TTS: {scene.scene_id}.mp3")


def render_blue_slide(
    scene: Scene, footer_label: str, progress: float, scene_frac: float = 1.0
) -> Image.Image:
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), BLUE_BG)
    draw = ImageDraw.Draw(img)

    bold_font = FONT_BOLD_PATH
    semi_font = resolve_font(FONT_SEMIBOLD_PATH, bold_font)
    reg_font = FONT_REGULAR_PATH

    f_kicker = load_font(bold_font, 28)
    f_title = load_font(bold_font, 62)
    f_sub = load_font(reg_font, 30)
    f_bullet = load_font(semi_font, 32)
    f_num = load_font(bold_font, 24)
    f_footer = load_font(reg_font, 24)

    x_pad = 64
    max_w = CANVAS_WIDTH - 2 * x_pad

    if scene.kind == "intro":
        y = 620
        draw.text((x_pad, y), scene.kicker, font=f_kicker, fill=(191, 219, 254))
        y += 58
        for line in wrap_text(draw, scene.title, f_title, max_w):
            draw.text((x_pad, y), line, font=f_title, fill=WHITE)
            y += 78
        y += 18
        if scene.body:
            draw.text((x_pad, y), scene.body, font=f_sub, fill=(219, 234, 254))
    else:
        y = 370 if scene.kind == "outcome" else 470
        draw.text((x_pad, y), scene.kicker, font=f_kicker, fill=(191, 219, 254))
        y += 52
        f_h = load_font(bold_font, 56)
        for line in wrap_text(draw, scene.title, f_h, max_w):
            draw.text((x_pad, y), line, font=f_h, fill=WHITE)
            y += 70
        y += 38

        for idx, bullet in enumerate(scene.bullets, start=1):
            cx, cy = x_pad + 22, y + 22
            lit = idx > len(scene.bullet_fracs) or scene_frac >= scene.bullet_fracs[idx - 1]
            ink = WHITE if lit else BULLET_DIM
            if scene.kind == "outcome":
                draw.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=ink)
                nb = draw.textbbox((0, 0), str(idx), font=f_num)
                nw, nh = nb[2] - nb[0], nb[3] - nb[1]
                draw.text((cx - nw / 2, cy - nh / 2 - 4), str(idx), font=f_num, fill=BLUE_BG)
            else:
                draw.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=ink)

            b_lines = wrap_text(draw, bullet, f_bullet, max_w - 70)
            for bl in b_lines:
                draw.text((x_pad + 62, y), bl, font=f_bullet, fill=ink)
                y += 46
            y += 28

        if scene.body:
            y += 28
            f_out_body = load_font(bold_font, 34)
            for line in wrap_text(draw, scene.body, f_out_body, max_w):
                draw.text((x_pad, y), line, font=f_out_body, fill=(219, 234, 254))
                y += 46

    draw.text((x_pad, CANVAS_HEIGHT - 76), footer_label, font=f_footer, fill=(191, 219, 254))
    bar_w = int(CANVAS_WIDTH * progress)
    if bar_w > 0:
        draw.rectangle((0, CANVAS_HEIGHT - 8, bar_w, CANVAS_HEIGHT), fill=(147, 197, 253))
    return img


def make_app_base(
    scene: Scene,
    shots_dir: Path,
    footer_label: str,
    phone_x: int,
    phone_w: int,
    phone_h: int,
) -> Image.Image:
    if not scene.screenshot:
        raise ValueError(f"Scene '{scene.scene_id}' has kind='app' but no screenshot.")

    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), SLATE_BG)

    shot = Image.open(shots_dir / scene.screenshot).convert("RGB")
    shot_resized = shot.resize((phone_w, phone_h), Image.Resampling.LANCZOS)

    mask = Image.new("L", (phone_w, phone_h), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle((0, 0, phone_w - 1, phone_h - 1), radius=24, fill=255)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        (phone_x - 2, PHONE_Y - 2, phone_x + phone_w + 2, PHONE_Y + phone_h + 2),
        radius=26,
        fill=WHITE,
        outline=BORDER_CLR,
        width=2,
    )
    img.paste(shot_resized, (phone_x, PHONE_Y), mask)

    draw.rectangle((0, FOOTER_Y, CANVAS_WIDTH, CANVAS_HEIGHT), fill=WHITE)
    draw.line((0, FOOTER_Y, CANVAS_WIDTH, FOOTER_Y), fill=BORDER_CLR, width=2)

    bold_font = FONT_BOLD_PATH
    reg_font = FONT_REGULAR_PATH

    f_kicker = load_font(bold_font, 24)
    f_title = load_font(bold_font, 38)
    f_body = load_font(reg_font, 26)
    f_foot = load_font(reg_font, 21)

    x_pad = 40
    y = FOOTER_Y + 28
    draw.text((x_pad, y), scene.kicker, font=f_kicker, fill=ORANGE)
    y += 38
    draw.text((x_pad, y), scene.title, font=f_title, fill=DARK_TEXT)
    y += 54
    for line in wrap_text(draw, scene.body, f_body, CANVAS_WIDTH - 2 * x_pad)[:3]:
        draw.text((x_pad, y), line, font=f_body, fill=BODY_TEXT)
        y += 34

    draw.text((x_pad, CANVAS_HEIGHT - 46), footer_label, font=f_foot, fill=MUTED_TEXT)
    return img


def draw_overlays(
    base_img: Image.Image,
    scene: Scene,
    t: float,
    total_dur: float,
    global_progress: float,
    phone_x: int,
    scale: float,
) -> np.ndarray:
    frame = base_img.copy()
    draw = ImageDraw.Draw(frame, "RGBA")

    frac = t / total_dur if total_dur > 0 else 0.0
    for tb in scene.timed_boxes:
        if tb.start_frac <= frac <= tb.end_frac:
            for box in tb.boxes:
                cx1, cy1, cx2, cy2 = to_canvas_box(box, phone_x, scale)
                draw.rounded_rectangle(
                    (cx1, cy1, cx2, cy2),
                    radius=12,
                    fill=(234, 88, 12, 22),
                    outline=(234, 88, 12, 240),
                    width=4,
                )

    if scene.tap is not None:
        tap_start = max(0.0, total_dur - scene.tap.duration_sec)
        if t >= tap_start:
            p = min(1.0, (t - tap_start) / scene.tap.duration_sec)
            sx, sy = to_canvas_pt(scene.tap.start_pt, phone_x, scale)
            ex, ey = to_canvas_pt(scene.tap.end_pt, phone_x, scale)
            if p < 0.55:
                u = p / 0.55
                ease = 1 - (1 - u) ** 3
                x = sx + (ex - sx) * ease
                y = sy + (ey - sy) * ease
                r = 22
                draw.ellipse(
                    (x - r, y - r, x + r, y + r),
                    fill=(100, 116, 139, 125),
                    outline=(255, 255, 255, 220),
                    width=3,
                )
            else:
                u = (p - 0.55) / 0.45
                r_pulse = 22 + 24 * u
                alpha = int(170 * (1 - u))
                draw.ellipse(
                    (ex - r_pulse, ey - r_pulse, ex + r_pulse, ey + r_pulse),
                    outline=(37, 99, 235, alpha),
                    width=4,
                )
                r_dot = 20 - 4 * np.sin(u * np.pi)
                draw.ellipse(
                    (ex - r_dot, ey - r_dot, ex + r_dot, ey + r_dot),
                    fill=(71, 85, 105, 155),
                    outline=(255, 255, 255, 235),
                    width=3,
                )

    bar_w = int(CANVAS_WIDTH * global_progress)
    if bar_w > 0:
        draw.rectangle((0, CANVAS_HEIGHT - 6, bar_w, CANVAS_HEIGHT), fill=ACCENT_BLUE)

    rgb = np.array(frame)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def build_video(
    bundle_dir: Path,
    shots_dir: Optional[Path] = None,
    output_path: Optional[Path] = None,
    only_scenes: Optional[list[str]] = None,
    regen_audio: bool = False,
    work_dir: Optional[Path] = None,
) -> Path:
    ffmpeg_bin = resolve_binary(FFMPEG_PATH, "ffmpeg")
    ffprobe_bin = resolve_binary(FFPROBE_PATH, "ffprobe")

    storyboard_path = bundle_dir / "storyboard.json"
    if not storyboard_path.exists():
        raise FileNotFoundError(f"Missing storyboard.json in {bundle_dir}")

    storyboard = parse_storyboard(storyboard_path)
    bundle_name = bundle_dir.resolve().name
    resolved_shots_dir = shots_dir or (SHOTS_ROOT / bundle_name)
    if not resolved_shots_dir.is_dir():
        raise FileNotFoundError(f"Screenshots folder not found: {resolved_shots_dir}")
    resolved_work_dir = work_dir or (DRAFTS_ROOT / bundle_name)
    audio_dir = resolved_work_dir / "audio"
    build_dir = resolved_work_dir / "build"
    final_mp4 = output_path or (resolved_work_dir / storyboard.output_filename)

    build_dir.mkdir(parents=True, exist_ok=True)
    final_mp4.parent.mkdir(parents=True, exist_ok=True)

    ensure_audio_clips(storyboard, audio_dir, only_scenes, regen_audio)

    durations: list[float] = []
    audio_durs: list[float] = []
    for scene in storyboard.scenes:
        mp3 = audio_dir / f"{scene.scene_id}.mp3"
        adur = get_audio_duration(ffprobe_bin, mp3)
        audio_durs.append(adur)
        durations.append(adur + scene.pad_after)

    total_video_dur = sum(durations)
    print(f"Total video duration: {total_video_dur:.2f}s across {len(storyboard.scenes)} scenes")

    phone_x, phone_w, phone_h, scale = phone_geometry(storyboard.source_width, storyboard.source_height)
    concat_list_path = build_dir / "concat.txt"
    segment_paths: list[Path] = []
    elapsed = 0.0

    for idx, scene in enumerate(storyboard.scenes):
        dur = durations[idx]
        n_frames = max(1, int(round(dur * FPS)))
        raw_vid = build_dir / f"{scene.scene_id}_raw.mp4"
        mux_vid = build_dir / f"{scene.scene_id}.mp4"
        mp3 = audio_dir / f"{scene.scene_id}.mp3"

        if only_scenes is not None and mux_vid.exists() and scene.scene_id not in only_scenes:
            segment_paths.append(mux_vid)
            elapsed += dur
            print(f"Reusing {scene.scene_id}: total={dur:.2f}s")
            continue

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(raw_vid), fourcc, FPS, (CANVAS_WIDTH, CANVAS_HEIGHT))

        base_app = (
            make_app_base(scene, resolved_shots_dir, storyboard.footer_label, phone_x, phone_w, phone_h)
            if scene.kind == "app"
            else None
        )

        for fi in range(n_frames):
            t = fi / FPS
            g_prog = min(1.0, (elapsed + t) / total_video_dur)
            if scene.kind == "app":
                assert base_app is not None
                bgr = draw_overlays(base_app, scene, t, dur, g_prog, phone_x, scale)
            else:
                pil_img = render_blue_slide(scene, storyboard.footer_label, g_prog, t / dur)
                bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            writer.write(bgr)

        writer.release()

        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(raw_vid),
                "-i",
                str(mp3),
                "-filter_complex",
                f"[1:a]apad=whole_dur={dur:.3f}[aout]",
                "-map",
                "0:v:0",
                "-map",
                "[aout]",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-preset",
                "medium",
                "-crf",
                "20",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "44100",
                "-t",
                f"{dur:.3f}",
                str(mux_vid),
            ],
            check=True,
            capture_output=True,
        )
        segment_paths.append(mux_vid)
        elapsed += dur
        print(f"Built {scene.scene_id}: audio={audio_durs[idx]:.2f}s, total={dur:.2f}s")

    with open(concat_list_path, "w", encoding="utf-8") as fh:
        for p in segment_paths:
            fh.write(f"file '{p.as_posix()}'\n")

    subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list_path),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(final_mp4),
        ],
        check=True,
        capture_output=True,
    )
    print(f"SUCCESS: {final_mp4} ({final_mp4.stat().st_size / (1024 * 1024):.2f} MB)")
    return final_mp4


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build an onboarding explainer MP4 from a storyboard.json and shots/ folder."
    )
    parser.add_argument(
        "bundle_dir",
        type=Path,
        help="Repo folder containing storyboard.json (its name picks the screenshots and drafts folders).",
    )
    parser.add_argument(
        "--shots-dir",
        type=Path,
        default=None,
        help="Override screenshots directory (defaults to SHOTS_ROOT/<bundle name>).",
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=None,
        help="Override drafts folder for audio/, build/ and the MP4 (defaults to DRAFTS_ROOT/<bundle name>).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Override output MP4 path (defaults to <work dir>/<output_filename>).",
    )
    parser.add_argument(
        "--only",
        nargs="*",
        default=None,
        help="Rebuild only the listed scene IDs and reuse existing segments for the rest.",
    )
    parser.add_argument(
        "--regen-audio",
        action="store_true",
        help="Force regeneration of edge-tts audio clips even if cached text matches.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    cli_args = parse_args()
    build_video(
        bundle_dir=cli_args.bundle_dir,
        shots_dir=cli_args.shots_dir,
        output_path=cli_args.output,
        only_scenes=cli_args.only,
        regen_audio=cli_args.regen_audio,
        work_dir=cli_args.work_dir,
    )
