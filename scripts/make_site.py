#!/usr/bin/env python3
"""Build the web page docs/index.html from the guides: python3 scripts/make_site.py

The page works out its numbers and blueprint in the browser, from the planner's settings.
Printing it, or saving it as a PDF, gives a guide for exactly that build.
Needs node, and Pillow for the smaller JPEG pictures."""
import html, json, pathlib, re, subprocess
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]; D = R/'docs'; J = D/'site'; J.mkdir(exist_ok=True)
PAGES = [('safety', 'Safety first'), ('parts-list', 'Parts list'), ('build-guide', 'Build guide'), ('tuning', 'Tuning'), ('mounting', 'Mounting and ground'),
         ('troubleshooting', 'Troubleshooting'), ('band-table', 'All bands'), ('how-it-works', 'How it works')]
BANDS = [b for b in json.loads(subprocess.check_output(['node', R/'scripts/band_table.js'])) if b['fits']]
slug = lambda h: re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-')
g = lambda x: f'{x:g}'
def vals(b): return dict(band=b['name'], wind=str(b['wind']), awg=b['awg']+' AWG', len=str(round(b['len'])), cb=str(round(b['cb'])), ct=str(round(b['ct'])), low=g(b['low']), up=g(b['up']), W=str(b['W']), Lw=str(round(b['Lw'])), wire=f"{b['wire']:.1f}", Ls='1000', OD='14', ID='10', dw='3', sleeve='60', lead='50')
REF = vals(next(b for b in BANDS if b['name'] == '20 m'))
def pic(src):
    if not src.startswith('images/'): return src
    n = pathlib.Path(src).stem; im = Image.open(D/src).convert('RGB'); im.thumbnail((1400, 1400)); im.save(J/f'{n}.jpg', quality=84, optimize=True, progressive=False); return f'site/{n}.jpg'
def url(u):
    m = re.match(r'([\w-]+)\.md(?:#(.+))?$', u)
    return '#'+(m[2] or m[1]) if m else u
def inline(t):
    t = html.escape(t, quote=False); t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: f'<img src="{pic(m[2])}" alt="{html.escape(m[1])}">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{url(m[2])}">{m[1]}</a>', t); return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
def convert(md):                                       # the small part of Markdown that the guides use
    out = []; L = md.splitlines(); i = 0
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1
        elif l.startswith('```'):
            j = i+1
            while not L[j].startswith('```'): j += 1
            out.append('<pre><code>'+html.escape('\n'.join(L[i+1:j]))+'</code></pre>'); i = j+1
        elif l.startswith('#'): n = len(l)-len(l.lstrip('#')); t = l[n:].strip(); out.append('' if n == 1 else f'<h{n+1} id="{slug(t)}">{inline(t)}</h{n+1}>'); i += 1
        elif l.startswith('|'):
            rows = []
            while i < len(L) and L[i].startswith('|'): rows.append([c.strip() for c in L[i].strip()[1:-1].split('|')]); i += 1
            out.append('<div class="tw"><table><thead><tr>'+''.join(f'<th>{inline(c)}</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{inline(c)}</td>' for c in r)+'</tr>' for r in rows[2:])+'</tbody></table></div>')
        elif re.match(r'(- |\d+\. )', l):
            tag = 'ul' if l[0] == '-' else 'ol'; items = []
            while i < len(L) and re.match(r'(- |\d+\. )', L[i]): items.append('<li>'+inline(re.sub(r'^(- |\d+\. )', '', L[i]))+'</li>'); i += 1
            out.append(f'<{tag}>'+''.join(items)+f'</{tag}>')
        elif l.startswith('>'): out.append(f'<blockquote><p>{inline(l[1:].strip())}</p></blockquote>'); i += 1
        else: t = inline(l); out.append(t if t.startswith('<img') else f'<p>{t}</p>'); i += 1
    return [x for x in out if x]
span = lambda k: f'<span data-v="{k}">{REF[k]}</span>'
def live(h):                                           # numbers that follow the band picker
    a = h.index('<p>This guide builds'); b = h.index('</p>', a)+4
    h = h[:a]+f'<p>These steps are set for {span("band")}. The numbers in <strong class="live">this colour</strong> come from your planner settings. The 3D pictures show the 20 m example, so their turn counts may differ.</p>'+h[b:]
    e = re.escape
    for k, pat in [('wind', rf'(?<![\d.]){e(REF["wind"])}(?= turns)'), ('awg', e(REF['awg'])), ('len', rf'(?<=about ){e(REF["len"])}(?= mm long)'), ('cb', rf'\b{e(REF["cb"])}\b'), ('ct', rf'\b{e(REF["ct"])}\b'), ('low', rf'(?<![\d.]){e(REF["low"])}(?= open turns)'),
                   ('up', rf'(?<![\d.]){e(REF["up"])}(?= open turns)'), ('W', rf'\b{e(REF["W"])}(?= mm)'), ('Lw', rf'\b{e(REF["Lw"])}(?= mm)'), ('wire', rf'(?<![\d.]){e(REF["wire"])}(?= m\b)'), ('band', r'(?<=numbers">)20 m'), ('Ls', r'\b1000(?= mm)'), ('OD', r'\b14(?= mm outside)'), ('ID', r'\b10(?= mm inside)'), ('dw', r'\b3(?= mm (?:stainless|rod))'), ('sleeve', r'(?<=Mark )60\b|\b60(?= mm (?:copper|with))'), ('lead', r'(?<=every )50(?= mm)')]:
        h, n = re.subn(pat, lambda m: span(k), h); assert n, f'{k} not found in the build guide: update it to match the band table'
    return re.sub(r'<img src="site/step-02\.jpg"[^>]*>', '<svg class="marks" id="marks" viewBox="0 0 1000 210" role="img"></svg>', h)
def blocks(parts):                                     # keep each heading with its picture and text when printing
    out = ''; cur = ''
    for p in parts:
        if p.startswith('<h3'): out += f'<div class="block">{cur}</div>' if cur else ''; cur = p
        else: cur += p
    return out+f'<div class="block">{cur}</div>'
body = ''
for f, t in PAGES:
    h = blocks(convert((D/f'{f}.md').read_text()))
    if f == 'build-guide': h = live(h)
    if f == 'parts-list': h = '<p>Sizes here are for the 20 m example. Use the pipe, wire and whip sizes in <a href="#your-build">Your build</a>.</p>'+h.replace('<tbody>', '<tbody class="tick">')
    body += f'<section id="{f}"><h2>{t}</h2>{h}</section>\n'
opts = ''.join(f'<option value="{b["f"]:g}">{b["name"]}</option>' for b in BANDS)
rec = ''.join(f'<tr><td>{x}</td><td></td></tr>' for x in ('Band and target frequency', 'Pipe: outside, inside and length', 'Coil turns wound', 'First dip (MHz)', 'Coil turns after trimming', 'Final whip length showing (mm)', 'Final dip (MHz) and SWR', 'Mount and ground used', 'Built by, date', 'Notes'))
SCRIPT = r'''
const $=id=>document.getElementById(id),KEY='chuckstick.v1',qs=new URLSearchParams(location.search);
let saved=null;try{saved=JSON.parse(localStorage.getItem(KEY)||'null');}catch(e){}
const given=HS.fromQuery(qs),raw=Object.assign({},HS.DEF,Object.keys(given).length?given:saved||{});
const name=f=>{const o=[...$('band').options].find(o=>Math.abs(o.value-f)<.6&&o.value!=='custom');return o?o.text:HS.fmt(f,3)+' MHz';};
function marks(v,ok){const s=$('marks');if(!s)return;if(!ok){s.innerHTML='';return;}const L=+v.Ls,X=z=>40+z*920/L,cb=+v.cb,ct=+v.ct,sl=+v.sleeve,c='#a84a22';let o=`<title>Pipe marks: ${sl}, ${cb} and ${ct} mm from the bottom</title><rect x="40" y="52" width="920" height="34" rx="3" fill="#ddddb0" stroke="#1b2430" stroke-width="2"/><rect x="${X(cb)}" y="52" width="${Math.max(3,X(ct)-X(cb))}" height="34" fill="#e5a788" stroke="${c}"/><path d="M40 32H960M40 26v12M960 26v12" stroke="${c}" stroke-width="1.5" fill="none"/><text x="500" y="22" text-anchor="middle" font-size="16" fill="${c}">Pipe, ${L} mm</text>`;
 const P=[[0,'Bottom'],[sl,'Sleeve top'],[cb,'Coil bottom'],[ct,'Coil top'],[L,'Pipe top']].map(([z,l])=>({z,l,x:X(z)}));for(let i=1;i<4;i++)P[i].x=Math.max(P[i].x,P[i-1].x+88);for(let i=3;i>0;i--)P[i].x=Math.min(P[i].x,P[i+1].x-88);
 P.forEach(({z,l,x})=>{o+=`<path d="M${X(z)} 86V108L${x} 128" stroke="${c}" stroke-width="2" fill="none"/><text x="${x}" y="152" text-anchor="middle" font-size="21" font-weight="700" fill="${c}">${z}</text><text x="${x}" y="174" text-anchor="middle" font-size="15" fill="#56606c">${l}</text>`;});s.innerHTML=o;}
function show(){const p=HS.params(raw);let r=null;try{r=HS.solve(p);}catch(e){}const calc=r&&!r.noCoil,ok=calc&&!r.warn.some(w=>w[0]==='bad'),n=x=>String(Math.round(x)),h=x=>String(HS.half(x));
 const v={band:name(p.f),awg:p.awg+' AWG',Ls:n(p.Ls),OD:String(p.OD),ID:String(p.ID),dw:String(p.dw),sleeve:n(p.sleeve),lead:n(p.lead)};
 if(ok)Object.assign(v,{wind:n(r.nStart),len:n(r.lcStart),cb:n(r.cb),ct:n(r.ct),low:h(r.nLow),up:h(r.nUp),W:n(r.W),Lw:n(r.Lw),wire:r.wireTotal.toFixed(1)});
 document.querySelectorAll('[data-v]').forEach(e=>{e.textContent=v[e.dataset.v]??'–';});marks(v,ok);$('bp').innerHTML=HS.blueprint(p,ok?r:null);$('bp_title').textContent=`${v.band} (${HS.fmt(p.f,3)} MHz)`;
 $('warns').innerHTML=(calc?r.warn:[['bad','These settings do not need a coil, or one of them is out of range. Change them in the planner.']]).map(([c,t])=>`<p class="${c}">${t}</p>`).join('');
 $('recs').innerHTML=ok?r.rec.map(x=>`<li>${x}</li>`).join(''):'';
 $('build').innerHTML=[['Band',`${v.band}, ${HS.fmt(p.f,3)} MHz`],['Pipe',`${v.Ls} mm long, ${v.OD} mm outside, ${v.ID} mm inside`],['Wire',ok?`${v.awg}, cut ${v.wire} m`:v.awg],['Coil',ok?`${v.wind} turns, ${v.cb} to ${v.ct} mm from the bottom`:'–'],['Open spirals',ok?`${v.low} turns below, ${v.up} above`:'–'],['Whip',ok?`${v.dw} mm, cut ${v.W} mm, start with ${v.Lw} mm showing`:'–'],['Tuning',ok?`about ${HS.fmt(r.dfTurn,r.dfTurn<10?1:0)} kHz per turn, ${HS.fmt(r.dfCm)} kHz per cm of whip`:'–']].map(([a,b])=>`<tr><th scope="row">${a}</th><td>${b}</td></tr>`).join('');
 const o=[...$('band').options].find(o=>Math.abs(o.value-p.f)<1e-6);if(o)$('band').value=o.value;else{let c=$('band').querySelector('[value=custom]');if(!c){c=new Option('','custom');$('band').add(c);}c.text=HS.fmt(p.f,3)+' MHz';$('band').value='custom';}
 $('wire').value=p.awg;$('plan').href='planner/index.html?'+HS.toQuery(raw);document.title=`ChuckStick build guide, ${v.band}`;}
function changed(){try{localStorage.setItem(KEY,JSON.stringify(raw));history.replaceState(null,'','?'+HS.toQuery(raw)+location.hash);}catch(e){}show();}
$('band').addEventListener('change',e=>{if(e.target.value==='custom')return;raw.f=+e.target.value;changed();});$('wire').addEventListener('change',e=>{raw.awg=e.target.value;changed();});
$('print').addEventListener('click',()=>print());show();
if(qs.get('print')){try{history.replaceState(null,'','?'+HS.toQuery(raw));}catch(e){}addEventListener('load',()=>setTimeout(()=>print(),400));}
'''
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ChuckStick build guide</title>
<meta name="description" content="Build a homebrew HF whip antenna for 10 to 80 m around a drill chuck adapter. Parts list, steps, blueprints and PDF."><style>{(R/"scripts/site.css").read_text()}</style></head><body>
<header class="hero"><img src="{pic("images/banner.png")}" alt="ChuckStick, a homebrew HF whip for 10 to 80 m, built around a drill chuck adapter"></header>
<div class="bar"><div><label for="band">Band</label><select id="band">{opts}</select><label for="wire">Wire</label><select id="wire">{"".join(f"<option value={a}>{a} AWG</option>" for a in (14,16,18,20,22,24,26))}</select><span class="sp"></span><a class="btn" id="plan" href="planner/index.html">Change pipe or whip</a><button class="btn main" id="print" type="button">Print / save PDF</button></div></div>
<main><section class="first"><h2><span data-v="band">20 m</span> build guide</h2><p>ChuckStick is a hamstick-style HF whip you can build at home. A drill chuck adapter gives it the 3/8"-24 mount thread, and a small brass collet chuck holds the whip. One stick covers one band.</p>
<blockquote><p><strong>Not yet built or measured.</strong> The coil numbers are calculated and some part sizes are estimates. Do not drive with it.</p></blockquote>
<nav aria-label="Contents"><a href="#your-build">Your build</a>{"".join(f'<a href="#{f}">{t}</a>' for f, t in PAGES)}</nav>
<img src="{pic("images/overview.png")}" alt="Labelled view of the antenna"></section>
<section id="your-build"><h2>Your build</h2><div id="warns" aria-live="polite"></div><div class="tw"><table class="yb"><tbody id="build"></tbody></table></div><div class="bp" id="blueprint"><p><strong>ChuckStick, <span id="bp_title"></span></strong><span>Units mm. Lengths to scale, diameters exaggerated</span></p><div class="bps"><svg id="bp" viewBox="0 0 1100 673" role="img" aria-label="Blueprint of this build"></svg></div></div><h3>Recommended for your parts</h3><ul id="recs"></ul></section>
{body}<section id="record" class="record"><h2>Build record</h2><p>Print this page and fill it in as you go.</p><div class="tw"><table><tbody>{rec}</tbody></table></div></section>
<footer>ChuckStick is not affiliated with the makers of Hamstick antennas, or with any seller or brand named here. Guides and pictures: CC BY 4.0. Code: MIT.</footer></main><script src="planner/solver.js"></script><script src="planner/blueprint.js"></script><script>{SCRIPT}</script></body></html>'''
ids = re.findall(r'\bid="([^"]+)"', page); assert len(ids) == len(set(ids)), [x for x in ids if ids.count(x) > 1]
bad = [a for a in re.findall(r'href="#([^"]+)"', page) if a not in ids]+[u for u in re.findall(r'(?:src|href)="(?!#|https?:)([^"?]+)', page) if not (D/u).exists()]; assert not bad, bad
(D/'index.html').write_text(page); (D/'.nojekyll').touch(); print('docs/index.html', len(page)//1024, 'KB, links and pictures OK')
