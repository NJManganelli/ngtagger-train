import sys, uproot
f = uproot.open(sys.argv[1])
t = f["Events"]
print("entries", t.num_entries)
pref = {}
for b in t.keys():
    p = b.split("_")[0]
    pref.setdefault(p, []).append(b)
for p in sorted(pref):
    print(p, len(pref[p]))
if len(sys.argv) > 2:
    for want in sys.argv[2:]:
        for b in pref.get(want, []):
            br = t[b]
            print("  ", b, br.interpretation.__class__.__name__, "|", (br.title or "")[:150])
