"""Stdlib-only PDF text extraction: inflate every stream, collect Tj/TJ strings per stream (page-ish order).
   python3 -I pdftext.py file.pdf [--cid]"""
import re, sys, zlib

def strings_in(content, cid):
    out = []
    i = 0
    n = len(content)
    while i < n:
        c = content[i:i+1]
        if c == b"(":
            depth, j, buf = 1, i + 1, bytearray()
            while j < n and depth:
                ch = content[j:j+1]
                if ch == b"\\":
                    nx = content[j+1:j+2]
                    if nx in b"nrtbf":
                        buf += {b"n": b"\n", b"r": b"", b"t": b" ", b"b": b"", b"f": b""}[nx]; j += 2; continue
                    if nx.isdigit() and nx in b"01234567":
                        m = re.match(rb"[0-7]{1,3}", content[j+1:j+4]); buf.append(int(m.group(), 8) & 255); j += 1 + len(m.group()); continue
                    buf += nx; j += 2; continue
                if ch == b"(":
                    depth += 1
                elif ch == b")":
                    depth -= 1
                    if depth == 0:
                        break
                buf += ch; j += 1
            out.append(bytes(buf)); i = j + 1; continue
        if c == b"<" and content[i+1:i+2] != b"<":
            j = content.find(b">", i)
            if j == -1:
                break
            hx = re.sub(rb"\s", b"", content[i+1:j])
            try:
                b = bytes.fromhex(hx.decode() + ("0" if len(hx) % 2 else ""))
            except Exception:
                b = b""
            if cid and len(b) % 2 == 0:
                b = bytes((b[k+1] + 29) & 255 for k in range(0, len(b), 2))
            out.append(b); i = j + 1; continue
        if content[i:i+3] in (b"ET\n", b"ET ", b"ET\r"):
            out.append(b"\n")
        i += 1
    return b"".join(x if x == b"\n" else x + b"" for x in out)

def main():
    data = open(sys.argv[1], "rb").read()
    cid = "--cid" in sys.argv
    k = 0
    for m in re.finditer(rb"stream\r?\n", data):
        s = m.end()
        e = data.find(b"endstream", s)
        if e == -1:
            continue
        raw = data[s:e]
        try:
            dec = zlib.decompress(raw)
        except Exception:
            try:
                dec = zlib.decompressobj().decompress(raw)
            except Exception:
                continue
        if b"Tj" not in dec and b"TJ" not in dec:
            continue
        t = strings_in(dec, cid)
        txt = t.decode("latin-1")
        if txt.strip():
            k += 1
            print(f"=== stream {k} ===")
            print(txt)

main()
