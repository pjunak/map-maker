"""An object written once for several processes to read, without a copy in each.

Tile processes each need the parent planet, 1.3 GB at 3.2 million nodes. Unpickled the
usual way, every process holds its own copy. Here the object's arrays are written
beside its pickle, and a reader maps the file: its arrays are views of the mapping, so
the processes share one copy, which the system can also drop and read again. The
arrays a reader gets are read-only.
"""

import mmap
import pickle
import struct
from pathlib import Path

_MAGIC = b"MMSHARE1"
_ALIGN = 64  # arrays start on a cache line, as NumPy's own do


def write_shared(value: object, path: Path) -> None:
    """Write ``value`` to ``path`` for ``read_shared``."""
    buffers: list[pickle.PickleBuffer] = []
    body = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL, buffer_callback=buffers.append)
    views = [buffer.raw() for buffer in buffers]
    with open(path, "wb") as stream:
        stream.write(_MAGIC)
        stream.write(struct.pack(f"<QQ{len(views)}Q", len(body), len(views),
                                 *(view.nbytes for view in views)))
        stream.write(body)
        for view in views:
            stream.write(bytes(-stream.tell() % _ALIGN))
            stream.write(view)


def read_shared(path: Path) -> object:
    """The object ``write_shared`` wrote to ``path``, its arrays read-only views of the
    file. The file stays mapped, and so cannot be deleted, while any of them lives."""
    with open(path, "rb") as stream:
        whole = memoryview(mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ))
    if bytes(whole[: len(_MAGIC)]) != _MAGIC:
        raise ValueError(f"Not a shared object file: {path}")
    at = len(_MAGIC)
    body_size, count = struct.unpack_from("<QQ", whole, at)
    sizes = struct.unpack_from(f"<{count}Q", whole, at + 16)
    at += 16 + 8 * count
    body = whole[at : at + body_size]
    at += body_size
    buffers: list[memoryview] = []
    for size in sizes:
        at += -at % _ALIGN
        buffers.append(whole[at : at + size])
        at += size
    return pickle.loads(body, buffers=buffers)
