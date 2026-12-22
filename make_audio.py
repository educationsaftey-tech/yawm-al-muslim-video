"""Generate a serene, respectful ambient nature soundscape for the 'يوم المسلم' animation."""

import math
import struct
import wave
from pathlib import Path
import random

SAMPLE_RATE = 44100
DURATION = 42.0
NUM_SAMPLES = int(SAMPLE_RATE * DURATION)
OUT_PATH = Path(__file__).parent / "ambient.wav"


def clamp(x: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def main() -> None:
    rng = random.Random(42)
    left = [0.0] * NUM_SAMPLES
    right = [0.0] * NUM_SAMPLES

    # 1. Gentle undulating breeze (filtered pink-ish noise, panned softly)
    b_l = [0.0] * 3
    b_r = [0.0] * 3
    lp_l = 0.0
    lp_r = 0.0
    for i in range(NUM_SAMPLES):
        t = i / SAMPLE_RATE
        # Slow breath envelope so the air feels alive
        swell_l = 0.65 + 0.35 * math.sin(2.0 * math.pi * t / 11.0)
        swell_r = 0.65 + 0.35 * math.sin(2.0 * math.pi * t / 11.0 + 1.4)
        # Slightly warmer breeze at dawn and night
        wl = rng.uniform(-1.0, 1.0)
        wr = rng.uniform(-1.0, 1.0)

        b_l[0] = 0.997 * b_l[0] + wl * 0.029
        b_l[1] = 0.985 * b_l[1] + wl * 0.032
        b_l[2] = 0.950 * b_l[2] + wl * 0.048
        raw_l = b_l[0] + b_l[1] + b_l[2]

        b_r[0] = 0.997 * b_r[0] + wr * 0.029
        b_r[1] = 0.985 * b_r[1] + wr * 0.032
        b_r[2] = 0.950 * b_r[2] + wr * 0.048
        raw_r = b_r[0] + b_r[1] + b_r[2]

        # Low-pass smoothing for silky breeze without hiss
        alpha = 0.035
        lp_l += alpha * (raw_l - lp_l)
        lp_r += alpha * (raw_r - lp_r)

        left[i] += lp_l * 0.16 * swell_l
        right[i] += lp_r * 0.16 * swell_r

    # 2. Very soft warm harmonic resonance at scene transitions (glass/water-drop feel)
    # Using gentle pure sine + soft octave + fifth, very quiet & meditative
    def add_chime(start_t: float, base_freq: float, amp: float = 0.085, dur: float = 3.8, pan: float = 0.0):
        start_idx = int(start_t * SAMPLE_RATE)
        length = int(dur * SAMPLE_RATE)
        pan_l = math.cos((pan + 1.0) * math.pi * 0.25)
        pan_r = math.sin((pan + 1.0) * math.pi * 0.25)
        for k in range(length):
            idx = start_idx + k
            if idx >= NUM_SAMPLES:
                break
            dt = k / SAMPLE_RATE
            attack = 1.0 - math.exp(-dt * 14.0)
            decay = math.exp(-dt * 1.15)
            env = attack * decay
            # Pure fundamental + whisper of octave and warm harmonic
            sig = (
                math.sin(2.0 * math.pi * base_freq * dt) * 0.72
                + math.sin(2.0 * math.pi * base_freq * 2.0 * dt) * 0.18 * math.exp(-dt * 1.8)
                + math.sin(2.0 * math.pi * base_freq * 1.5 * dt) * 0.10 * math.exp(-dt * 1.4)
            ) * env * amp
            left[idx] += sig * pan_l
            right[idx] += sig * pan_r

    # Soft serene transition tones (subtle Hijaz-inspired peaceful intervals)
    chimes = [
        (0.25, 293.66, 0.070, 4.2, -0.10),   # Intro (D4)
        (1.00, 440.00, 0.050, 3.8, 0.15),    # Intro soft fifth (A4)
        (4.10, 392.00, 0.068, 4.0, -0.15),   # Fajr (G4)
        (4.55, 493.88, 0.042, 3.6, 0.18),    # Fajr light (B4)
        (11.10, 440.00, 0.065, 3.8, 0.10),   # Duha (A4)
        (11.45, 587.33, 0.040, 3.5, -0.15),  # Duha bright (D5)
        (17.60, 392.00, 0.062, 3.8, -0.12),  # Dhuhr/Asr (G4)
        (18.00, 523.25, 0.036, 3.4, 0.14),   # Dhuhr/Asr calm (C5)
        (24.10, 329.63, 0.068, 4.2, 0.15),   # Maghrib (E4)
        (24.55, 440.00, 0.045, 4.0, -0.18),  # Maghrib warm (A4)
        (31.10, 293.66, 0.070, 4.5, -0.10),  # Night (D4)
        (31.65, 369.99, 0.038, 4.2, 0.16),   # Night serene (F#4)
        (37.10, 293.66, 0.072, 4.6, 0.0),    # Outro (D4)
        (37.55, 440.00, 0.048, 4.4, -0.12),  # Outro (A4)
        (38.00, 587.33, 0.038, 4.2, 0.14),   # Outro (D5)
    ]
    for c in chimes:
        add_chime(*c)

    # 3. Very subtle warm ambient breath drone underneath (barely perceptible cushion)
    for i in range(NUM_SAMPLES):
        t = i / SAMPLE_RATE
        breath = 0.72 + 0.28 * math.sin(2.0 * math.pi * t / 9.5)
        d1 = math.sin(2.0 * math.pi * 146.83 * t) * 0.018  # D3
        d2 = math.sin(2.0 * math.pi * 220.00 * t + 0.4) * 0.010  # A3
        lfo = 0.8 + 0.2 * math.sin(2.0 * math.pi * t / 13.0)
        # Stronger at intro/dawn/night/outro, softer during bright day
        day_dip = 1.0 - 0.35 * math.exp(-((t - 18.0) / 8.5) ** 2)
        val = (d1 + d2) * breath * day_dip
        left[i] += val * (0.95 + 0.05 * lfo)
        right[i] += val * (0.95 - 0.05 * lfo)

    # 4. Distant soft dawn birdsong (very gentle filtered whistles during Fajr & Duha)
    def add_bird_chirp(start_t: float, f0: float, f1: float, dur: float, amp: float, pan: float):
        start_idx = int(start_t * SAMPLE_RATE)
        length = int(dur * SAMPLE_RATE)
        pan_l = math.cos((pan + 1.0) * math.pi * 0.25)
        pan_r = math.sin((pan + 1.0) * math.pi * 0.25)
        phase = 0.0
        for k in range(length):
            idx = start_idx + k
            if idx >= NUM_SAMPLES:
                break
            u = k / max(1, length - 1)
            freq = f0 + (f1 - f0) * (u ** 0.7) + math.sin(u * math.pi * 4.0) * 60.0
            phase += 2.0 * math.pi * freq / SAMPLE_RATE
            env = math.sin(u * math.pi) ** 1.8
            sig = math.sin(phase) * env * amp
            left[idx] += sig * pan_l
            right[idx] += sig * pan_r

    bird_events = [
        (5.4, 2400, 3150, 0.14, 0.011, -0.55),
        (5.6, 2600, 3300, 0.12, 0.009, -0.52),
        (7.1, 2900, 2350, 0.17, 0.010, 0.62),
        (8.4, 2550, 3400, 0.13, 0.008, -0.35),
        (8.6, 3050, 2500, 0.15, 0.007, -0.30),
        (12.2, 2700, 3450, 0.13, 0.009, 0.45),
        (12.4, 2900, 3600, 0.11, 0.008, 0.48),
        (14.3, 2450, 3050, 0.16, 0.007, -0.60),
        (15.8, 3100, 2600, 0.14, 0.006, 0.30),
    ]
    for ev in bird_events:
        add_bird_chirp(*ev)

    # 5. Master fade-in / fade-out and soft peak limit
    fade_in = int(1.2 * SAMPLE_RATE)
    fade_out = int(2.6 * SAMPLE_RATE)
    peak = 1e-6
    for i in range(NUM_SAMPLES):
        g = 1.0
        if i < fade_in:
            g = (i / fade_in) ** 1.4
        elif i >= NUM_SAMPLES - fade_out:
            rem = (NUM_SAMPLES - 1 - i) / fade_out
            g = max(0.0, rem) ** 1.6
        left[i] *= g
        right[i] *= g
        p = max(abs(left[i]), abs(right[i]))
        if p > peak:
            peak = p

    # Normalize gently to ~ -6 dB peak (calm, pleasant volume)
    target_peak = 0.48
    scale = target_peak / peak if peak > 0 else 1.0

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT_PATH), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        buf = bytearray()
        for i in range(NUM_SAMPLES):
            lv = int(clamp(left[i] * scale) * 32767.0)
            rv = int(clamp(right[i] * scale) * 32767.0)
            buf += struct.pack("<hh", lv, rv)
        wf.writeframes(buf)

    print(f"Generated {OUT_PATH} ({DURATION:.1f}s, {NUM_SAMPLES} frames, peak scaled from {peak:.3f})")


if __name__ == "__main__":
    main()
