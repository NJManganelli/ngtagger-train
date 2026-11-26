"""Post-process pdftext output: streams whose strings are 2-byte CID glyphs (\x00 + code) are decoded with a
per-stream offset chosen so the most common code maps to a space.   python3 -I cidfix.py in.txt"""
import sys, collections
txt = open(sys.argv[1], encoding="latin-1").read()
for blk in txt.split("=== stream ")[1:]:
    head, _, body = blk.partition("\n")
    b = body.encode("latin-1")
    if b.count(b"\x00") > len(b) / 4:
        codes = [b[i+1] for i in range(len(b) - 1) if b[i] == 0]
        mode = collections.Counter(codes).most_common(1)[0][0]
        off = 32 - mode
        out = bytearray()
        i = 0
        while i < len(b):
            if b[i] == 0 and i + 1 < len(b):
                out.append((b[i+1] + off) & 255); i += 2
            elif b[i] == 1 and i + 1 < len(b):
                out += b"*"; i += 2
            else:
                out.append(b[i]); i += 1
        body = out.decode("latin-1")
    print("=== slide/stream", head, "\n" + body)
