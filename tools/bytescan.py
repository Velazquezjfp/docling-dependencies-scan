"""Byte-level searches for things that have no place inside numeric or vocabulary data.

Short magic numbers occur by coincidence in hundreds of megabytes of floats, so a
candidate only counts as confirmed when the bytes after it form a valid header.
"""
import re
import struct
import zlib

# Text fragments typical of scripts, loaders and shellcode. All are 5+ bytes, so a
# coincidental match in random data is very unlikely.
KEYWORDS = [
    b"http://", b"https://", b"import ", b"eval(", b"exec(", b"os.system", b"__import__",
    b"__reduce__", b"subprocess", b"socket", b"/bin/sh", b"/bin/bash", b"/dev/tcp",
    b"powershell", b"cmd.exe", b"kernel32", b"VirtualAlloc", b"LoadLibrary",
    b"CreateProcess", b"WinExec", b"c__builtin__", b"cposix", b"base64", b"<script",
    b"<?php", b"#!/bin/", b"#!/usr/",
]


def _elf(buf, i):
    return buf[i + 4] in (1, 2) and buf[i + 5] in (1, 2) and buf[i + 6] == 1


def _pe(buf, i):
    offset = struct.unpack_from("<I", buf, i + 0x3C)[0]
    return offset < 0x1000 and buf[i + offset:i + offset + 4] == b"PE\0\0"


def _zip_entry(buf, i):
    version, _flags, method = struct.unpack_from("<HHH", buf, i + 4)
    name_length = struct.unpack_from("<H", buf, i + 26)[0]
    return version <= 63 and method in (0, 8, 9, 12, 14, 93, 95, 98, 99) and 0 < name_length <= 512


def _zip_end(buf, i):
    disk, cd_disk, on_disk, total = struct.unpack_from("<HHHH", buf, i + 4)
    return disk == 0 and cd_disk == 0 and on_disk == total > 0


def _gzip(buf, i):
    stream = zlib.decompressobj(31)
    return len(stream.decompress(bytes(buf[i:i + 65536]), 1024)) >= 1024 or stream.eof


SIGNATURES = [
    ("ELF executable (Linux)", b"\x7fELF", _elf),
    ("PE executable (Windows)", b"MZ", _pe),
    ("ZIP entry", b"PK\x03\x04", _zip_entry),
    ("ZIP end record", b"PK\x05\x06", _zip_end),
    ("gzip stream", b"\x1f\x8b\x08", _gzip),
    ("PDF document", b"%PDF-1.", None),
    ("7z archive", b"7z\xbc\xaf\x27\x1c", None),
    ("RAR archive", b"Rar!\x1a\x07", None),
    ("xz stream", b"\xfd7zXZ\x00", None),
]


def _confirmed(validate, buf, i):
    if validate is None:
        return True
    try:
        return bool(validate(buf, i))
    except (struct.error, IndexError, zlib.error):
        return False


def find_signatures(buf):
    """For each file signature: coincidental candidates and validated headers."""
    results = []
    for label, magic, validate in SIGNATURES:
        candidates, offsets = 0, []
        position = buf.find(magic)
        while position != -1:
            candidates += 1
            if _confirmed(validate, buf, position):
                offsets.append(position)
            position = buf.find(magic, position + 1)
        results.append({"signature": label, "candidates": candidates,
                        "confirmed": len(offsets), "offsets": offsets[:5]})
    return results


def find_keywords(buf):
    return {k.decode(): buf.count(k) for k in KEYWORDS if k in buf}


def printable_runs(buf, minimum=16):
    """Runs of readable ASCII, like the Unix `strings` tool."""
    runs = [m.group() for m in re.finditer(rb"[\x20-\x7e]{%d,}" % minimum, buf)]
    runs.sort(key=len, reverse=True)
    return {"minimum_length": minimum, "count": len(runs),
            "longest": len(runs[0]) if runs else 0,
            "samples": [r.decode("ascii") for r in runs[:5]]}


def scan(buf):
    return {"bytes": len(buf), "signatures": find_signatures(buf),
            "keywords": find_keywords(buf), "strings": printable_runs(buf)}
