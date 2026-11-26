"""Minimal stdlib PDF text extraction: inflate every stream, collect the strings of Tj / TJ operators.
  python3 -I pdftext.py <file.pdf>  -> text on stdout (approximate; word order per content stream)"""
import re
import sys
import zlib


def strings_of(content):
    out = []
    i = 0
    n = len(content)
    while i < n:
        c = content[i:i + 1]
        if c == b"(":
            depth, j, buf = 1, i + 1, bytearray()
            while j < n and depth:
                ch = content[j:j + 1]
                if ch == b"\\" and j + 1 < n:
                    nx = content[j + 1:j + 2]
                    mp = {b"n": b"\n", b"r": b"", b"t": b" ", b"(": b"(", b")": b")", b"\\": b"\\"}
                    if nx in mp:
                        buf += mp[nx]
                        j += 2
                        continue
                    if nx.isdigit():
                        oct_ = content[j + 1:j + 4]
                        m = re.match(rb"[0-7]{1,3}", oct_)
                        if m:
                            buf.append(int(m.group(0), 8) & 255)
                            j += 1 + len(m.group(0))
                            continue
                    j += 2
                    continue
                if ch == b"(":
                    depth += 1
                elif ch == b")":
                    depth -= 1
                    if depth == 0:
                        break
                buf += ch
                j += 1
            out.append(bytes(buf))
            i = j + 1
        elif c == b"<" and content[i + 1:i + 2] != b"<":
            k = content.find(b">", i)
            if k == -1:
                break
            hx = re.sub(rb"\s", b"", content[i + 1:k])
            try:
                b = bytes.fromhex(hx.decode() + ("0" if len(hx) % 2 else ""))
                if len(b) >= 2 and all(b[t] == 0 for t in range(0, len(b), 2)):
                    b = bytes(b[t + 1] + 29 for t in range(0, len(b), 2) if b[t + 1] + 29 < 256)
                out.append(b)
            except ValueError:
                pass
            i = k + 1
        elif content[i:i + 2] in (b"Td", b"TD", b"T*") or content[i:i + 2] == b"ET":
            out.append(b"\n")
            i += 2
        else:
            i += 1
    return out


def main():
    data = open(sys.argv[1], "rb").read()
    texts = []
    for m in re.finditer(rb"stream\r?\n", data):
        start = m.end()
        end = data.find(b"endstream", start)
        if end == -1:
            continue
        raw = data[start:end]
        try:
            dec = zlib.decompress(raw)
        except zlib.error:
            try:
                dec = zlib.decompressobj().decompress(raw)
            except zlib.error:
                continue
        if b"Tj" not in dec and b"TJ" not in dec:
            continue
        texts.append(b"".join(strings_of(dec)))
    sys.stdout.write(b"\n".join(texts).decode("latin-1"))


if __name__ == "__main__":
    main()
