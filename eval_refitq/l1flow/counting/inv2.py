import uproot, sys, collections
p = sys.argv[1]; show = sys.argv[2:]
f = uproot.open(p); t = f["Events"]
groups = collections.OrderedDict()
for k in t.keys():
    groups.setdefault(k.split("_")[0], []).append(k)
print(p, t.num_entries)
print("GROUPS:", "  ".join(f"{g}[{len(ks)}]" for g, ks in groups.items() if not g.startswith("n")))
for g in show:
    for k in groups.get(g, []) + ([ "n"+g] if "n"+g in groups else []):
        print("   ", k, t[k].typename, "|", t[k].title[:150])
