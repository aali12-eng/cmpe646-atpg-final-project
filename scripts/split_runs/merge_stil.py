# merge_stil.py OUT tag:file tag:file ...  -> one STIL: header of the first file, then every file's
# patterns in order (labels prefixed with tag_ so they stay unique)
import re, sys
out_name, items = sys.argv[1], [a.split(":", 1) for a in sys.argv[2:]]
out = []
for i, (tag, f) in enumerate(items):
    lines = open(f).read().splitlines()
    p = next(j for j, l in enumerate(lines) if l.startswith('Pattern "_pattern_"'))
    end = max(j for j, l in enumerate(lines) if l.strip() == "}")
    m = next(j for j, l in enumerate(lines) if j > p and 'Macro "test_setup"' in l)
    if i == 0: out += lines[:m]
    body = [re.sub(r'^(\s*)"([^"]+)":', r'\1"%s_\2":' % tag, l) for l in lines[m:end]]
    out += body
    print("  %-50s patterns: %d" % (f.split("/")[-1], sum(1 for l in body if re.search(r'"%s_pattern \d+"' % tag, l))))
out.append("}")
open(out_name, "w").write("\n".join(out) + "\n")
