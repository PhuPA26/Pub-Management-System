import sqlite3, re, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(sys.argv[1])
for n, sql in c.execute("select name,sql from sqlite_master where type='table' order by name"):
    for col, vals in re.findall(r"(\w+)\s+TEXT[^,]*?CHECK\s*\(\s*\w+\s+IN\s*\(([^)]*)\)", sql, re.S):
        v = re.sub(r"\s+", " ", vals)
        print(n + "." + col + ": " + v)
