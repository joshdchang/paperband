"""Grey pictures without a drawing library."""
import struct
import zlib
from pathlib import Path


def png(path, grey):
    """Write a (rows, columns) uint8 array."""
    def part(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    head = struct.pack(">IIBBBBB", grey.shape[1], grey.shape[0], 8, 0, 0, 0, 0)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", head) + part(b"IDAT", zlib.compress(b"".join(b"\0" + r.tobytes() for r in grey))) + part(b"IEND", b""))
