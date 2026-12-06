#!/usr/bin/env python3
"""Apply the 'premium' grade to every b-roll shot: per-shot exposure analysis + shared look.
Run after tools/gen.py (gen.py rewrites index.html, so re-run this afterwards)."""
import json, subprocess, re
LOOK = {"adjust":{"exposure":0.06,"highlights":-0.5,"shadows":0.2,"whites":0.05,"blacks":-0.12,"contrast":0.22,
        "temperature":0.16,"tint":0.03,"vibrance":0.3,"saturation":0.05},"details":{"vignette":0.35,"grain":0.06}}
ids = re.findall(r'<video id="(v-s\w+)"', open("index.html").read())
cache = {}
try: cache = json.load(open("tools/grade_analysis.json"))
except Exception: pass
for vid in ids:
    if vid not in cache:
        r = json.loads(subprocess.check_output(["npx","hyperframes","media-treatment","--selector",f"#{vid}","--analyze","--json"], stderr=subprocess.DEVNULL))
        cache[vid] = r.get("suggestedPatch",{}).get("adjust",{})
    g = json.loads(json.dumps(LOOK))
    a = cache[vid]
    g["adjust"]["exposure"] = round(max(-0.4, min(0.4, g["adjust"]["exposure"] + a.get("exposure",0)*0.8)), 3)
    g["adjust"]["contrast"] = round(g["adjust"]["contrast"] + a.get("contrast",0)*0.5, 3)
    for k in ("temperature","tint"):
        g["adjust"][k] = round(g["adjust"][k] + a.get(k,0)*0.7, 3)
    subprocess.run(["npx","hyperframes","media-treatment","--selector",f"#{vid}","--grading",json.dumps(g),"--apply","--json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(vid, g["adjust"]["exposure"], flush=True)
json.dump(cache, open("tools/grade_analysis.json","w"), indent=1)
