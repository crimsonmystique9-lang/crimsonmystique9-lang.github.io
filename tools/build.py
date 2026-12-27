import os, json, shutil, html, re, sys, base64, datetime, urllib.request
from zoneinfo import ZoneInfo
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root = published site
DATA=ROOT+'/data'; BASE='https://crimsonmystique9-lang.github.io'
# v20.0: downloads are hosted on Google Drive (no GitHub release binaries). data/releases.json is the source of truth:
# newest first, each {tag,name,date,body,assets:{file name: Drive link}}. Add a release with tools/add_release.py.
REL=BASE+'/patch-notes/'
NY=ZoneInfo('America/New_York')
TODAY=datetime.date.fromisoformat(os.environ['FF_TODAY']) if os.environ.get('FF_TODAY') else datetime.datetime.now(NY).date()
def jload(p,d=None):
    try: return json.load(open(p))
    except Exception: return d
SITE=jload(DATA+'/site-data.json',{})
# ---- releases (public API; GITHUB_TOKEN optional for rate limits)
def fetch_releases():
    return jload(DATA+'/releases.json',[])
RELEASES=fetch_releases()
def nydate(iso):
    try: return datetime.datetime.fromisoformat(iso.replace('Z','+00:00')).astimezone(NY).date().isoformat()
    except Exception: return iso[:10]
LATEST=RELEASES[0] if RELEASES else {'tag':'v19.56','assets':{},'date':'2026-12-07'}
VER=LATEST['tag']
def asset(rx,fallback):
    for n,u in LATEST.get('assets',{}).items():
        if re.search(rx,n,re.I): return u
    return fallback
APK=asset(r'\.apk$',BASE+'/'); WIN=asset(r'windows.*\.zip$',BASE+'/'); IOS=asset(r'ios.*\.zip$',BASE+'/')
BAN=re.compile(r'\b(dev(eloper)?|co-?owner|stashx|roblox|password|anti-?cheat|ban(ned|s)?|admin|tuxxy|cheat)\b',re.I)
def clean_notes(body):
    body=re.split(r'\n\s*(how to install|downloads?:)',body,flags=re.I)[0]
    out=[]
    for ln in body.splitlines():
        t=ln.strip().lstrip('-*• ').strip()
        t=re.sub(r'^#+\s*','',t).replace('**','').strip()
        if re.match(r"^what's new in v[\d.]+:?$",t,re.I): continue
        if not t or t.lower().startswith('season:') or BAN.search(t): continue
        if t.lower().startswith('fortflix.io v'):
            rest=re.sub(r'^FortFlix\.io\s*v[\d.]+\s*(\(versionCode\s*\d+\))?\s*[-–:—:]*\s*','',t,flags=re.I).strip()
            if not rest: continue
            t=rest
        out.append(t)
    return out
# ---- season: calendar from site-data, overridable by a "season:" line in a release body
def cur_season():
    cal=sorted(SITE.get('seasons',[]),key=lambda x:x['start'])
    cur=None
    for x in cal:
        if x['start']<=TODAY.isoformat(): cur=dict(x)
    cur=cur or (dict(cal[0]) if cal else {'n':1,'name':'Season 1','sub':'','start':'2026-01-01','pal':['#110e30','#5aa8ff','#b65cff','#ffc93c']})
    for r in RELEASES:
        m=re.search(r'^\s*season:\s*(.+)$',r['body'],re.I|re.M)
        if m and nydate(r['date'])>=cur['start']:
            v=m.group(1).strip(); mm=re.match(r'(\d+)\s*[-:·]?\s*(.*)',v)
            if mm: cur['n']=int(mm.group(1)); cur['name']='Season '+mm.group(1); cur['sub']=mm.group(2) or cur.get('sub','')
            else: cur['sub']=v
            cur['from_release']=r['tag']
            break
    return cur
SEASON=cur_season()
UPDATED=max([nydate(LATEST.get('date','')),SEASON['start']])
# ---- images (box only: needs picks.txt + source screenshots); the Action reuses data/images.json
IMG={k:tuple(v) for k,v in jload(DATA+'/images.json',{}).items()}
if os.environ.get('FF_IMAGES')=='1' and os.path.exists('picks.txt'):
    from PIL import Image
    picks=[l.split() for l in open('picks.txt') if l.strip()]
    skip={'glow-off','br-ramp-rush','gunsmith-start'}
    IMG={}
    for n,f in picks:
        if n in skip: continue
        im=Image.open(f).convert('RGB')
        for w,suf in ((960,''),(480,'-s')):
            c=im.copy(); 
            if c.width>w: c=c.resize((w,round(c.height*w/c.width)),Image.LANCZOS)
            c.save(f'{ROOT}/img/{n}{suf}.webp','WEBP',quality=78,method=6)
        IMG[n]=(min(960,im.width),round(im.height*min(960,im.width)/im.width))
    # og image 1200x630
    im=Image.open([f for n,f in picks if n=='hero-planet'][0]).convert('RGB')
    W,H=im.size; th=round(W*630/1200); top=max(0,(H-th)//2)
    im.crop((0,top,W,top+th)).resize((1200,630),Image.LANCZOS).save(f'{ROOT}/img/og.jpg',quality=82)
    B='/workspace/fortflix-brand-v1958/' if os.path.exists('/workspace/fortflix-brand-v1958/icon-512-store.png') else '/workspace/fortflix-brand/'  # v19.58 new app logo (t650u)
    Image.open(B+'icon-512-store.png').convert('RGBA').resize((192,192),Image.LANCZOS).save(f'{ROOT}/img/logo.webp','WEBP',quality=85)
    shutil.copy(B+'web/favicon.ico',ROOT+'/favicon.ico'); shutil.copy(B+'web/icon-180.png',ROOT+'/img/icon-180.png'); shutil.copy(B+'web/icon-512.png',ROOT+'/img/icon-512.png')
    Image.open(B+'feature-graphic-1024x500.png').convert('RGB').save(f'{ROOT}/img/banner.webp','WEBP',quality=80)
    
    json.dump(IMG,open(DATA+'/images.json','w'))
def pic(n,alt,cap=None,eager=False):
    w,h=IMG[n]
    s=f'<figure><img src="/img/{n}.webp" srcset="/img/{n}-s.webp 480w, /img/{n}.webp 960w" sizes="(max-width:700px) 100vw, 480px" width="{w}" height="{h}" alt="{html.escape(alt)}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">'
    if cap: s+=f'<figcaption>{cap}</figcaption>'
    return s+'</figure>'
def gallery(*items): return '<div class="gal">'+''.join(pic(*i) for i in items)+'</div>'

NAV=[('/','Home'),('/modes/','Modes'),('/item-shop/','Item Shop'),('/arsenal-ship/','The Agency'),('/weapons/','Weapons'),('/battle-pass/','Battle Pass'),('/patch-notes/','Patch Notes'),('/codes/','Codes'),('/faq/','FAQ')]
CSS='''*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#0d0b24;color:#e9e7ff}
a{color:#8fd3ff}header{position:sticky;top:0;z-index:5;background:rgba(17,14,48,.96);border-bottom:1px solid #2c2766}
.bar{display:flex;align-items:center;gap:10px;padding:8px 14px;max-width:1100px;margin:auto}.brand{display:flex;align-items:center;gap:8px;color:#fff;text-decoration:none;font-weight:800;font-size:19px}.brand img{width:34px;height:34px;border-radius:8px}.brand b{color:#ffc93c}
nav{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;padding:0 10px 8px;max-width:1100px;margin:auto}nav::-webkit-scrollbar{display:none}
nav a{flex:none;color:#cfcaff;text-decoration:none;padding:7px 12px;border-radius:99px;background:#1d1950;font-size:14px;font-weight:600}nav a.on{background:linear-gradient(90deg,#5aa8ff,#b65cff);color:#fff}
main{max-width:1100px;margin:auto;padding:14px}h1{font-size:clamp(26px,7vw,44px);line-height:1.1;margin:.3em 0}h2{font-size:clamp(21px,5.5vw,30px);margin:1.4em 0 .4em;color:#fff}h3{margin:1em 0 .3em;color:#ffd36b}
.hero{position:relative;border-radius:18px;overflow:hidden;background:#000}.hero figure{margin:0}.hero{background:#17144a}.hero img{border-radius:0}.hero .txt{padding:14px 16px 16px}@media(min-width:760px){.hero img{opacity:.7}.hero .txt{position:absolute;inset:auto 0 0 0;padding:20px;background:linear-gradient(transparent,rgba(8,6,30,.95))}}
.hero h1{margin:0}.lead{font-size:17px;color:#d6d2ff}
.dl{display:grid;gap:10px;grid-template-columns:1fr;margin:16px 0}@media(min-width:640px){.dl{grid-template-columns:repeat(3,1fr)}}
.btn{display:block;text-align:center;padding:15px 12px;border-radius:14px;font-weight:800;font-size:17px;text-decoration:none;color:#1a1033;background:#ffc93c}.btn small{display:block;font-weight:600;font-size:13px;opacity:.8}.btn.b2{background:#5aa8ff}.btn.b3{background:#c78bff}
figure{margin:0}img{max-width:100%;height:auto;display:block;border-radius:12px;background:#1a1745}figcaption{font-size:13.5px;color:#b9b4e8;padding:6px 2px 0}
.gal{display:grid;gap:14px;grid-template-columns:1fr}@media(min-width:700px){.gal{grid-template-columns:1fr 1fr}}
.cards{display:grid;gap:12px;grid-template-columns:1fr}@media(min-width:640px){.cards{grid-template-columns:1fr 1fr}}@media(min-width:960px){.cards{grid-template-columns:1fr 1fr 1fr}}
.card{background:#17144a;border:1px solid #2c2766;border-radius:14px;padding:14px}.card h3{margin-top:0}.card p{margin:.3em 0}
.tag{display:inline-block;font-size:12px;font-weight:700;padding:2px 8px;border-radius:99px;background:#2b2475;color:#ffd36b;margin-right:4px}
table{width:100%;border-collapse:collapse;font-size:14.5px}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid #2c2766}th{color:#ffd36b}.tw{overflow-x:auto}
.rel{background:#17144a;border-left:4px solid #b65cff;border-radius:10px;padding:10px 14px;margin:12px 0}.rel h3{margin:.2em 0}.rel time{color:#9c97d0;font-size:13px}.rel ul{padding-left:20px;margin:.4em 0}
details{background:#17144a;border-radius:12px;padding:12px 14px;margin:10px 0}summary{font-weight:700;cursor:pointer}
footer{border-top:1px solid #2c2766;margin-top:30px;padding:18px 14px;color:#9c97d0;font-size:13.5px;text-align:center}
.crumbs{font-size:13px;color:#9c97d0}.crumbs a{color:#9c97d0}'''
CSS+='''.season{display:inline-block;margin:0 0 6px;padding:4px 12px;border-radius:99px;font-size:13.5px;color:#fff;background:linear-gradient(90deg,var(--a),var(--b))}
.codes{display:grid;gap:10px;grid-template-columns:1fr}@media(min-width:640px){.codes{grid-template-columns:1fr 1fr}}
.code{display:flex;align-items:center;gap:10px;background:#17144a;border:1px solid #2c2766;border-radius:12px;padding:10px 12px}.code .t{flex:1;min-width:0}.code code{font:700 17px/1.2 ui-monospace,Menlo,Consolas,monospace;color:#fff;letter-spacing:.5px;word-break:break-all}.code small{display:block;color:#b9b4e8;font-size:13px}
.copy{flex:none;border:0;border-radius:10px;padding:10px 14px;font-weight:800;font-size:15px;background:#ffc93c;color:#1a1033;min-width:72px}.copy.ok{background:#4ee08a}
.st{display:inline-block;font-size:11.5px;font-weight:800;padding:2px 8px;border-radius:99px;margin-bottom:3px}.st.live{background:#4ee08a;color:#08301a}.st.last{background:#ff7a59;color:#3a0d00}.st.on{background:#5aa8ff;color:#06203d}
.cd{font-weight:700;color:#ffd36b}.cal{display:grid;gap:8px;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}.day{background:#17144a;border:1px solid #2c2766;border-radius:12px;padding:10px}.day b{color:#ffd36b;display:block}.day span{display:block;font-size:13.5px;color:#cfcaff}
.steps li{margin:6px 0}'''
CSSV=str(abs(hash(CSS))%10**8) if False else __import__('hashlib').md5(CSS.encode()).hexdigest()[:8]
open(ROOT+'/style.css','w').write(CSS)

def dlbtns():
    return f'''<div class="dl"><a class="btn" data-dl="apk" href="{APK}" rel="nofollow">Android APK<small>Galaxy and other Android phones</small></a>
<a class="btn b2" data-dl="win" href="{WIN}" rel="nofollow">Windows<small>Zip · 240 FPS mode · low-end PC friendly</small></a>
<a class="btn b3" data-dl="ios" href="{IOS}" rel="nofollow">iPhone / iPad / Web<small>Zip with install steps inside</small></a></div>
<p style="font-size:13.5px;color:#9c97d0;margin-top:-4px">Current version: <b class="ver">{VER}</b>. Already have it? Install the new one right over the old app. Your locker stays. <a href="/faq/">Help</a></p>'''

GAME={"@context":"https://schema.org","@type":"VideoGame","name":"FortFlix.io","url":BASE+"/","image":BASE+"/img/og.jpg",
 "description":"FortFlix.io is an original free-to-play battle royale with building and editing. Season 3 adds Slap Swamp, the Agency base, a faction storyline, Sky Ramp 1v1 and hundreds of original skins. It plays on Android, Windows, iPhone and the web.",
 "genre":["Battle royale","Shooter","Action"],"gamePlatform":["Android","Windows","iOS","Web browser"],"operatingSystem":"Android, Windows, iOS",
 "applicationCategory":"Game","playMode":["SinglePlayer","MultiPlayer"],"numberOfPlayers":{"@type":"QuantitativeValue","minValue":1,"maxValue":100},
 "softwareVersion":VER.lstrip('v'),"dateModified":UPDATED,"inLanguage":"en","isFamilyFriendly":True,
 "offers":{"@type":"Offer","price":"0","priceCurrency":"USD","availability":"https://schema.org/InStock","url":REL},
 "author":{"@type":"Organization","name":"MAXCOM ENTERPRISES","url":BASE+"/"},"downloadUrl":[APK,WIN,IOS]}

PAGES=[]
def page(path,title,desc,body,ogimg='og',extra_ld=None,h1=None):
    url=BASE+path
    ld=[GAME] if path=='/' else [{"@context":"https://schema.org","@type":"WebPage","name":title,"url":url,"description":desc,"dateModified":UPDATED,"about":{"@type":"VideoGame","name":"FortFlix.io","url":BASE+"/"},
        "breadcrumb":{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"FortFlix.io","item":BASE+"/"},{"@type":"ListItem","position":2,"name":dict(NAV)[path],"item":url}]}}]
    if extra_ld: ld.append(extra_ld)
    ogi=BASE+('/img/og.jpg' if ogimg=='og' else f'/img/{ogimg}.webp')
    nav=''.join(f'<a href="{h}"{" class=on aria-current=page" if h==path else ""}>{t}</a>' for h,t in NAV)
    crumbs='' if path=='/' else f'<p class="crumbs"><a href="/">FortFlix.io</a> › {dict(NAV)[path]}</p>'
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{url}">
<meta name="theme-color" content="#110e30"><link rel="icon" href="/favicon.ico"><link rel="apple-touch-icon" href="/img/icon-180.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="FortFlix.io"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{ogi}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title)}"><meta name="twitter:description" content="{html.escape(desc)}"><meta name="twitter:image" content="{ogi}">
<link rel="stylesheet" href="/style.css?v={CSSV}"><script type="application/ld+json">{json.dumps(ld if len(ld)>1 else ld[0])}</script></head>
<body><header><div class="bar"><a class="brand" href="/"><img src="/img/logo.webp" width="34" height="34" alt="FortFlix.io logo"><span>FortFlix<b>.io</b></span></a></div><nav aria-label="Main">{nav}</nav></header>
<main>{crumbs}{body}</main><footer>FortFlix.io is an original game. All names, characters and art are made for FortFlix.io.<br>Updated {UPDATED} · Version <span class="ver">{VER}</span> · {html.escape(SEASON["name"])}: {html.escape(SEASON.get("sub",""))} · <a href="{REL}">All downloads</a></footer><script src="/site.js" defer></script></body></html>'''
    d=ROOT+path; os.makedirs(d,exist_ok=True); open(d+'index.html','w').write(doc); PAGES.append(path)

# ---------- PATCH NOTES
REL_NOTES=[
('v19.56','2026-12-07','Planet invasions, camps and 100+ codes',[
 'Alien ship invasions on Planet Varuun: a dropship drops armed raiders who attack from range.',
 'Skarn Outposts and new places to discover on Varuun: Crashed Hauler, Ruins, Glimmer Hollow and Outpost Pad.',
 'Planet bugs move at a fair speed and no longer get right under you.',
 'Ship camera room has a big EXIT button, and back now closes every ship panel.',
 'Over 100 new redeem codes, including one-match XP and chest boosts and the Rainbow Raider pickaxe and glider.']),
('v19.55','2026-12-07','Starship, Raids, Gunsmith, Win Pass perks',[
 'Ground-clip fix in every mode: players and bots can no longer sink into stairs, ramps, edited builds or ship decks. If you fall under the map, the game fixes it on the spot.',
 'Arsenal starship opens up behind Sector 7 with many working rooms: labs, medbay, engineering, hydroponics, armory gunsmith, holo aim trainer, comms daily missions, observation deck, investigation room, brig, cargo and security cameras.',
 'Keycards, tools and ship parts drop from 5v5 wins. New missions: Fuel the Ship, Reset Electric Power and Hyper Jump.',
 'Planet Varuun open world in Arsenal.','Raid: 5 players vs Mawgrave, the Hollow Tide (3 phases), with ship parts and loot.',
 'Gunsmith: turn the gun in 3D by touch, fit attachments that change looks and stats, and level up guns. Ability wraps and a Daily Drop.',
 'Win Pass perks: every Battle Royale win unlocks a perk in the new PERKS tab.','Item Shop: Glow Skin of the Week every Saturday.','Arsenal party fixes: friends join your Arsenal match.']),
('v19.54','2026-12-07','Arsenal aim toggle',['In Arsenal, tap AIM to lock it on. It stays aimed while you run, shoot, look or slide. Tap again to unaim.']),
('v19.53','2026-12-06','Support Series 761',['New Support Series outfit: 761, in a black suit with a plain white mask and a tactical vest, plus a "Hood Up" edit style and a matching banner.','The Support Series shop slot now rotates every 3 days.']),
('v19.52','2026-12-06','Glow Sets and free Rainbow Raider',['Glow Sets: a matching glowing outfit for every animated wrap. The headliner is Crimson King.','Free gift: Rainbow Raider for every account that opened the game by Dec 13.','New animated wraps: Vine Camo, Liquid Surge, Glitterstorm, Hexcore, Glitch Camo and Drakescale.']),
('v19.51','2026-12-06','Lobby fix, Arsenal crouch and slide',['Fixed: Quests, CHANGE MODE and READY could stop working after buying a quest pack.','CROUCH and SLIDE in every Arsenal mode. Sprint and crouch for a momentum slide, and you can shoot mid-slide.','Arsenal HUD edit is now in the pause menu and Settings.']),
('v19.50','2026-12-06','Animated weapon wraps',['Animated weapon wraps that other players can see.']),
('v19.49','2026-12-06','Arsenal 1v1 Duel and Team Rumble',['New Arsenal modes: 1v1 Duel and Team Rumble.','A cleaner Select Mode grid.']),
('v19.48','2026-12-06','First Person and Trios',['Battle Royale First Person Solo.','Trios.']),
('v19.47','2026-12-06','Space station hub',['The Arsenal space station hub arrives.']),
('v19.46','2026-12-06','Social update',['Player profiles, direct messages and party markers in Battle Royale.']),
('v19.45','2026-12-05','Arsenal shops',['Arsenal item shop, Battle Bucks shop and voucher tab.','The knife is held in the right hand and slashes diagonally.']),
('v19.44','2026-12-05','Thunderhead Castle',['A new castle landmark with a ramp up from the gate and breakable stone panels.']),
('v19.43','2026-12-05','Arsenal',['Arsenal mode joins the game.']),
('v19.42','2026-12-05','Sharper graphics',['Sharper, less pixelated graphics and lighting.','Map building fixes.']),
('v19.39','2026-12-03','Mic Up shop',['Mic Up shop, minutes and leaderboard.']),
('v19.38','2026-12-03','Smoother mobile matches',['Smoother matches on phones.','Bots build and edit better.','Skill-based matchmaking.']),
('v19.36','2026-12-01','Faster start-up',['Gifts and rewards no longer slow down the first seconds after you sign in.']),
('v19.35','2026-12-01','Hit registration and voucher rotation',['Much better hit registration, even while moving.','The voucher shop rotates every 3 days.']),
('v19.34','2026-11-30','Faster Locker',['The Locker loads much faster.','Contrail trails show while you skydive.']),
('v19.33','2026-11-30','FFWC Championship',['FFWC championship, skin cups, a Leaderboard tab and a Compete tab.','Bots wear Season 1 skins.']),
('v19.32','2026-11-30','Frostfall Gifts',['Frostfall Gifts: a free winter reward track.','Minimap in mode arenas.']),
('v19.31','2026-11-30','Tycoons and adventures',['Two tycoons (including Robot Space Base) and two adventure maps (Frozen Temple and Sky Island).']),
('v19.30','2026-11-29','Map overhaul',['Map overhaul with new named spots: Mirrormere, Skyneedle Square, Duskwhistle Manor, Prism Plaza and Glintdeep Mine.','December winter event chain.','More rare drop skins.']),
('v19.29','2026-11-29','Account Level Pass',['A forever Account Level Pass with skins and level styles.']),
('v19.28','2026-11-29','Build and performance',['Build and edit fixes and sensitivity settings.','Better performance on phones like the Galaxy A16.','Streamer mode, sprint and mantle.']),
('v19.27','2026-11-29','Pillars gifts',['Pillars gives everyone a random item every 10 seconds.','Android notifications.']),
('v19.26','2026-11-28','Pillars and Discover',['New Pillars mode and the Discover mode browser.']),
('v19.25','2026-11-28','Multiplayer fix',['Phones on different graphics settings can now play together.']),
('v19.23','2026-11-28','Voice chat',['Party chat and game chat, push-to-talk, and muting other players.']),
('v19.22','2026-11-28','Summer skins',['Summer outfits return, and hair and clothes move naturally.']),
('v19.20','2026-11-27','Alien story',['A weekly alien story event with a crash site, bosses, Season 2 gear, text chat, sprays and emote icons.']),
('v19.19','2026-11-27','Seasons',['158 original outfits and a seasons calendar for Seasons 2 to 6.']),
]
known={v for v,_,_,_ in REL_NOTES}
for r in reversed(RELEASES):
    if r['tag'] not in known:
        t=re.sub(r'^FortFlix\.io\s*v[\d.]+\s*[-–:]\s*','',r['name']); REL_NOTES.insert(0,(r['tag'],nydate(r['date']),t,clean_notes(r['body'])))
REL_NOTES.sort(key=lambda x:[int(p) for p in re.findall(r'\d+',x[0])],reverse=True)
REL_TITLES={'v21.0.38':'Slap Swamp, Slushlie, the Agency and the faction storyline','v21.0.39':'New Sky Ramp 1v1 Arena and map polish','v21.0.40':'OG island terrain restored','v21.0.42':'Rivers, the Agency and the Slap Works vault','v21.0.44':'Water, OG trees, cliff supports and bridge fixes','v21.0.45':'Breakable trucks, trailers, signs, camps and lamps','v21.0.46':'Haunting Hollow, dark roads, OG pines and the Magmaw Quarry bridge','v21.0.47':'Seamless water at the inland pools'}
_fixed=[]
for v,d,t,li in REL_NOTES:
    t=re.sub(r'^FortFlix\.io\s*v?[\d.]+\s*[-–:]?\s*','',t.strip()).strip()
    if not t or re.fullmatch(r'v?[\d.]+',t) or t.lower().startswith("what's new"):
        t=REL_TITLES.get(v) or (re.split(r'(?<=[.!])\s',li[0])[0].rstrip('.') if li else 'Update')
        if len(t)>90: t=t[:87].rstrip()+'...'
    _fixed.append((v,d,t,li))
REL_NOTES=_fixed
LATEST_SUMMARY=(REL_NOTES[0][2]+'.') if REL_NOTES else ''
cl=''.join(f'<article class="rel" id="{v.replace(".","-")}"><h3>{v}: {t}</h3><time datetime="{d}">{d}</time><ul>{"".join(f"<li>{x}</li>" for x in li)}</ul></article>' for v,d,t,li in REL_NOTES)
# ---------- HOME
page('/', 'FortFlix.io – Free Battle Royale for Android, PC and iPhone | Season 3',
 'FortFlix.io is an original free battle royale with building and editing. Season 3 adds Slap Swamp, the Agency base, the faction storyline, the Runners\' Pass, Sky Ramp 1v1 and Haunting Hollow. Download for Android, Windows or iPhone.',
 f'''<div class="hero">{pic('s3-hollow-gate','The entrance gate and road into Haunting Hollow, the new Season 3 cemetery in FortFlix.io',eager=True)}<div class="txt"><p class="season" id="season" style="--a:{SEASON['pal'][1]};--b:{SEASON['pal'][2]}"><b>{html.escape(SEASON['name'])}</b> · <span>{html.escape(SEASON.get('sub',''))}</span></p><h1>FortFlix.io</h1><p class="lead">An original battle royale made for phones. Build, edit and drop in. Season 3 brings Slap Swamp, a secret Agency base, three factions with a storyline and the new Haunting Hollow cemetery.</p></div></div>
{dlbtns()}
<h2>What's new in Season 3</h2>
<div class="cards">
<div class="card"><h3>Slap Swamp and Slap Works</h3><p>Glowing green swamp water that heals you while you swim. Break a Slap Barrel with your pickaxe and the goo heals 10 HP. The Slap Works factory has a healing pool you jump into.</p><a href="/modes/#season3">Season 3 map →</a></div>
<div class="card"><h3>Slushlie and the Slap Vault</h3><p>Slushlie is the swamp boss. Beat it and it drops the Slap Keycard, which opens the Slap Works Vault. The vault has a big OPEN VAULT button that works on phones.</p><a href="/modes/#season3">More →</a></div>
<div class="card"><h3>The Agency</h3><p>The Directorate base sits on the Golden Acres hilltop. Go in through the front and look around the atrium, briefing room, server room and armory, or crawl through the air vents.</p><a href="/arsenal-ship/">Inside the Agency →</a></div>
<div class="card"><h3>Three factions</h3><p>The Agency, the Runners and the Recon Rebuilders. Phase 1 of the storyline is on the map now, with Agency outposts, the Runners' Base and Rebuilder camps.</p><a href="/arsenal-ship/#factions">The storyline →</a></div>
<div class="card"><h3>Runners' Pass</h3><p>A second pass inside the Battle Pass tab. Pick it from the dropdown at the top. It runs for 2 seasons, and Director Aurelius is one of the rewards.</p><a href="/battle-pass/">Battle Pass →</a></div>
<div class="card"><h3>Sky Ramp 1v1</h3><p>A new 1v1 arena up in the sky with ramps on both sides and a build-fight bot. The old 1v1 map is still there too.</p><a href="/modes/#ramp1v1">Sky Ramp 1v1 →</a></div>
</div>
<h2>Screenshots</h2>
{gallery(('s3-hollow-wide','Haunting Hollow from above, with gravestones, a crypt and broken ruins around the cemetery','Haunting Hollow cemetery'),('s3-bridge','Small wooden bridge across the river at Magmaw Quarry, leading to the open factory gate','Wooden bridge at Magmaw Quarry'),('s3-roads','Dark grey roads with yellow center lines running through town','Dark roads with yellow lines'),('s3-pines','OG pine trees along a road on the Season 3 island','OG pine trees'))}
<h2>Latest update: <span class="ver">{VER}</span></h2><p>Seamless water at the inland pools. The canyon pond near Sunburst Strip and all 3 inland pools now join their rivers as one smooth surface, with no line where they meet. <a href="/patch-notes/">Read the patch notes →</a></p>
<h2>{html.escape(SEASON['name'])}: {html.escape(SEASON.get('sub',''))}</h2><p>{html.escape(SEASON.get('blurb',''))} <a href="/codes/">Today's codes →</a></p>''')

# ---------- MODES
page('/modes/','Game Modes – Battle Royale, Sky Ramp 1v1, Creative | FortFlix.io Season 3',
 'Every FortFlix.io game mode: Solo, Duos, Trios, Squads, First Person, the new Sky Ramp 1v1 arena, Creative on the Season 3 island, Pillars, Skystack, Edit Course and more.',
 f'''<h1>Game Modes</h1><p class="lead">FortFlix.io has a mode for every mood, from 100-player Battle Royale on the Season 3 island to the new Sky Ramp 1v1 arena.</p>
{pic('mode-grid','The Select Mode screen in FortFlix.io','The Select Mode screen')}
<h2 id="br">Battle Royale</h2><p>Ride the Sky Bus, drop onto the island, loot and build. Then be the last one standing as the storm closes in. Bots fill empty spots so a match always starts fast.</p>
<div class="cards"><div class="card"><h3>Solo</h3><p>Every player for themselves, up to 100 players.</p></div><div class="card"><h3>Duos · Trios · Squads</h3><p>Teams of 2, 3 or 4. Revive and reboot your teammates.</p></div><div class="card"><h3>First Person Solo</h3><p>The same Battle Royale, seen through your own eyes.</p></div></div>
<p>Battle Royale and Creative both use the Season 3 island. They are still separate modes.</p>
<h2 id="move">Sprint, slide and movement</h2><div class="cards">
<div class="card"><h3>Sprint</h3><p>On a phone, push the movement stick all the way forward to sprint. On PC, hold Shift.</p></div>
<div class="card"><h3>Slide</h3><p>Press crouch while you're running to slide. There's no separate slide button.</p></div>
<div class="card"><h3>Jump over short obstacles</h3><p>Short obstacles like rocks and low walls can be jumped over.</p></div>
</div>
{gallery(('br-bus','Players waiting on Warm-Up Island for the Sky Bus','Warm-Up Island before the Sky Bus'),('br-edit','Editing a build piece with touch controls','Editing with touch controls'),('br-forest','Running through a forest during a match','Forest run'),('br-sunset','A match at sunset','Sunset match'))}
<h2 id="season3">The Season 3 island</h2><p>Season 3 has a big island with a lot of new places to land. These are the main ones.</p>
<div class="cards">
<div class="card"><h3>Slap Swamp</h3><p>Glowing green water that heals you while you swim in it. Slap Barrels are spread around the swamp and the island.</p></div>
<div class="card"><h3>Slap Works</h3><p>The factory next to the swamp, with a healing pool inside. The Slap Works Vault only opens with Slushlie's Slap Keycard.</p></div>
<div class="card"><h3>The Agency</h3><p>The Directorate secret base on the Golden Acres hilltop. Only the front is open. Inside there are agent rooms, story dossiers and vents you can crawl through.</p></div>
<div class="card"><h3>Runners' Base</h3><p>The Runners' hideout, with outlaw banners, a watchtower, gear benches and loot.</p></div>
<div class="card"><h3>Trailer Park and Gas Station</h3><p>A trailer park with a wood fence and a tall motel sign, and a gas station across the road. The trailers, trucks, pumps and signs can all be broken for materials.</p></div>
<div class="card"><h3>Haunting Hollow</h3><p>A new cemetery by the coast, with rows of graves, a crypt, broken ruins around it and an iron gate at the entrance. It has 3 chests, and everything there can be broken.</p></div>
<div class="card"><h3>Magmaw Quarry bridge</h3><p>A small wooden bridge crosses the river by the quarry fence, and the gate into the factory area is open.</p></div>
<div class="card"><h3>Starwatch Bay Bridge</h3><p>A bridge over the northern coastal water where the road used to go under. It has 3 chests.</p></div>
</div>
{gallery(('s3-hollow-gate','The Haunting Hollow gate with the cemetery behind it','Haunting Hollow gate'),('s3-bridge','The wooden bridge and open factory gate at Magmaw Quarry','Magmaw Quarry bridge and factory gate'),('s3-roads','Dark grey roads with yellow lines','Dark roads with yellow lines'),('s3-pines','OG pine trees on the island','OG pine trees'))}
<h2>Map fixes</h2><ul>
<li>Paved roads are dark grey with yellow center lines. Dirt paths stay dirt.</li>
<li>The puffy round trees are gone. Trees are the OG pines and oaks again.</li>
<li>All water is the same normal blue and flows as one surface. Rivers end in clean shapes at the ocean, and inland ends open into round pools.</li>
<li>Trucks, trailers, signs, billboards, camp gear and street lamps can be broken, and they drop materials.</li>
<li>The minimap and full map show POI shapes and water.</li>
</ul>
<h2 id="ramp1v1">Sky Ramp 1v1</h2><p>Sky Ramp 1v1 is a new arena mode, separate from the old 1v1 map. The arena floats in the sky, with a dark metallic grid floor and a ramp on each side. You fight a build-fight bot. There are boards for the score and settings, a loadout you can change, and a Reset Builds button.</p>
<h2 id="more">More Modes</h2><div class="cards">
<div class="card"><h3>1v1</h3><p>The original 1v1 map, unchanged.</p></div>
<div class="card"><h3>Pillars</h3><p>Fight on top of pillars, with a random item every 10 seconds.</p></div>
<div class="card"><h3>Skystack</h3><p>A long climb through themed zones, with checkpoints, a height meter and a timer.</p></div>
<div class="card"><h3>Zone Wars</h3><p>Late-game practice with fast moving zones.</p></div>
<div class="card"><h3>Edit Course and Aim Training</h3><p>Sharpen your edits and your aim against the clock.</p></div>
<div class="card"><h3>Tycoons and Adventure Maps</h3><p>Build up a base, or explore a frozen temple and sky islands.</p></div>
<div class="card"><h3>Creative</h3><p>Build your own island. Creative uses the same Season 3 island as Battle Royale, and the Season 1 and Season 2 islands are still there to pick.</p></div>
<div class="card"><h3>Mic Up</h3><p>A social hangout mode with paintball blasters.</p></div>
<div class="card"><h3>Tournament Practice and Cups</h3><p>Practice for FFWC cups and climb the leaderboard.</p></div>
</div>''','s3-roads')

# ---------- SHIP -> THE AGENCY
agency_rooms=[('Atrium','The main hall just inside the front entrance.'),('Briefing Room','A hologram map of the island on the table.'),("Director's Office","The Director's desk with two computer monitors."),('Server Room','Racks of Agency servers. A vent leads out of here.'),('Armory','Where the Agency keeps its gear.'),('Air Vents','Metal ducts you can crawl through between the server room, atrium, office and vault corridor.'),('Story Dossiers','Four dossiers and terminals with pieces of the faction storyline.'),('Directorate Vault','The Golden Vault is sealed for now. It stays shut until Golden Clearance arrives.')]
page('/arsenal-ship/','The Agency (The Directorate) – Secret Base, Vents and Factions | FortFlix.io Season 3',
 'Inside the FortFlix.io Agency base, The Directorate: the atrium, briefing room, server room, armory, crawlable air vents, story dossiers and the sealed vault, plus the Agency, Runners and Recon Rebuilders storyline.',
 f'''<h1>The Agency</h1><p class="lead">The Agency, also called The Directorate, is a secret base on the dry Golden Acres hilltop. Only the front is open, so you go in through the main entrance. Once you're inside you can walk every room.</p>
<h2>Rooms</h2><div class="cards">{''.join(f'<div class="card"><h3>{n}</h3><p>{d}</p></div>' for n,d in agency_rooms)}</div>
<h2>Keycards and Vaults</h2><ul><li><b>Slap Keycard</b>: dropped by Slushlie, the swamp boss. It opens the Slap Works Vault at the factory.</li><li><b>Slap Works Vault</b>: walk up to it and tap the big OPEN VAULT button. It works on phones.</li><li><b>Directorate Golden Vault</b>: sealed for now.</li></ul>
<h2 id="factions">The factions</h2><p>Season 3 starts a storyline between three groups. Phase 1 is live.</p>
<div class="cards">
<div class="card"><h3>The Agency (The Directorate)</h3><p>Tall Agency banners fly at the base, and four small Agency outposts are spread around the island.</p></div>
<div class="card"><h3>The Runners</h3><p>Outlaws with their own base, marked with graffiti banners. It has a watchtower, gear benches and loot.</p></div>
<div class="card"><h3>Recon Rebuilders</h3><p>Builders keeping the island standing. They have three maintenance camps with cranes and rebuilding machines near the towns.</p></div>
</div>
<p>The story continues in later updates.</p>''','s3-hollow-gate')

# ---------- ITEM SHOP
page('/item-shop/','Item Shop & Skins Gallery – Outfits, Glow Sets, Wraps | FortFlix.io',
 'The FortFlix.io Item Shop: hundreds of original outfits, Glow Sets, the Flux Vault, gliders, pickaxes, animated weapon wraps and the weekly Glow Skin of the Week.',
 f'''<h1>Item Shop &amp; Skins</h1><p class="lead">Every outfit in FortFlix.io is original, with hundreds of skins across seven rarities and new ones added all the time. Items are bought with Battle Bucks, an in-game currency.</p>
{gallery(('shop-flux','The Item Shop with the Flux Vault and featured outfits Sir Saucy and Neko Volt','Featured items and the Flux Vault'),('locker','The Locker showing many original outfits','The Locker'))}
<h2>Rarities</h2><p><span class="tag">Common</span><span class="tag">Uncommon</span><span class="tag">Rare</span><span class="tag">Epic</span><span class="tag">Legendary</span><span class="tag">Icon Series</span><span class="tag">Galaxy Exclusive</span><span class="tag">Flux</span></p>
<h2>Glow Sets</h2><p>Each animated wrap has a matching outfit that glows and moves with the same pattern. Look for Crimson King (crimson fire through heavy armor), Glitch Gunner and more under Item Shop › GLOW SETS.</p>
{pic('glow-set','Glitch Camo Glow Set offer in the Item Shop','Glitch Camo Glow Set')}
<h2>Glow Skin of the Week</h2><p>Every Saturday, one Glow Skin shows up in the Item Shop for the whole day (New York time). Then it's gone until its next turn.</p>
<h2>Flux Vault</h2><p>FortFlix's own rarity, above Legendary. You'll find Flux gliders, contrails and more here.</p>
<h2>Free and Event Items</h2><p>Free gifts and seasonal items come during events like Frostfall (winter), Hallow Veil and Heartbound Week. <b>Rainbow Raider</b>, a rainbow-glow outfit, was free for every account that opened the game by Sunday, Dec 13, 2026.</p>
<h2>Slap Legends Pack</h2><p>The Slap Legends Pack is a Season 3 bundle in the Item Shop. It comes with the Slushlie outfit, Slap Commando, Slap Striker, Slap Brawler, the Slap Keg Crusher pickaxe, the Slap Co. Dropwing glider and 3 animated Slap wraps: Slap Co. Drip, Toxic Slap Glow and Slushlie Splash.</p>
<h2>Weapon Wraps</h2><p>Animated wraps like Vine Camo, Liquid Surge, Glitterstorm, Hexcore, Glitch Camo, Drakescale and Crimson Vein. Put one on every weapon or on one at a time. Other players see them too.</p>''','shop-flux')

# ---------- WEAPONS
SRCF='/workspace/fortnite/src/js/02_data.js'
if os.path.exists(SRCF):
    wrows=re.findall(r"^\s*(\w+): \{ name: '([^']+)', cls: '(\w+)', ammo: '(\w+)', dmg: \[([^\]]+)\], .*?mag: (\d+)",open(SRCF).read(),re.M); json.dump(wrows,open(DATA+'/weapons.json','w'))
else: wrows=[tuple(x) for x in jload(DATA+'/weapons.json',[])]
AM={'light':'Light','medium':'Medium','heavy':'Heavy','shells':'Shells','rockets':'Rockets'}
def dmg(s):
    v=[x.strip() for x in s.split(',') if x.strip()!='null']; return v[0] if len(v)==1 else f'{v[0]}–{v[-1]}'
trs=''.join(f'<tr><td>{n}</td><td>{AM[a]}</td><td>{dmg(d)}</td><td>{m if m!="0" else "∞"}</td></tr>' for k,n,c,a,d,m in wrows)
items=['Patch Kit','Med Case','Mini Shield Vial','Big Shield Jug','Fizz Pop','Fizz Barrel','Splash Fish','Glow Shroom','Frag Grenade','Sticky Bomb','Bounce Burst','Groove Bomb','Shockwave Grenade','Spike Trap','Bounce Pad','Comfy Fire Pit']
page('/weapons/','Weapons & Items Guide | FortFlix.io Season 3',
 'Every FortFlix.io Battle Royale weapon with damage and magazine size, plus healing items, throwables, the Season 3 faction weapons and animated wraps.',
 f'''<h1>Weapons &amp; Items</h1><p class="lead">Battle Royale weapons come in rarities from Common to Legendary. Higher rarity means more damage.</p>
<h2>Battle Royale Weapons</h2><p>{len(wrows)} weapons. Damage is per shot (per full blast for shotguns) across the rarities the gun comes in.</p>
<div class="tw"><table><thead><tr><th>Weapon</th><th>Ammo</th><th>Damage</th><th>Mag</th></tr></thead><tbody>{trs}</tbody></table></div>
<h2>Healing, Throwables and Traps</h2><p>{', '.join(items)}.</p>
<h2 id="season3-weapons">Season 3 weapons</h2><p>Season 3 added faction weapons that unlock week by week. Week 1 brought the <b>Agency Suppressed AR</b>, the <b>Runners' Burst SMG</b> and the <b>Agency Recon Scanner</b>, which pulses a golden radar ring that shows nearby enemies, bosses and loot. Slushlie, the swamp boss, drops the <b>Mythic Heavy Slaps Shotgun</b>.</p>
<h2>Weapon Wraps</h2><p>Animated wraps go on your guns, and other players can see them. The Slap Legends Pack comes with 3 Slap wraps: Slap Co. Drip, Toxic Slap Glow and Slushlie Splash.</p>''','gunsmith')

# ---------- BATTLE PASS
page('/battle-pass/','Battle Pass, Perks & Win Rewards | FortFlix.io',
 'How the FortFlix.io Battle Pass, Account Level Pass, Win Pass perks, quests, quest packs, vouchers and daily rewards work.',
 f'''<h1>Battle Pass, Perks &amp; Win Rewards</h1>
{pic('battle-pass','Battle Pass reward track','The Battle Pass reward track')}
<h2>Battle Pass</h2><p>Every season has a reward track with free and premium tiers: outfits, pickaxes, gliders, wraps, XP boosts and Battle Bucks. Earn XP from matches, daily challenges, weekly challenges and quest packs (Scout, Raid and Legend).</p>
<h2>Account Level Pass</h2><p>Your forever level. It never resets, and it gives out skins and level styles as you climb.</p>
<h2 id="perks">Win Pass Perks</h2><p>Every Battle Royale win unlocks a perk in the PERKS tab, plus a wrap, vouchers or Battle Bucks. Arm a perk and it works in your next match. Perks include:</p>
<div class="cards"><div class="card"><h3>Fleet Feet</h3><p>Move faster for your whole next match.</p></div><div class="card"><h3>Double Down</h3><p>Double XP if you win your next match.</p></div><div class="card"><h3>Treasure Sense</h3><p>Chests drop better loot in your next match.</p></div><div class="card"><h3>Jackpot</h3><p>Big XP if you win your next match.</p></div></div>
{gallery(('perks-pick','Perks tab with perks to pick','Pick a perk'),('perks-armed','A perk armed for the next match','Perk armed'))}
<h2 id="runners">Runners' Pass</h2><p>The Runners' Pass is inside the Battle Pass tab. Use the SELECT PASS dropdown at the top to switch to it. It uses the same tier track layout as the Battle Pass and runs for 2 seasons. Rewards include Outlaw Runner, Recon Rebuilder, Agency Recon, Directorate Enforcer, the Gilded Verdict pickaxe and Director Aurelius.</p>
<h2>Daily Rewards</h2><p>Log in for the daily calendar and claim your daily rewards.</p>''','perks-pick')

# ---------- PATCH NOTES page
page('/patch-notes/','Patch Notes & Changelog | FortFlix.io',
 f'Every FortFlix.io update, newest first. Latest: {VER}, {REL_NOTES[0][2]}.',
 f'<h1>Patch Notes</h1><div id="newrel" data-baked="{REL_NOTES[0][0]}"></div><p class="lead">Newest first. Download the newest version with the buttons below.</p>{dlbtns()}{cl}<p style="color:#9c97d0;font-size:13.5px">Dates are when each update shipped (New York time). Older versions before v19.19 aren\'t listed.</p>','victory')

# ---------- FAQ
faqs=[('Is FortFlix.io free?','Yes. The game is free to download and play. Battle Bucks are an in-game currency you earn by playing.'),
('How do I install it on Android?','Tap the Android APK button and open the file when it finishes downloading. If your phone asks, allow installs from this source (for example, your browser or Files app). Then tap Install.'),
('How do I update? Do I lose my stuff?','Download the newest APK and install it right over the old app. Do not uninstall first. Your locker, level and progress stay.'),
('It says "App not installed". What do I do?','Make sure you downloaded the newest APK from this site. Check that your phone has free space, and try the download again. Only uninstall the old app as a last resort, because that can remove progress saved on the phone.'),
('How do I play on Windows?','Download the Windows zip, right-click it, choose Extract All, then run "Play FortFlix.io". If Windows SmartScreen shows a warning, tap More info, then Run anyway. It has a 240 FPS mode, and the graphics start on low so it runs on weaker PCs.'),
('How do I play on iPhone, iPad or a browser?','Download the iOS/Web zip and follow HOW TO INSTALL.txt inside.'),
('Which phones does it run on?',"It's made to run smoothly on budget Android phones like the Samsung Galaxy A16. Graphics settings (Quality Preset, Render Scale, View Distance, Battery Saver) let you trade looks for speed."),
('Can I play with friends?','Yes. Make a party, then ready up. Friends join your Battle Royale match. There is party voice chat and game voice chat.'),
('Is FortFlix.io related to other battle royale games?','No. FortFlix.io is its own original game. Its characters, maps, items and names are all made for FortFlix.io.'),
('Is it safe for kids?','The game has cartoon-style action and no adult content. Voice and text chat can be muted in the settings.')]
fl={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}
page('/faq/','FAQ – Install, Update and Play FortFlix.io',
 'How to install FortFlix.io on Android, Windows and iPhone, how to update over the old app without losing your locker, and answers to common questions.',
 f'<h1>FAQ</h1>{dlbtns()}'+''.join(f'<details{" open" if i<3 else ""}><summary>{q}</summary><p>{a}</p></details>' for i,(q,a) in enumerate(faqs)),extra_ld=fl)

# ---------- CODES
exec(open(os.path.join(ROOT,'tools','codes_page.py')).read())
# ---------- client script
SJ=open(os.path.join(ROOT,'tools','site.js')).read().replace('__SEASONS__',json.dumps([{k:x[k] for k in ('n','name','sub','start','pal')} for x in SITE.get('seasons',[])]))
open(ROOT+'/site.js','w').write(SJ)
# ---------- 404, robots, sitemap, manifest
open(ROOT+'/404.html','w').write(open(ROOT+'/index.html').read().replace('<title>','<meta name="robots" content="noindex"><title>Page not found · ',1))
open(ROOT+'/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
pri={'/':'1.0','/patch-notes/':'0.9'}
open(ROOT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{CODES_LASTMOD if p=='/codes/' else UPDATED}</lastmod><priority>{pri.get(p,"0.8")}</priority></url>\n' for p in PAGES)+'</urlset>\n')
open(ROOT+'/.nojekyll','w').write('')
print('pages',PAGES,'imgs',len(IMG))
# FortFlix Web App (PWA): re-wire manifest + service worker + /app/ link into regenerated pages
import subprocess as _sp; _sp.call([sys.executable, os.path.join(ROOT,"tools","webapp_inject.py")])
