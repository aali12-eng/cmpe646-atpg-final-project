# split the not-detected faults (NC/NO + their "--" equivalents) of a fault list into K slices, round robin
import sys, collections
src, k, prefix = sys.argv[1], int(sys.argv[2]), sys.argv[3]
groups = []
for l in open(src):
    if not l.strip(): continue
    c = l.split()[1]
    if c != "--" or not groups: groups.append([l])
    else: groups[-1].append(l)
nd = [g for g in groups if g[0].split()[1] in ("NC", "NO")]
sl = [[] for _ in range(k)]
for i, g in enumerate(nd): sl[i % k].extend(g)
for i, s in enumerate(sl, 1): open("%s_%d.txt" % (prefix, i), "w").writelines(s)
n = [len(s) for s in sl]
allp = collections.Counter(l.split()[0] + l.split()[2] for s in sl for l in s)
print(src.split("/")[-1], "ND", sum(n), "slices", n, "dups", sum(v > 1 for v in allp.values()))
