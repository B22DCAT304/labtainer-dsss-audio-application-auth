#!/usr/bin/env python3
import argparse
import os
import socket
import struct


CHUNK_SIZE = 4096
MAGIC = b"DSSSAUTH1"


def send_one(sock, path):
    if not os.path.isfile(path):
        raise FileNotFoundError(path)

    name = os.path.basename(path).encode("utf-8")
    size = os.path.getsize(path)

    sock.sendall(MAGIC)
    sock.sendall(struct.pack("!H", len(name)))
    sock.sendall(name)
    sock.sendall(struct.pack("!Q", size))

    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            sock.sendall(chunk)


def main():
    parser = argparse.ArgumentParser(description="Send files to server.")
    parser.add_argument("--host", required=True, help="Server host")
    parser.add_argument("--port", type=int, default=5003, help="Server port")
    parser.add_argument("--files", nargs="+", required=True, help="Files to send")
    args = parser.parse_args()

    with socket.create_connection((args.host, args.port), timeout=10) as sock:
        for path in args.files:
            send_one(sock, path)

    print("Sent files successfully:")
    for path in args.files:
        print(" - %s" % path)


if __name__ == "__main__":
    main()
