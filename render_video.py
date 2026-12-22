"""Render 'يوم المسلم' HTML/SVG/Canvas animation to 1080x1920 MP4 via Playwright + ffmpeg."""

import argparse
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).parent
SCENE_URL = f"file://{BASE_DIR / 'scene.html'}?render=1"
AUDIO_PATH = BASE_DIR / "ambient.wav"
OUT_MP4 = BASE_DIR / "yawm_al_muslim.mp4"
PREVIEW_DIR = BASE_DIR / "previews"
PREVIEW_SHEET = BASE_DIR / "preview_sheet.jpg"

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 42.0
TOTAL_FRAMES = int(DURATION * FPS)


def wait_for_scene(page):
    page.goto(SCENE_URL, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_function("() => window.renderReady === true", timeout=15000)


def run_preview():
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    timestamps = [
        ("01_intro", 1.8),
        ("02_fajr", 7.5),
        ("03_duha", 14.2),
        ("04_dhuhr", 20.8),
        ("05_maghrib", 27.5),
        ("06_night", 33.4),
        ("07_outro", 39.5),
    ]
    saved = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        wait_for_scene(page)
        for name, t in timestamps:
            page.evaluate(f"window.renderAt({t})")
            out = PREVIEW_DIR / f"{name}.jpg"
            page.screenshot(path=str(out), type="jpeg", quality=92)
            saved.append(out)
            print(f"Captured {out.name} at t={t:.1f}s")
        browser.close()

    # Build a 4x2 contact sheet using ffmpeg (scaled neatly so we can inspect visually)
    inputs = []
    for f in saved:
        inputs += ["-i", str(f)]
    # Pad with 1 blank frame to make an even 4x2 grid
    filter_parts = [f"[{i}:v]scale=360:640[v{i}]" for i in range(len(saved))]
    filter_parts.append(f"color=c=#050812:s=360x640:d=1[blank]")
    layout = "0_0|360_0|720_0|1080_0|0_640|360_640|720_640|1080_640"
    filter_str = ";".join(filter_parts) + f";[v0][v1][v2][v3][v4][v5][v6][blank]xstack=inputs=8:layout={layout}[out]"
    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", filter_str, "-map", "[out]", "-frames:v", "1", str(PREVIEW_SHEET)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Preview contact sheet saved to {PREVIEW_SHEET}")


def run_render():
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing audio file: {AUDIO_PATH}")

    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe",
        "-vcodec", "mjpeg",
        "-framerate", str(FPS),
        "-i", "-",
        "-i", str(AUDIO_PATH),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(OUT_MP4),
    ]

    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        wait_for_scene(page)

        for frame_idx in range(TOTAL_FRAMES):
            t = frame_idx / FPS
            page.evaluate(f"window.renderAt({t:.6f})")
            jpg_bytes = page.screenshot(type="jpeg", quality=94)
            proc.stdin.write(jpg_bytes)

            if (frame_idx + 1) % 90 == 0 or frame_idx == TOTAL_FRAMES - 1:
                elapsed = time.time() - t0
                fps_rate = (frame_idx + 1) / max(0.01, elapsed)
                print(f"Rendered {frame_idx + 1}/{TOTAL_FRAMES} ({t:.1f}s/{DURATION:.0f}s) - {fps_rate:.1f} fps", flush=True)

        browser.close()

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        print(stderr, file=sys.stderr)
        raise RuntimeError(f"ffmpeg failed with exit code {rc}")

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SUCCESS: {OUT_MP4} ({size_mb:.2f} MB) rendered in {time.time() - t0:.1f}s")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Render keyframe preview sheet")
    parser.add_argument("--render", action="store_true", help="Render full 42s 1080x1920 MP4")
    args = parser.parse_args()
    if args.preview:
        run_preview()
    elif args.render:
        run_render()
    else:
        parser.error("Specify --preview or --render")


if __name__ == "__main__":
    main()
