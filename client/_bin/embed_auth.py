#!/usr/bin/env python3
import argparse
import struct
import wave
import numpy as np


def read_wav_mono_int16(path):
    with wave.open(path, "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        nframes = wf.getnframes()
        frames = wf.readframes(nframes)

    if channels != 1:
        raise ValueError("Only mono WAV is supported.")
    if sampwidth != 2:
        raise ValueError("Only 16-bit PCM WAV is supported.")

    samples = np.frombuffer(frames, dtype=np.int16).copy()
    return framerate, samples


def write_wav_mono_int16(path, sample_rate, samples):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(samples.astype(np.int16).tobytes())


def text_to_bits(text_bytes):
    bits = []
    for b in text_bytes:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits


def bytes_to_seed(data):
    total = 0
    for b in data:
        total = ((total * 131) + b) & 0xFFFFFFFF
    return total


def build_pn_sequence(chip_size, seed):
    rng = np.random.RandomState(seed)
    pn = rng.choice([-1.0, 1.0], size=chip_size)
    return pn.astype(np.float64)


def embed_bits(samples_int16, bits, chip_size, alpha, seed):
    samples = samples_int16.astype(np.float64) / 32768.0
    total_bits = len(bits)
    capacity_bits = len(samples) // chip_size

    if total_bits > capacity_bits:
        raise ValueError(
            "Not enough capacity: need %d bits, but cover only supports %d bits with chip_size=%d"
            % (total_bits, capacity_bits, chip_size)
        )

    stego = samples.copy()

    for i, bit in enumerate(bits):
        start = i * chip_size
        end = start + chip_size
        pn = build_pn_sequence(chip_size, seed + i)
        symbol = 1.0 if bit == 1 else -1.0
        stego[start:end] += alpha * symbol * pn

    stego = np.clip(stego, -1.0, 1.0)
    return (stego * 32767.0).astype(np.int16), capacity_bits


def main():
    parser = argparse.ArgumentParser(description="Embed authentication text into WAV using DSSS.")
    parser.add_argument("--input", required=True, help="Input cover WAV")
    parser.add_argument("--auth", required=True, help="Authentication text file")
    parser.add_argument("--key", required=True, help="Key file")
    parser.add_argument("--output", default="stego.wav", help="Output stego WAV")
    parser.add_argument("--chip-size", type=int, default=1024, help="DSSS chip size per bit")
    parser.add_argument("--alpha", type=float, default=0.003, help="Embedding strength")
    args = parser.parse_args()

    sample_rate, cover_samples = read_wav_mono_int16(args.input)

    with open(args.auth, "rb") as f:
        auth_bytes = f.read().strip()

    with open(args.key, "rb") as f:
        key_bytes = f.read().strip()

    seed = bytes_to_seed(key_bytes)
    payload_bits = text_to_bits(auth_bytes)
    header_bits = text_to_bits(struct.pack(">I", len(auth_bytes)))
    bits = header_bits + payload_bits

    stego_samples, capacity_bits = embed_bits(
        cover_samples,
        bits,
        chip_size=args.chip_size,
        alpha=args.alpha,
        seed=seed,
    )

    write_wav_mono_int16(args.output, sample_rate, stego_samples)

    print("Created %s" % args.output)
    print("Sample rate      : %d" % sample_rate)
    print("Auth length      : %d bytes" % len(auth_bytes))
    print("Header bits      : %d" % len(header_bits))
    print("Payload bits     : %d" % len(payload_bits))
    print("Total bits       : %d" % len(bits))
    print("Capacity bits    : %d" % capacity_bits)
    print("chip_size        : %d" % args.chip_size)
    print("alpha            : %.3f" % args.alpha)
    print("seed             : %d" % seed)


if __name__ == "__main__":
    main()
