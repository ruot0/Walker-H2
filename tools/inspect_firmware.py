#!/usr/bin/env python3
"""Read-only inspection of the verified H2 V2.3 update image.

Reads a local image, verifies hashes and raw UBIFS node boundaries.
Optional export writes to a new directory, never to an existing image.
No device access, mount, firmware modification or installation.
"""
import argparse
import hashlib
import json
import struct
import zlib
from collections import Counter
from pathlib import Path

LEB = 126976
START, END = 51200, 58714112
MAN, MLEN = 61466624, 259
STOCK_ISO = "289394f23dbea6943d512fa8cf08b4a2361227def515f397d14b7d301d3a1d20"
STOCK_UBIFS = "7fd25c430c471b69900f17ec08ef3594face6fd7e3b4cb2500a466643c04ccfd"
MAGIC = bytes.fromhex("31181006")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def scan(data):
    """Visit real node boundaries; skip the two differently coded LPT LEBs."""
    require(len(data) % LEB == 0 and len(data) >= 3 * LEB
            and data[:4] == MAGIC, "unexpected UBIFS geometry")
    min_io, leb, declared, maximum = struct.unpack_from("<IIII", data, 32)
    logs, lpt, orphan = struct.unpack_from("<III", data, 56)
    require((min_io, leb, maximum, logs, lpt, orphan)
            == (2048, LEB, 1024, 5, 2, 1), "unexpected superblock values")
    require(3 + logs + lpt + orphan < declared <= len(data) // LEB <= maximum,
            "unexpected declared LEB count")
    require(not data[declared * LEB:].strip(b"\xff"),
            "non-erased bytes beyond declared LEBs")
    types, compression, inodes = Counter(), Counter(), set()
    for num in range(declared):
        if 3 + logs <= num < 3 + logs + lpt:
            continue
        pos, end = num * LEB, (num + 1) * LEB
        while pos < end:
            loc = f"LEB {num}, offset {pos % LEB:#x}"
            if data[pos:pos + 4] != MAGIC:
                tail = data[pos:end]
                rest = tail.lstrip(b"\xce")
                require(len(tail) - len(rest) < 28 and not rest.strip(b"\xff"),
                        f"{loc}: invalid boundary padding")
                break
            require(pos % 8 == 0 and pos + 24 <= end, f"{loc}: header")
            length, kind = struct.unpack_from("<IB", data, pos + 16)
            require(24 <= length <= end - pos and kind < 14, f"{loc}: size/type")
            crc, = struct.unpack_from("<I", data, pos + 4)
            require(crc == (zlib.crc32(data[pos + 8:pos + length]) ^ 0xffffffff),
                    f"{loc}: CRC mismatch")
            types[kind] += 1
            if kind == 0:
                require(length >= 160, f"{loc}: short inode")
                ino, = struct.unpack_from("<I", data, pos + 24)
                require(ino not in inodes, f"{loc}: duplicate inode")
                inodes.add(ino)
            if kind == 1:
                require(length >= 48, f"{loc}: short data node")
                compression[struct.unpack_from("<H", data, pos + 44)[0]] += 1
            if kind == 5:
                require(length == 28, f"{loc}: padding header")
                pad, = struct.unpack_from("<I", data, pos + 24)
                nxt = pos + length + pad
                require(nxt <= end and nxt % min_io == 0, f"{loc}: padding span")
            else:
                nxt = pos + ((length + 7) & ~7)
                require(nxt <= end, f"{loc}: aligned size")
            pos = nxt
    require(types[6] == 1 and types[7] == 2 and inodes,
            "missing superblock, masters or inodes")
    return {"crc_nodes_verified": sum(types.values()), "node_types": dict(types),
            "data_compression": dict(compression), "lpt_lebs_skipped": lpt}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--export", type=Path, metavar="NEW_DIRECTORY",
                        help="export system.ubi and update.txt to a new directory")
    args = parser.parse_args()
    image = args.image.read_bytes()
    require(len(image) == 61779968 and sha256(image) == STOCK_ISO,
            "only the exact verified H2 V2.3 input is supported")
    require(image[32769:32774] == b"CD001", "missing ISO9660 descriptor")
    raw = image[START:END]
    manifest = image[MAN:MAN + MLEN]
    require(sha256(raw) == STOCK_UBIFS, "UBIFS SHA-256 mismatch")
    require(manifest.count(hashlib.md5(raw).hexdigest().encode("ascii")) == 1,
            "manifest does not identify the UBIFS data")
    report = scan(raw)
    require(report["crc_nodes_verified"] == 28701,
            "unexpected stock node count")
    report.update(image_sha256=STOCK_ISO, ubifs_sha256=STOCK_UBIFS,
                  ubifs_bytes=len(raw), flash_allowed=False, status="PASS")
    if args.export:
        args.export.mkdir(parents=False, exist_ok=False)
        with (args.export / "system.ubi").open("xb") as out:
            out.write(raw)
        with (args.export / "update.txt").open("xb") as out:
            out.write(manifest)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, struct.error) as exc:
        raise SystemExit(f"FAIL: {exc}") from exc
