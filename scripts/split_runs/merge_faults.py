import sys, collections
base, slices, out = sys.argv[1], sys.argv[2:-1], sys.argv[-1]
def groups(f):
    g = []
    for l in open(f):
        if not l.strip(): continue
        cls = l.split()[1]
        if cls != "--" or not g: g.append([l])
        else: g[-1].append(l)
    return g
keep = [g for g in groups(base) if g[0].split()[1] not in ("NC", "NO")]
sl = [g for f in slices for g in groups(f)]
nb = sum(len(g) for g in keep); ns = sum(len(g) for g in sl)
pins = collections.Counter(l.split()[0] + " " + l.split()[2] for g in keep + sl for l in g)
print("base kept", nb, "slices", ns, "total", nb + ns, "duplicates", sum(1 for v in pins.values() if v > 1))
print("slice classes", collections.Counter(l.split()[1] for g in sl for l in g))
open(out, "w").writelines(l for g in keep + sl for l in g)
