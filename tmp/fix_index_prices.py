# -*- coding: utf-8 -*-
"""Refresh i18n-prices keys + index.html enriched blob after Vaser name cleanup."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "price-data.json").read_text(encoding="utf-8"))

node = r"""
const fs=require('fs');const vm=require('vm');
const ctx={window:{}};vm.createContext(ctx);
vm.runInContext(fs.readFileSync('i18n-prices.js','utf8'),ctx);
process.stdout.write(JSON.stringify(ctx.window.NEURON_PRICE_I18N));
"""
i18n = json.loads(subprocess.check_output(["node", "-e", node], cwd=str(ROOT), text=True, encoding="utf-8"))

# Normalize keys: drop accidental "Vaser (васер)" if present
items_uz = {}
for k, v in i18n["items"].items():
    nk = k.replace("Vaser (васер)", "Vaser")
    items_uz[nk] = v.replace("Vaser (васер)", "Vaser") if isinstance(v, str) else v

# Ensure every catalog name has UZ; append searchable "васер" for Vaser items
missing = []
for it in data["items"]:
    name = it["name"]
    if name not in items_uz:
        missing.append(name)
        continue
    if "Vaser" in name or "VASER" in name.upper() or "Vibro" in name:
        uz = items_uz[name]
        if "васер" not in uz.lower():
            items_uz[name] = uz + " vaser васер"

if missing:
    raise SystemExit("missing uz: " + "\n".join(missing[:30]))

# EN from previous index embed + simple fallbacks
html = (ROOT / "index.html").read_text(encoding="utf-8")
hm = re.search(r"window\.NEURON_PRICES\s*=\s*(\{.*?\});", html, re.S)
old_embed = json.loads(hm.group(1)) if hm else {"items": []}
EN = {}
for it in old_embed.get("items", []):
    n = it.get("name_ru") or it.get("name")
    if n and it.get("name_en"):
        EN[n.replace("Vaser (васер)", "Vaser")] = it["name_en"].replace("Vaser (васер)", "Vaser")

# Fill EN gaps with RU for safety (should be few)
for it in data["items"]:
    if it["name"] not in EN:
        # keep previous if only Vaser alias differed
        EN[it["name"]] = it["name"]

CAT_UZ = i18n["categories"]
CAT_EN = {
    "Биохимические анализы": "Biochemistry",
    "Гематология и трансфузиология": "Hematology and transfusion medicine",
    "Иммунофлюоресцентный анализ и ревмопробы": "Immunofluorescence and rheumatic tests",
    "ИХЛА — гормоны, инфекции, маркеры": "CLIA — hormones, infections, markers",
    "Клинические анализы": "Clinical laboratory tests",
    "Коагулограмма": "Coagulation panel",
    "Онкомаркеры": "Tumor markers",
    "УЗИ и ЦДС": "Ultrasound and duplex",
    "Лучевая диагностика — МРТ": "Diagnostic imaging — MRI",
    "Лучевая диагностика — МСКТ (КТ)": "Diagnostic imaging — MSCT (CT)",
    "Нейрохирургия": "Neurosurgery",
    "Хирургия": "Surgery",
    "Эстетическая хирургия": "Aesthetic surgery",
}

# Prefer richer EN from old embed names that still match
for it in old_embed.get("items", []):
    n = (it.get("name_ru") or it.get("name") or "").replace("Vaser (васер)", "Vaser")
    if n in {x["name"] for x in data["items"]} and it.get("name_en"):
        EN[n] = it["name_en"].replace("Vaser (васер)", "VASER").replace("Vaser", "VASER") if False else it["name_en"]

# Load EN map from sync script constants file if present in tmp
en_path = ROOT / "tmp" / "en_new.json"
if en_path.exists():
    EN.update(json.loads(en_path.read_text(encoding="utf-8")))

# Rebuild EN for new names from the sync script's EN dict by execing a snippet
# Pull from sync_price_i18n.py EN = {...} via regex is heavy; instead use node+previous
# For any item still EN==RU and is new aesthetic/surgery/us/neuro, keep RU for now only if unavoidable

enriched = []
for it in data["items"]:
    name = it["name"]
    cat = it["category"]
    enriched.append(
        {
            "category": cat,
            "name": name,
            "price": it["price"],
            "name_ru": name,
            "name_uz": items_uz[name],
            "name_en": EN.get(name, name),
            "category_ru": cat,
            "category_uz": CAT_UZ.get(cat, cat),
            "category_en": CAT_EN.get(cat, cat),
        }
    )

# Write i18n-prices
out_i18n = {
    "categories": CAT_UZ,
    "short": i18n["short"],
    "items": {k: items_uz[k] for k in sorted({i["name"] for i in data["items"]})},
}
(ROOT / "i18n-prices.js").write_text(
    "/**\n * Uzbek translations for NeurON price catalog (RU name → UZ Latin).\n */\n"
    "window.NEURON_PRICE_I18N = "
    + json.dumps(out_i18n, ensure_ascii=False, indent=2)
    + ";\n",
    encoding="utf-8",
)

blob = "window.NEURON_PRICES = " + json.dumps(
    {
        "updated": data["updated"],
        "currency": data["currency"],
        "categories": data["categories"],
        "items": enriched,
    },
    ensure_ascii=False,
    separators=(",", ":"),
) + ";"

html2, n = re.subn(r"window\.NEURON_PRICES\s*=\s*\{.*?\};", blob, html, count=1, flags=re.S)
if n != 1:
    raise SystemExit(f"replace count {n}")
html2 = html2.replace("09.09.2026", "30.11.2026")
(ROOT / "index.html").write_text(html2, encoding="utf-8")

# Count EN still equal to RU among new categories
new_cats = {"УЗИ и ЦДС", "Хирургия", "Эстетическая хирургия", "Нейрохирургия"}
still_ru = [i["name"] for i in enriched if i["category"] in new_cats and i["name_en"] == i["name_ru"]]
print("index+i18n refreshed; items", len(enriched), "en-still-ru in new cats", len(still_ru))
if still_ru[:5]:
    print(" sample", still_ru[:5])
