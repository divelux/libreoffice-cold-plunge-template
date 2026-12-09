#!/usr/bin/env python3
"""Build 30 random variants, let LibreOffice compute them, compare with cold-plunge-calc (node)."""
import json, os, random, subprocess, sys, tempfile, csv, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CALC = os.environ.get("CALC", os.path.join(ROOT, "tests", "cold-plunge-calc.js"))
random.seed(7); T = tempfile.mkdtemp(); cases = []
for i in range(30):
    shape = random.choice(["Round", "Rectangle", "Oval"])
    start = round(random.uniform(55, 85), 1); target = round(random.uniform(38, start - 3), 1)
    c = {"ice": {"vol": round(random.uniform(40, 200), 1), "start": start, "target": target, "bag": random.choice([5, 7, 10, 20]),
                 "price": round(random.uniform(1.5, 6), 2), "icet": round(random.uniform(0, 31), 1), "loss": round(random.uniform(0, 0.5), 2)},
         "tub": {"shape": shape, "height": round(random.uniform(24, 36), 1), "depth": round(random.uniform(18, 26), 1),
                 "diam": round(random.uniform(30, 48), 1), "len": round(random.uniform(48, 72), 1), "wid": round(random.uniform(24, 34), 1),
                 "body": random.choice([0, 120, 160, 200, 240])}}
    cases.append(c)
    subprocess.run([sys.executable, os.path.join(ROOT, "src", "build.py"), f"{T}/c{i:02d}.xlsx", "--inputs", json.dumps(c)], check=True)
prof = f"file://{T}/prof"
for sheet in (1, 2):
    os.makedirs(f"{T}/s{sheet}", exist_ok=True)
    subprocess.run(["soffice", f"-env:UserInstallation={prof}", "--headless", "--convert-to",
                    f"csv:Text - txt - csv (StarCalc):44,34,76,1,,1033,false,true,false,false,false,{sheet}", "--outdir", f"{T}/s{sheet}"]
                   + sorted(glob.glob(f"{T}/c*.xlsx")), check=True, capture_output=True)
node = r"""
const c=require(process.argv[1]); const cs=JSON.parse(process.argv[2]); const out=[];
for (const x of cs){ const i=x.ice,t=x.tub; const r=c.iceNeeded(i.vol,i.start,i.target,{bag:i.bag,pricePerBag:i.price,iceTemp:i.icet,loss:i.loss});
 const sh={Round:'round',Rectangle:'rect',Oval:'oval'}[t.shape]; let v=null; try{v=c.tubVolume(sh,t.height,t.depth,{diameter:t.diam,length:t.len,width:t.wid,bodyWeight:t.body});}catch(e){}
 out.push({ice:r.ice,bags:r.bags,cost:r.cost,rise:r.waterRise,fill:v&&v.fill,brim:v&&v.brim,depth:v&&v.fillDepth,load:v&&v.floorLoad});}
console.log(JSON.stringify(out));"""
want = json.loads(subprocess.run(["node", "-e", node, CALC, json.dumps(cases)], capture_output=True, text=True, check=True).stdout)
def cell(path, ref):
    rows = list(csv.reader(open(path, encoding="utf-8"))); col = ord(ref[0]) - 65; r = int(ref[1:]) - 1
    return rows[r][col] if r < len(rows) and col < len(rows[r]) else ""
def f(x): return float(x) if x not in ("", None) else None
bad = 0; n = 0
for i, w in enumerate(want):
    s1 = glob.glob(f"{T}/s1/c{i:02d}*.csv")[0]; s2 = glob.glob(f"{T}/s2/c{i:02d}*.csv")[0]
    got = {"ice": f(cell(s1, "B12")), "bags": f(cell(s1, "B14")), "cost": f(cell(s1, "B15")), "rise": f(cell(s1, "B16")),
           "brim": f(cell(s2, "B12")), "fill": f(cell(s2, "B13")), "depth": f(cell(s2, "B14")), "load": f(cell(s2, "B16"))}
    for k, v in got.items():
        n += 1; e = w[k]
        if e is None and v is None: continue
        tol = 0.051 if k not in ("bags",) else 0
        if e is None or v is None or abs(v - e) > tol + 1e-6 * abs(e):
            bad += 1; print("MISMATCH", i, k, v, e)
print(f"{n - bad}/{n} values match")
sys.exit(1 if bad else 0)
