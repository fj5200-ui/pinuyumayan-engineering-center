#!/usr/bin/env python3
"""Build the user-approved upgrade page and publish verified registry counters.
Run on the engineering host, then transfer ONLY the public dist files under the
authorized production release lock. No production activation is performed here.
"""
import argparse, datetime as dt, hashlib, json, os, pathlib, re, shutil, tempfile, urllib.request

REPO="fj5200-ui/pinuyumayan-engineering-center"
ASSET_SHA="8b1e3a1a16d3c37e32050360d8152f30d87113d855d255845f2c89fb424ffd91"
HTML='''<!doctype html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>系統升級中｜卑南族文化綜合平台</title><link rel="stylesheet" href="/__pinu_upgrade/upgrade.css"><script src="/__pinu_upgrade/upgrade.js" defer></script></head>
<body><main class="page"><h1 class="sr-only">卑南族文化綜合平台：系統升級中</h1>
<section class="art" aria-label="系統升級中"><img src="/__pinu_upgrade/upgrade-original.png" width="1536" height="864" alt="卑南族文化綜合平台系統升級中插畫">
<div class="track" id="track" role="progressbar" aria-label="已通過實作驗收的工程進度" aria-valuemin="0" aria-valuemax="100" aria-valuetext="等待已驗證的工程進度"><div id="fill" class="fill"></div><span id="percent" class="percent">—</span></div></section>
<section class="status"><p class="eyebrow">工程實作進度</p><p id="summary" class="summary" role="status" aria-live="polite">等待已驗證的工程進度</p><p id="verification" class="details">正式環境驗收：待更新</p><p id="updated" class="details">尚未取得進度資料</p><a class="admin" href="https://cms.pinuyumayan.tw/">管理入口</a><noscript><p class="details">請啟用 JavaScript 顯示最新工程進度；管理入口仍可使用。</p></noscript></section>
</main></body></html>'''
CSS='''*{box-sizing:border-box}html{font-family:system-ui,-apple-system,BlinkMacSystemFont,"Noto Sans TC",sans-serif;background:#eef4f2;color:#142a40}body{margin:0;min-height:100svh;display:grid;place-items:center}.page{width:min(100%,1200px);padding:clamp(8px,2vw,24px)}.art{position:relative;overflow:hidden;border-radius:clamp(8px,2vw,24px);aspect-ratio:16/9;background:#e7f0f5;box-shadow:0 10px 32px #172b4220}.art img{display:block;width:100%;height:auto}.track{position:absolute;left:29.73%;top:59.25%;width:40.13%;height:5.2%;isolation:isolate;border-radius:999px;overflow:hidden;background:#d0cfd4;box-shadow:inset 0 2px 4px #263b4435;display:flex;align-items:center;justify-content:center}.fill{position:absolute;inset:0 auto 0 0;width:0%;background:repeating-linear-gradient(125deg,#0065bf 0 15px,#0879d8 15px 30px);border-radius:999px;transition:width 700ms ease-out}.percent{position:relative;z-index:1;color:#102842;background:#fffffff2;border-radius:999px;font-size:clamp(10px,2vw,24px);font-weight:850;font-variant-numeric:tabular-nums;padding:0 .55em;line-height:1.35;white-space:nowrap}.status{text-align:center;padding:14px 8px 6px}.eyebrow{font-size:.85rem;letter-spacing:.08em;font-weight:650;margin:0;color:#435c70}.summary{font-size:clamp(1rem,2.5vw,1.35rem);font-weight:750;margin:7px 0}.details{font-size:.86rem;color:#465a6b;line-height:1.55;margin:4px 0}.admin{display:inline-flex;min-height:44px;min-width:132px;align-items:center;justify-content:center;margin-top:14px;padding:10px 20px;background:#17334b;color:white;border-radius:12px;text-decoration:none;font-weight:750}.admin:focus-visible{outline:3px solid #0868c2;outline-offset:4px}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}@media(max-width:600px){.track{overflow:visible}.percent{font-size:clamp(12px,2.4vw,16px);line-height:1.25}}@media(max-width:420px){.page{padding:8px}.status{padding-top:16px}}@media(prefers-reduced-motion:reduce){.fill{transition:none}}'''
JS='''"use strict";
const track=document.getElementById("track"),fill=document.getElementById("fill"),percent=document.getElementById("percent"),summary=document.getElementById("summary"),verification=document.getElementById("verification"),updated=document.getElementById("updated");
let latest=null, busy=false;
const validInt=n=>Number.isSafeInteger(n)&&n>=0;
function validate(x){if(!x||x.schema!==1||!["total","implemented","production_verified","acceptance_total","acceptance_verified","basis_points","projects"].every(k=>validInt(x[k]))||x.total<1||x.projects<1||x.implemented>x.total||x.production_verified>x.implemented||x.acceptance_verified>x.acceptance_total||x.basis_points!==Math.floor(x.implemented*10000/x.total)||!Number.isFinite(Date.parse(x.updated_at)))throw Error("invalid progress");return x;}
function render(x,stale=false){const p=x.basis_points/100;fill.style.width=p+"%";percent.textContent=p.toFixed(2)+"%";track.setAttribute("aria-valuenow",String(p));track.setAttribute("aria-valuetext",p.toFixed(2)+"%，"+x.implemented+" / "+x.total+" 項實作驗收通過");summary.textContent=x.implemented.toLocaleString("zh-TW")+" / "+x.total.toLocaleString("zh-TW")+" 項實作驗收通過"+(stale?"（上次確認值）":"");verification.textContent="正式工項驗收："+x.production_verified.toLocaleString("zh-TW")+" / "+x.total.toLocaleString("zh-TW")+"；原訂驗收："+x.acceptance_verified+" / "+x.acceptance_total;updated.textContent=(stale?"資料更新待確認｜":"資料更新｜")+new Date(x.updated_at).toLocaleString("zh-TW",{timeZone:"Asia/Taipei"})+"（台灣時間）";}
async function refresh(){if(busy)return;busy=true;let ctl=new AbortController();let timeout=setTimeout(()=>ctl.abort(),8000);try{const r=await fetch("/__pinu_upgrade/progress.json",{cache:"no-store",credentials:"same-origin",signal:ctl.signal});if(!r.ok)throw Error("HTTP "+r.status);const x=validate(await r.json());if(latest&&Date.parse(x.updated_at)<Date.parse(latest.updated_at))throw Error("old snapshot");latest=x;render(x,Date.now()-Date.parse(x.updated_at)>7200000);}catch(e){if(latest)render(latest,true);else{summary.textContent="工程進度待確認";updated.textContent="目前無法取得已驗證的進度資料";track.removeAttribute("aria-valuenow");}}finally{clearTimeout(timeout);busy=false;}}
refresh();setInterval(refresh,15000);document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh();});'''
def exact_nonnegative(value):
    if type(value) is not int or value < 0 or value > 1_000_000:
        raise ValueError("invalid count")
    return value

def projection(registry, stamp):
    if registry.get("repository") != REPO or registry.get("branch") != "main":
        raise ValueError("wrong registry")
    rows=registry.get("projects")
    if not isinstance(rows,list) or not rows or len(rows)>1000:raise ValueError("invalid projects")
    ids=set(); total=implemented=production=acceptance_total=acceptance_verified=0
    for p in rows:
        ident=p.get("id")
        if not isinstance(ident,str) or not ident or ident in ids:raise ValueError("duplicate/invalid project")
        ids.add(ident)
        t,i,v,a,av=[exact_nonnegative(p[k]) for k in ("tasks_total","implementation_passed","production_passed","acceptance_total","acceptance_verified")]
        if v>i or i>t or av>a:raise ValueError("inconsistent counters")
        total+=t;implemented+=i;production+=v;acceptance_total+=a;acceptance_verified+=av
    if not total:raise ValueError("empty total")
    return dict(schema=1,projects=len(ids),total=total,implemented=implemented,production_verified=production,acceptance_total=acceptance_total,acceptance_verified=acceptance_verified,basis_points=(implemented*10000)//total,updated_at=stamp)

def atomic_write(path,data):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".new-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.chmod(tmp,0o644);os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Pinuyumayan-UEO-progress/1","Accept":"application/json","Cache-Control":"no-cache"})
    with urllib.request.urlopen(req,timeout=25) as r:
        raw=r.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("oversized source")
    return json.loads(raw)

def refresh(root):
    commit=get_json("https://api.github.com/repos/"+REPO+"/commits/main")
    sha=commit["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}",sha):raise ValueError("invalid commit")
    registry=get_json("https://raw.githubusercontent.com/"+REPO+"/"+sha+"/registry.json")
    stamp=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    data=projection(registry,stamp)
    public=root/"dist/__pinu_upgrade/progress.json"
    atomic_write(public,(json.dumps(data,separators=(",",":"))+"\n").encode())
    atomic_write(root/"source/last-source-commit.txt",(sha+"\n").encode())
    print(json.dumps({"source_commit":sha,"public_progress":data},ensure_ascii=False))
    return data

def build(root):
    asset=root/"source/upgrade-original.png"
    if hashlib.sha256(asset.read_bytes()).hexdigest()!=ASSET_SHA:raise ValueError("original asset mismatch")
    dist=root/"dist";pub=dist/"__pinu_upgrade"
    atomic_write(dist/"index.html",HTML.encode())
    atomic_write(pub/"upgrade.css",CSS.encode())
    atomic_write(pub/"upgrade.js",JS.encode())
    atomic_write(pub/"upgrade-original.png",asset.read_bytes())
    return refresh(root)

def selftest():
    reg={"repository":REPO,"branch":"main","projects":[{"id":"A","tasks_total":10,"implementation_passed":0,"production_passed":0,"acceptance_total":3,"acceptance_verified":0},{"id":"B","tasks_total":30,"implementation_passed":0,"production_passed":0,"acceptance_total":9,"acceptance_verified":0}]}
    stamp="2026-12-02T03:00:00+00:00"
    assert projection(reg,stamp)["basis_points"]==0
    reg["projects"][0]["implementation_passed"]=10;reg["projects"][1]["implementation_passed"]=10
    assert projection(reg,stamp)["basis_points"]==5000
    reg["projects"][1]["implementation_passed"]=30
    assert projection(reg,stamp)["basis_points"]==10000
    assert projection(reg,stamp)["production_verified"]==0
    reg["projects"][1]["tasks_total"]=40
    assert projection(reg,stamp)["basis_points"]==8000
    reg["projects"][1]["production_passed"]=31
    try:projection(reg,stamp)
    except ValueError:pass
    else:raise AssertionError("invalid counters accepted")
    print("PROJECTION_TEST_PASS_ZERO_HALF_FULL_SCOPE_EXPANSION_SEPARATE_VERIFICATION_INVALID_REJECTED")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=["build","refresh","test"])
    p.add_argument("--root",type=pathlib.Path,default=pathlib.Path("/opt/pinu-ueo/upgrade-mode"))
    a=p.parse_args()
    if a.command=="test":selftest()
    elif a.command=="build":build(a.root)
    else:refresh(a.root)
