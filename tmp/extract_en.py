# -*- coding: utf-8 -*-
import json
from pathlib import Path

t = Path("tmp/sync_price_i18n.py").read_text(encoding="utf-8")
t = t.replace("Vaser (васер)", "Vaser")
start = t.index("EN = {")
i = start + len("EN = ")
depth = 0
end = None
for j, ch in enumerate(t[i:], i):
    if ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            end = j + 1
            break
EN = eval(t[i:end])
Path("tmp/en_new.json").write_text(json.dumps(EN, ensure_ascii=False, indent=2), encoding="utf-8")
print("en keys", len(EN))
