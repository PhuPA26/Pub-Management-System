"""Trích nhãn trường, tiêu đề cột, nút và lời gọi API của từng màn F1-x-y.jsx."""
import re, sys, os, glob
sys.stdout.reconfigure(encoding="utf-8")
root = sys.argv[1]
files = sorted(glob.glob(os.path.join(root, "F1-*.jsx")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
def clean(s):
    s = re.sub(r"\{[^{}]*\}", "…", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()
for f in files:
    src = open(f, encoding="utf-8").read()
    name = os.path.basename(f)[:-4]
    labels = [clean(m) for m in re.findall(r"<label[^>]*>(.*?)</label>", src, re.S)]
    labels += [clean(m) for m in re.findall(r'label=["\']([^"\']+)["\']', src)]
    ths = [clean(m) for m in re.findall(r"<th[^>]*>(.*?)</th>", src, re.S)]
    # mảng tiêu đề cột kiểu cols={[...]} hoặc head={[...]}
    for arr in re.findall(r"(?:cols|head|headers|columns)\s*=\s*\{\s*\[(.*?)\]\s*\}", src, re.S):
        ths += [clean(x) for x in re.findall(r'"([^"]+)"', arr)]
    btns = [clean(m) for m in re.findall(r"<button[^>]*>(.*?)</button>", src, re.S)]
    api = sorted(set(re.findall(r"\b(api\.\w+|use\w*Api\w*|fetch\w*\(|services?\.\w+)", src)))
    inputs = len(re.findall(r"<(input|select|textarea)\b", src))
    nonclick = len(re.findall(r"<button(?![^>]*onClick)(?![^>]*type=\"submit\")[^>]*>", src))
    uniq = lambda xs: list(dict.fromkeys([x for x in xs if x and x != "…"]))
    print(f"## {name} | input={inputs} | nút không onClick={nonclick}/{len(btns)} | api={','.join(api) or '-'}")
    print("  trường:", "; ".join(uniq(labels))[:600])
    print("  cột:", "; ".join(uniq(ths))[:600])
