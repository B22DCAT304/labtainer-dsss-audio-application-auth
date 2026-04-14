#!/usr/bin/env python3
import argparse
import math
import wave
import numpy as np


def generate_cover(sample_rate, duration):
    total_samples = int(sample_rate * duration)
    t = np.arange(total_samples, dtype=np.float64) / sample_rate

    sig = (
        0.45 * np.sin(2.0 * math.pi * 440.0 * t) +
        0.25 * np.sin(2.0 * math.pi * 660.0 * t + 0.25) +
        0.15 * np.sin(2.0 * math.pi * 880.0 * t + 0.50)
    )

    envelope = 0.85 + 0.15 * np.sin(2.0 * math.pi * 0.5 * t)
    sig = sig * envelope

    peak = np.max(np.abs(sig))
    if peak == 0:
        raise ValueError("Generated signal has zero peak.")

    sig = sig / peak
    return sig.astype(np.float32)


def write_wav_mono_int16(path, samples, sample_rate):
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)

    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser(description="Generate a mono cover WAV.")
    parser.add_argument("--output", default="cover.wav", help="Output WAV path")
    parser.add_argument("--sample-rate", type=int, default=16000, help="Sample rate")
    parser.add_argument("--duration", type=float, default=16.0, help="Duration in seconds")
    args = parser.parse_args()

    samples = generate_cover(args.sample_rate, args.duration)
    write_wav_mono_int16(args.output, samples, args.sample_rate)

    print("Created %s" % args.output)
    print("Sample rate : %d Hz" % args.sample_rate)
    print("Duration    : %.1f s" % args.duration)
    print("Samples     : %d" % len(samples))


if __name__ == "__main__":
    main()
