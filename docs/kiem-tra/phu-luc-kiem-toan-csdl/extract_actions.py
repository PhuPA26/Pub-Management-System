"""Trích nút thao tác và nhãn trạng thái (badge, chip, tag) của từng màn."""
import re, sys, os, glob
sys.stdout.reconfigure(encoding="utf-8")
root = sys.argv[1]
files = sorted(glob.glob(os.path.join(root, "F1-*.jsx")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
def clean(s):
    s = re.sub(r"<Icon[^>]*/>", "", s)
    s = re.sub(r"\{[^{}]*\}", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()
for f in files:
    src = open(f, encoding="utf-8").read()
    name = os.path.basename(f)[:-4]
    btns = [clean(m) for m in re.findall(r"<button[^>]*>(.*?)</button>", src, re.S)]
    badges = [clean(m) for m in re.findall(r'<span className="(?:badge|chip|tag|pill|st)[^"]*"[^>]*>(.*?)</span>', src, re.S)]
    badges += re.findall(r'(?:trangThai|tt|st|status)\s*:\s*"([^"]+)"', src)
    opts = [clean(m) for m in re.findall(r"<option[^>]*>(.*?)</option>", src, re.S)]
    u = lambda xs: list(dict.fromkeys(x for x in xs if x and len(x) < 60))
    print(f"## {name}")
    print("  nút:", " | ".join(u(btns)))
    print("  trạng thái:", " | ".join(u(badges))[:500])
    if opts: print("  lựa chọn:", " | ".join(u(opts))[:400])
