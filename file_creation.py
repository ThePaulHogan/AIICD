import json
import gzip
import struct
import hashlib
from pathlib import Path

MAGIC = b"SNTAIICD"
VERSION = 1
FLAG_GZIP = 1

def save_snticd(path: str, obj: dict) -> None:
    json_str = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    raw = json_str.encode("utf-8")

    payload = gzip.compress(raw, compresslevel=9)
    digest = hashlib.sha256(payload).digest()
    header = MAGIC + struct.pack("<BBI", VERSION, FLAG_GZIP, len(payload))

    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "wb") as f:
        f.write(header)
        f.write(payload)
        f.write(digest)

def load_snticd(path: str) -> dict:
    with open(path, "rb") as f:
        magic = f.read(8)
        if magic != MAGIC:
            raise ValueError("Not a SNTICD file")

        version, flags, payload_len = struct.unpack("<BBI", f.read(1 + 1 + 4))
        payload = f.read(payload_len)
        digest = f.read(32)

    check = hashlib.sha256(payload).digest()
    if digest != check:
        raise ValueError("Payload hash mismatch (corrupt or tampered)")

    if flags == 1:
        raw = gzip.decompress(payload)
    else:
        raise ValueError(f"Unknown flags: {flags}")

    return json.loads(raw.decode("utf-8"))
