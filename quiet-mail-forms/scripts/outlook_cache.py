"""Print bounded matches from the new Outlook IndexedDB disk cache."""

import argparse
import html
import json
import os
from pathlib import Path
import re

TABLE_MAGIC = bytes.fromhex("57fb808b247547db")
URL = re.compile(r"""https?://[^\s\x00-\x20<>"'\\]+""", re.I)
TAGS = re.compile(r"</?[A-Za-z][^>]*>")
SPACE = re.compile(r"\s+")


def varint(data, pos):
    value = 0
    for shift in range(0, 64, 7):
        byte = data[pos]
        pos += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, pos
    raise ValueError("invalid varint")


def snappy(data):
    size, pos = varint(data, 0)
    result = bytearray()
    while pos < len(data):
        tag = data[pos]
        pos += 1
        kind, length = tag & 3, tag >> 2
        if kind == 0:
            if length >= 60:
                width = length - 59
                length = int.from_bytes(data[pos:pos + width], "little")
                pos += width
            length += 1
            result.extend(data[pos:pos + length])
            pos += length
        else:
            if kind == 1:
                offset = ((tag & 224) << 3) + data[pos]
                length = (length & 7) + 4
                pos += 1
            else:
                width = 2 if kind == 2 else 4
                offset = int.from_bytes(data[pos:pos + width], "little")
                length += 1
                pos += width
            if not 0 < offset <= len(result):
                raise ValueError("invalid Snappy offset")
            start = len(result) - offset
            source = result[start:start + min(offset, length)]
            result.extend((source * ((length + len(source) - 1) // len(source)))[:length])
        if len(result) > size:
            raise ValueError("invalid Snappy size")
    if len(result) != size:
        raise ValueError("truncated Snappy block")
    return bytes(result)


def block(data, offset, size):
    codec = data[offset + size]
    payload = data[offset:offset + size]
    if codec == 0:
        return payload
    if codec == 1:
        return snappy(payload)
    raise ValueError("unsupported LevelDB compression")


def values(data):
    restarts = int.from_bytes(data[-4:], "little")
    end = len(data) - 4 * (restarts + 1)
    pos = 0
    while pos < end:
        _, pos = varint(data, pos)
        key_size, pos = varint(data, pos)
        value_size, pos = varint(data, pos)
        start = pos + key_size
        pos = start + value_size
        if pos > end:
            raise ValueError("truncated LevelDB entry")
        yield data[start:pos]


def cache_values(path):
    data = path.read_bytes()
    if path.suffix == ".log":
        yield data
        return
    if len(data) < 48 or data[-8:] != TABLE_MAGIC:
        raise ValueError("invalid LevelDB table")
    _, pos = varint(data, len(data) - 48)
    _, pos = varint(data, pos)
    offset, pos = varint(data, pos)
    size, _ = varint(data, pos)
    for handle in values(block(data, offset, size)):
        offset, pos = varint(handle, 0)
        size, _ = varint(handle, pos)
        yield from values(block(data, offset, size))


def matches(raw, query, links):
    for encoding, alignment in (("utf-8", 0), ("utf-16le", 0), ("utf-16le", 1)):
        decoded = raw[alignment:].decode(encoding, errors="replace")
        for hit in query.finditer(decoded):
            if links:
                nearby = decoded[max(0, hit.start() - 1000):hit.end() + 300]
                for match in URL.finditer(nearby):
                    url = html.unescape(match.group()).rstrip(").,")
                    if len(url) <= 1500:
                        yield url
            else:
                nearby = decoded[max(0, hit.start() - 65):hit.end() + 160]
                cleaned = html.unescape(TAGS.sub(" ", nearby))
                cleaned = "".join(char if char.isprintable() else " " for char in cleaned)
                yield SPACE.sub(" ", cleaned).strip()[:260]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phrase", help="literal subject or body phrase")
    parser.add_argument("--links", action="store_true", help="print candidate URLs only")
    parser.add_argument("--cache", type=Path, help="override LevelDB directory")
    args = parser.parse_args()
    if not args.phrase.strip():
        parser.error("a nonempty phrase is required")

    default = (Path(os.environ.get("LOCALAPPDATA", ".")) /
               "Microsoft/Olk/EBWebView/Default/IndexedDB/https_outlook.office.com_0.indexeddb.leveldb")
    cache = args.cache or default
    if not cache.is_dir():
        parser.error(f"Outlook cache directory unavailable: {cache}")

    query = re.compile(re.escape(args.phrase), re.I)
    found = {}
    skipped = 0
    files = sorted(cache.iterdir(), reverse=True)
    for path in files:
        if path.suffix not in (".ldb", ".log"):
            continue
        try:
            for raw in cache_values(path):
                for match in matches(raw, query, args.links):
                    found[match] = None
                    if len(found) == 5:
                        break
                if len(found) == 5:
                    break
        except (OSError, ValueError, IndexError):
            skipped += 1
        if len(found) == 5:
            break

    key = "candidate_urls" if args.links else "excerpts"
    print(json.dumps({key: list(found), "skipped_files": skipped}, ensure_ascii=True))


if __name__ == "__main__":
    main()
