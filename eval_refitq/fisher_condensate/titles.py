import sys, uproot
t = uproot.open(sys.argv[1])["Events"]
for b in sys.argv[2:]:
    print(b, "|", t[b].title)
