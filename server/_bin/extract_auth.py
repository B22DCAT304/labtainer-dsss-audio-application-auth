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


def bytes_to_seed(data):
    total = 0
    for b in data:
        total = ((total * 131) + b) & 0xFFFFFFFF
    return total


def build_pn_sequence(chip_size, seed):
    rng = np.random.RandomState(seed)
    pn = rng.choice([-1.0, 1.0], size=chip_size)
    return pn.astype(np.float64)


def bits_to_bytes(bits):
    if len(bits) % 8 != 0:
        raise ValueError("Bit count is not a multiple of 8.")
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for bit in bits[i:i + 8]:
            b = (b << 1) | int(bit)
        out.append(b)
    return bytes(out)


def recover_bits(cover_int16, stego_int16, num_bits, chip_size, seed):
    cover = cover_int16.astype(np.float64) / 32768.0
    stego = stego_int16.astype(np.float64) / 32768.0
    delta = stego - cover

    bits = []
    for i in range(num_bits):
        start = i * chip_size
        end = start + chip_size
        pn = build_pn_sequence(chip_size, seed + i)
        score = np.dot(delta[start:end], pn)
        bits.append(1 if score >= 0 else 0)
    return bits


def main():
    parser = argparse.ArgumentParser(description="Extract authentication text from DSSS stego WAV.")
    parser.add_argument("--cover", required=True, help="Original cover WAV")
    parser.add_argument("--stego", required=True, help="Received stego WAV")
    parser.add_argument("--key", required=True, help="Key file")
    parser.add_argument("--output", default="recovered_auth.txt", help="Recovered auth output")
    parser.add_argument("--chip-size", type=int, default=1024, help="DSSS chip size per bit")
    args = parser.parse_args()

    sr1, cover_samples = read_wav_mono_int16(args.cover)
    sr2, stego_samples = read_wav_mono_int16(args.stego)

    if sr1 != sr2:
        raise ValueError("Cover and stego sample rates differ.")
    if len(cover_samples) != len(stego_samples):
        raise ValueError("Cover and stego lengths differ.")

    with open(args.key, "rb") as f:
        key_bytes = f.read().strip()

    seed = bytes_to_seed(key_bytes)
    capacity_bits = len(cover_samples) // args.chip_size

    if capacity_bits < 32:
        raise ValueError("Not enough capacity even for header.")

    header_bits = recover_bits(
        cover_samples,
        stego_samples,
        num_bits=32,
        chip_size=args.chip_size,
        seed=seed,
    )

    header_bytes = bits_to_bytes(header_bits)
    msg_len = struct.unpack(">I", header_bytes)[0]

    total_bits_needed = 32 + (msg_len * 8)
    if total_bits_needed > capacity_bits:
        raise ValueError(
            "Decoded length %d bytes exceeds capacity %d bits" % (msg_len, capacity_bits)
        )

    all_bits = recover_bits(
        cover_samples,
        stego_samples,
        num_bits=total_bits_needed,
        chip_size=args.chip_size,
        seed=seed,
    )

    payload_bits = all_bits[32:]
    payload_bytes = bits_to_bytes(payload_bits)

    try:
        text = payload_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = payload_bytes.decode("utf-8", errors="replace")

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(text)

    print("Recovered auth: %s" % text)
    print("Recovered bytes: %d" % msg_len)
    print("Capacity bits  : %d" % capacity_bits)
    print("chip_size      : %d" % args.chip_size)
    print("seed           : %d" % seed)


if __name__ == "__main__":
    main()
