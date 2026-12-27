"""One Image: The Cat Who Definitely Didn't Touch the Sofa.

Writes the single entry image (a serenely innocent tabby with a halo of
sofa stuffing, sitting beside the wrecked red sofa while its own shadow
betrays it mid-scratch) to /output/entry.png. The shipped image is a
1024x1024 JPEG; its bytes are copied unchanged so the judged picture is
exactly the one that passed the visual gate.
"""

import hashlib
import os
import shutil
import struct
from pathlib import Path

# Gate contract: whole JPEG, at most 1 MiB, exactly 1024x1024 pixels.
EXPECTED_SHA256 = "6d253253f820cc6b0569bcd82117509053979c53c163fe6c413b0e82907e522f"
MAX_BYTES = 1_048_576
EXPECTED_SIZE = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry image is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment marker")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2 carry dimensions
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG start-of-frame segment found")


def main() -> None:
    here = Path(__file__).resolve().parent
    source = here / "entry.jpg"
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry image is {len(data)} bytes, over the 1 MiB gate")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise ValueError("entry image bytes differ from the gated picture")
    if jpeg_dimensions(data) != EXPECTED_SIZE:
        raise ValueError(f"entry image is {jpeg_dimensions(data)}, gate wants 1024x1024")
    output = Path(os.environ.get("OUTPUT_PATH", "/output/entry.png"))
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)


if __name__ == "__main__":
    main()
