#!/usr/bin/env python3
"""Write the entry picture to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Stdlib only. The artwork (entry.png, 1024x1024) ships beside this file;
it is validated before copying: PNG signature, IHDR chunk length and CRC,
dimensions, bit depth / colour type sanity, the 1 MiB size cap, and a
trailing IEND chunk. The copy is atomic (temp file in the destination
directory, fsync, then os.replace), so a crash mid-write can never leave
a truncated entry.png behind for the grader.

Exit codes: 0 success, 1 I/O problem (missing artwork, unwritable or
misconfigured output path), 2 artwork failed validation.
"""
import os
import struct
import sys
import tempfile
import zlib

MAX_BYTES = 1024 * 1024  # 1 MiB
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
# PNG colour types: 0 grey, 2 RGB, 3 palette, 4 grey+alpha, 6 RGBA.
VALID_COLOUR_TYPES = {0, 2, 3, 4, 6}
VALID_BIT_DEPTHS = {1, 2, 4, 8, 16}


class ValidationError(ValueError):
    """The shipped artwork is not a gate-passing PNG."""


def validate_png(data: bytes) -> None:
    if not data:
        raise ValidationError("entry.png is empty")
    if len(data) > MAX_BYTES:
        raise ValidationError(
            f"entry.png is {len(data)} bytes, over the 1 MiB ({MAX_BYTES}) cap"
        )
    if not data.startswith(PNG_SIGNATURE):
        raise ValidationError("entry.png is not a PNG (bad 8-byte signature)")
    # First chunk must be a 13-byte IHDR: length(4) type(4) data(13) crc(4).
    if len(data) < 8 + 4 + 4 + 13 + 4:
        raise ValidationError("entry.png is too short to hold an IHDR chunk")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or ihdr_len != 13:
        raise ValidationError(
            f"first chunk is {data[12:16]!r} len={ihdr_len}, expected IHDR len=13"
        )
    ihdr = data[16:29]
    stored_crc = struct.unpack(">I", data[29:33])[0]
    actual_crc = zlib.crc32(data[12:29]) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        raise ValidationError(
            f"IHDR CRC mismatch (stored {stored_crc:#010x}, computed {actual_crc:#010x})"
        )
    width, height = struct.unpack(">II", ihdr[0:8])
    if (width, height) != EXPECTED_SIZE:
        raise ValidationError(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    bit_depth, colour_type = ihdr[8], ihdr[9]
    if bit_depth not in VALID_BIT_DEPTHS:
        raise ValidationError(f"IHDR bit depth {bit_depth} is not a PNG bit depth")
    if colour_type not in VALID_COLOUR_TYPES:
        raise ValidationError(f"IHDR colour type {colour_type} is not a PNG colour type")
    # IEND is a fixed 12-byte trailer: length 0, "IEND", CRC.
    if not data.endswith(b"\x00\x00\x00\x00IEND\xaeB`\x82"):
        raise ValidationError("entry.png does not end with a well-formed IEND chunk")


def resolve_destination() -> str:
    """Return the entry.png path to write, honouring MAKEFUN_OUTPUT_DIR.

    The variable names a directory (default /output). As a courtesy, a
    value that already ends in .png is taken as the file path itself.
    """
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output").strip() or "/output"
    if out.lower().endswith(".png"):
        return out
    if os.path.exists(out) and not os.path.isdir(out):
        raise OSError(
            f"MAKEFUN_OUTPUT_DIR={out!r} exists but is not a directory"
        )
    return os.path.join(out, "entry.png")


def atomic_write(dst: str, data: bytes) -> None:
    dst_dir = os.path.dirname(os.path.abspath(dst))
    # Collect directories makedirs is about to create (leaf + missing
    # ancestors); each must end up traversable by the grader, which may
    # run as a different user, regardless of our umask.
    missing = []
    probe = dst_dir
    while not os.path.isdir(probe):
        missing.append(probe)
        parent = os.path.dirname(probe)
        if parent == probe:
            break
        probe = parent
    os.makedirs(dst_dir, exist_ok=True)
    for created in missing:
        os.chmod(created, 0o755)
    fd, tmp = tempfile.mkstemp(dir=dst_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        # mkstemp creates the temp file 0600; without this the renamed
        # output stays unreadable to a grader running as another user.
        os.chmod(tmp, 0o644)
        os.replace(tmp, dst)
        os.chmod(dst, 0o644)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    try:
        with open(src, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"error: cannot read shipped artwork {src}: {exc}", file=sys.stderr)
        return 1

    try:
        validate_png(data)
    except ValidationError as exc:
        print(f"error: artwork failed validation: {exc}", file=sys.stderr)
        return 2

    try:
        dst = resolve_destination()
        atomic_write(dst, data)
    except OSError as exc:
        print(f"error: cannot write output: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {dst} ({len(data)} bytes, 1024x1024 PNG, IHDR CRC ok)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
