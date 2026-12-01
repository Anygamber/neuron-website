# -*- coding: utf-8 -*-
"""Strip trailing ' vaser васер' from UZ names; add hay alias in index.html."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = " vaser васер"

# --- i18n-prices.js ---
node = r"""
const fs = require('fs');
const vm = require('vm');
const ctx = { window: {} };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync('i18n-prices.js', 'utf8'), ctx);
process.stdout.write(JSON.stringify(ctx.window.NEURON_PRICE_I18N));
"""
obj = json.loads(subprocess.check_output(["node", "-e", node], cwd=str(ROOT), text=True, encoding="utf-8"))
changed_i18n = []
for k, v in list(obj["items"].items()):
    if isinstance(v, str) and TOKEN in v:
        nv = v.replace(TOKEN, "").rstrip()
        # also catch endswith
        if nv.endswith(TOKEN.strip()):
            nv = nv[: -len(TOKEN.strip())].rstrip()
        while nv.endswith(" vaser") or nv.endswith(" васер"):
            nv = nv.rsplit(" ", 1)[0]
        obj["items"][k] = nv
        changed_i18n.append((k, v, nv))

header = (
    "/**\n"
    " * Uzbek translations for NeurON price catalog (RU name → UZ Latin).\n"
    " */\n"
)
(ROOT / "i18n-prices.js").write_text(
    header + "window.NEURON_PRICE_I18N = " + json.dumps(obj, ensure_ascii=False, indent=2) + ";\n",
    encoding="utf-8",
)

# --- index.html NEURON_PRICES name_uz ---
html = (ROOT / "index.html").read_text(encoding="utf-8")
m = re.search(r"window\.NEURON_PRICES\s*=\s*(\{.*?\});", html, re.S)
if not m:
    raise SystemExit("NEURON_PRICES not found")
prices = json.loads(m.group(1))
changed_embed = []
for it in prices["items"]:
    uz = it.get("name_uz") or ""
    if TOKEN in uz or uz.endswith("vaser васер") or " vaser васер" in uz:
        old = uz
        nv = uz.replace(TOKEN, "").rstrip()
        it["name_uz"] = nv
        changed_embed.append((it["name"], old, nv))

blob = "window.NEURON_PRICES = " + json.dumps(prices, ensure_ascii=False, separators=(",", ":")) + ";"
html2, n = re.subn(r"window\.NEURON_PRICES\s*=\s*\{.*?\};", blob, html, count=1, flags=re.S)
if n != 1:
    raise SystemExit(f"blob replace count={n}")

# --- hay aliases in renderPrices / search index ---
# Two hay builders that include name fields
old_hay1 = (
    "hay: [it.name, it.name_ru, it.name_uz, it.name_en, it.category, "
    "it.category_ru, it.category_uz, it.category_en, it.price, priceUz].join(\" \").toLowerCase(),"
)
new_hay1 = (
    "hay: [it.name, it.name_ru, it.name_uz, it.name_en, it.category, "
    "it.category_ru, it.category_uz, it.category_en, it.price, priceUz, "
    "(/vaser/i.test([it.name, it.name_ru, it.name_uz, it.name_en].join(\" \")) ? \"васер\" : \"\")"
    "].join(\" \").toLowerCase(),"
)
old_hay2 = (
    "const hay = [i.name, i.name_ru, i.name_uz, i.name_en, i.category, "
    "i.category_ru, i.category_uz, i.category_en, i.price, locPrice(i.price)].join(\" \").toLowerCase();"
)
new_hay2 = (
    "const hay = [i.name, i.name_ru, i.name_uz, i.name_en, i.category, "
    "i.category_ru, i.category_uz, i.category_en, i.price, locPrice(i.price), "
    "(/vaser/i.test([i.name, i.name_ru, i.name_uz, i.name_en].join(\" \")) ? \"васер\" : \"\")"
    "].join(\" \").toLowerCase();"
)

if old_hay1 not in html2:
    raise SystemExit("hay1 not found")
if old_hay2 not in html2:
    raise SystemExit("hay2 not found")
html2 = html2.replace(old_hay1, new_hay1, 1).replace(old_hay2, new_hay2, 1)

(ROOT / "index.html").write_text(html2, encoding="utf-8")

print("i18n-prices.js:", len(changed_i18n))
for k, o, nv in changed_i18n:
    print(f"  {k}")
    print(f"    {o!r} -> {nv!r}")
print("index name_uz:", len(changed_embed))
for name, o, nv in changed_embed:
    print(f"  {name}")
    print(f"    {o!r} -> {nv!r}")
