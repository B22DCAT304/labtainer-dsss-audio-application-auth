#!/usr/bin/env python3
import argparse
import os
import socket
import struct


CHUNK_SIZE = 4096
MAGIC = b"DSSSAUTH1"


def recv_exact(conn, n):
    data = b""
    while len(data) < n:
        chunk = conn.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Connection closed while receiving data")
        data += chunk
    return data


def recv_one(conn, dest_dir):
    magic = recv_exact(conn, len(MAGIC))
    if magic != MAGIC:
        raise ValueError("Invalid magic header")

    name_len = struct.unpack("!H", recv_exact(conn, 2))[0]
    name = recv_exact(conn, name_len).decode("utf-8")
    size = struct.unpack("!Q", recv_exact(conn, 8))[0]

    os.makedirs(dest_dir, exist_ok=True)
    out_path = os.path.join(dest_dir, name)

    remaining = size
    with open(out_path, "wb") as f:
        while remaining > 0:
            chunk = conn.recv(min(CHUNK_SIZE, remaining))
            if not chunk:
                raise ConnectionError("Connection closed before file completed")
            f.write(chunk)
            remaining -= len(chunk)

    return out_path


def main():
    parser = argparse.ArgumentParser(description="Receive files from client.")
    parser.add_argument("--host", default="0.0.0.0", help="Listen host")
    parser.add_argument("--port", type=int, default=5003, help="Listen port")
    parser.add_argument("--dest", default="/home/ubuntu/inbox", help="Destination directory")
    args = parser.parse_args()

    os.makedirs(args.dest, exist_ok=True)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((args.host, args.port))
        server.listen(5)

        print("Server receiver listening on %s:%d" % (args.host, args.port), flush=True)

        while True:
            conn, addr = server.accept()
            with conn:
                print("Connection from %s:%s" % addr, flush=True)
                try:
                    while True:
                        recv_one(conn, args.dest)
                except ConnectionError:
                    pass
                except Exception as e:
                    print("Receive error: %s" % e, flush=True)


if __name__ == "__main__":
    main()	
