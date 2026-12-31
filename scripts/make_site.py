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
def vals(b): return dict(band=b['name'], wind=str(b['wind']), awg=b['awg']+' AWG', len=str(round(b['len'])), cb=str(round(b['cb'])), ct=str(round(b['ct'])), low=g(b['low']), up=g(b['up']), W=str(b['W']), Lw=str(round(b['Lw'])), wire=f"{b['wire']:.1f}", Ls='1000', OD='14', ID='10', dw='3', sleeve='60', lead='50', hs='19', hsl='1100')
REF = vals(next(b for b in BANDS if b['name'] == '20 m'))
def pic(src):
    if not src.startswith('images/'): return src
    n = pathlib.Path(src).stem; im = Image.open(D/src).convert('RGB'); im.thumbnail((1400, 1400)); im.save(J/f'{n}.jpg', quality=84, optimize=True, progressive=False); return f'site/{n}.jpg'
def url(u):
    if u.endswith('/ChuckStick/#planner'): return '#planner'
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
                   ('up', rf'(?<![\d.]){e(REF["up"])}(?= open turns)'), ('W', rf'\b{e(REF["W"])}(?= mm)'), ('Lw', rf'\b{e(REF["Lw"])}(?= mm)'), ('wire', rf'(?<![\d.]){e(REF["wire"])}(?= m\b)'), ('band', r'(?<=numbers">)20 m'), ('Ls', r'\b1000(?= mm)'), ('OD', r'\b14(?= mm outside)'), ('ID', r'\b10(?= mm inside)'), ('dw', r'\b3(?= mm (?:spring|rod))'), ('sleeve', r'(?<=Mark )60\b|\b60(?= mm (?:copper|with))'), ('lead', r'(?<=every )50(?= mm)'), ('hs', r'\b19(?= mm heat)'), ('hsl', r'\b1100(?= mm)')]:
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
    if f == 'parts-list': h = '<p>Sizes here are for the 20 m example. For your own build, use the sizes from the <a href="#planner">planner</a>.</p>'+h.replace('<tbody>', '<tbody class="tick">')
    body += f'<section id="{f}"><h2>{t}</h2>{h}</section>\n'
opts = ''.join(f'<option value="{b["f"]:g}">{b["name"]}</option>' for b in BANDS)+'<option value="custom">Custom</option>'
rec = ''.join(f'<tr><td>{x}</td><td></td></tr>' for x in ('Band and target frequency', 'Pipe: outside, inside and length', 'Coil turns wound', 'First dip (MHz)', 'Coil turns after trimming', 'Final whip length showing (mm)', 'Final dip (MHz) and SWR', 'Mount and ground used', 'Built by, date', 'Notes'))
SCRIPT = r'''
(function(){const $=id=>document.getElementById(id);
function marks(v,ok){const s=$('marks');if(!s)return;if(!ok){s.innerHTML='';return;}const L=+v.Ls,X=z=>40+z*920/L,cb=+v.cb,ct=+v.ct,sl=+v.sleeve,c='#a84a22';let o=`<title>Pipe marks: ${sl}, ${cb} and ${ct} mm from the bottom</title><rect x="40" y="52" width="920" height="34" rx="3" fill="#ddddb0" stroke="#1b2430" stroke-width="2"/><rect x="${X(cb)}" y="52" width="${Math.max(3,X(ct)-X(cb))}" height="34" fill="#e5a788" stroke="${c}"/><path d="M40 32H960M40 26v12M960 26v12" stroke="${c}" stroke-width="1.5" fill="none"/><text x="500" y="22" text-anchor="middle" font-size="16" fill="${c}">Pipe, ${L} mm</text>`;
 const P=[[0,'Bottom'],[sl,'Sleeve top'],[cb,'Coil bottom'],[ct,'Coil top'],[L,'Pipe top']].map(([z,l])=>({z,l,x:X(z)}));for(let i=1;i<4;i++)P[i].x=Math.max(P[i].x,P[i-1].x+88);for(let i=3;i>0;i--)P[i].x=Math.min(P[i].x,P[i+1].x-88);
 P.forEach(({z,l,x})=>{o+=`<path d="M${X(z)} 86V108L${x} 128" stroke="${c}" stroke-width="2" fill="none"/><text x="${x}" y="152" text-anchor="middle" font-size="21" font-weight="700" fill="${c}">${z}</text><text x="${x}" y="174" text-anchor="middle" font-size="15" fill="#56606c">${l}</text>`;});s.innerHTML=o;}
function show(){const {P:p,R:r,OK:ok,name}=window.hamBuild,n=x=>String(Math.round(x)),h=x=>String(HS.half(x));
 const v={band:name,awg:p.awg+' AWG',Ls:n(p.Ls),OD:String(p.OD),ID:String(p.ID),dw:String(p.dw),sleeve:n(p.sleeve),lead:n(p.lead)};
 if(ok)Object.assign(v,{wind:n(r.nStart),len:n(r.lcStart),cb:n(r.cb),ct:n(r.ct),low:h(r.nLow),up:h(r.nUp),W:n(r.W),Lw:n(r.Lw),wire:r.wireTotal.toFixed(1),hs:r.hs,hsl:n(r.hsLen)});
 document.querySelectorAll('[data-v]').forEach(e=>{e.textContent=v[e.dataset.v]??'–';});marks(v,ok);
 $('band').value=$('i_band').value;$('wire').value=p.awg;document.title=`ChuckStick build guide, ${name}`;}
const set=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('input',{bubbles:true}));};
$('band').addEventListener('change',e=>{if(e.target.value==='custom'){$('i_f').focus();show();}else set('i_band',e.target.value);});$('wire').addEventListener('change',e=>set('i_awg',e.target.value));
$('print').addEventListener('click',()=>print());addEventListener('ham:update',show);show();})();
'''
# link preview for WhatsApp and other apps: 1200 x 630, with a full web address
SITE = 'https://ruchirguitar.github.io/ChuckStick/'; ABOUT = 'Build a homebrew HF whip antenna for 10 to 80 m around a drill chuck adapter. Planner, blueprints, build guide and PDF.'
im = Image.open(D/'images/banner.png').convert('RGB'); im = im.resize((1200, round(im.height*1200/im.width)), Image.LANCZOS); card = Image.new('RGB', (1200, 630), im.getpixel((3, 3))); card.paste(im, (0, (630-im.height)//2)); card.save(J/'preview.jpg', quality=85, optimize=True)
META = ''.join(f'<meta property="og:{k}" content="{v}">' for k, v in dict(type='website', site_name='ChuckStick', title='ChuckStick: homebrew HF whip antenna', description=ABOUT, url=SITE).items())+f'<meta property="og:image" content="{SITE}site/preview.jpg"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="The ChuckStick antenna, bare and finished"><meta name="twitter:card" content="summary_large_image">'
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ChuckStick build guide</title>
<meta name="description" content="{ABOUT}">{META}<style>{(R/"scripts/site.css").read_text()}</style><link rel="stylesheet" href="planner/planner.css"></head><body>
<header class="hero"><img src="{pic("images/banner.png")}" alt="ChuckStick, a homebrew HF whip for 10 to 80 m, built around a drill chuck adapter"></header>
<div class="bar"><div><label for="band">Band</label><select id="band">{opts}</select><label for="wire">Wire</label><select id="wire">{"".join(f"<option value={a}>{a} AWG</option>" for a in (14,16,18,20,22,24,26))}</select><span class="sp"></span><a class="btn" id="plan" href="#planner">Change pipe or whip</a><button class="btn main" id="print" type="button">Print / save PDF</button></div></div>
<main><section class="first"><h2><span data-v="band">20 m</span> build guide</h2><p>ChuckStick is a hamstick-style HF whip you can build at home. A drill chuck adapter gives it the 3/8"-24 mount thread, and a small brass collet chuck holds the whip. One stick covers one band.</p>
<blockquote><p><strong>Built and tested on 10, 15, 20 and 40 m,</strong> with some trial and error in the tuning. The other bands are calculated only. Turn counts are starting points, so expect to trim. Do not drive with it.</p></blockquote>
<nav aria-label="Contents"><a class="no-print" href="#video">Video</a><a href="#planner">Planner</a>{"".join(f'<a href="#{f}">{t}</a>' for f, t in PAGES)}</nav>
<img src="{pic("images/finished.png")}" alt="The finished stick, covered in black heat shrink"><img src="{pic("images/overview.png")}" alt="Labelled view of the antenna before the heat shrink goes on"></section>
<section id="video" class="reel no-print"><h2>Watch the build</h2><p>All the main steps in 42 seconds, using the 20 m band as the example. The SWR graph is only an illustration.</p>
<video controls playsinline preload="none" width="1080" height="1920" poster="site/build-reel.jpg" src="site/build-reel.mp4" aria-label="Animated video of the ChuckStick build steps, with captions on screen"><a href="site/build-reel.mp4">Download the video</a></video></section>
<section id="planner"><h2>Planner: your build</h2><p class="screen">Enter your pipe, wire and band. The planner works out the coil, both spirals and the whip, then fills in the rest of this page with your numbers. The chuck and adapter sizes are estimates, so measure your own parts.</p>
{(D/"planner/planner.html").read_text()}</section>
{body}<section id="record" class="record"><h2>Build record</h2><p>Print this page and fill it in as you go.</p><div class="tw"><table><tbody>{rec}</tbody></table></div></section>
<section class="coffee no-print"><h2>Support this project</h2><p>If ChuckStick is useful to you, you can buy me a coffee. It supports my work on this and other ham radio projects.</p><p><a class="btn main" href="https://buymeacoffee.com/ruchir.vu22pr" target="_blank" rel="noopener">Buy me a coffee ☕</a></p></section>
<footer>ChuckStick is not affiliated with the makers of Hamstick antennas, or with any seller or brand named here. Guides and pictures: CC BY 4.0. Code: MIT. <span class="no-print"><a href="https://github.com/ruchirguitar/ChuckStick">GitHub</a> · <a href="https://github.com/ruchirguitar/ChuckStick/wiki">Wiki</a> · <a href="https://buymeacoffee.com/ruchir.vu22pr">Buy me a coffee</a></span></footer></main><script src="planner/solver.js"></script><script src="planner/blueprint.js"></script><script src="planner/planner.js"></script><script>{SCRIPT}</script><script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script><script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script><script src="planner/planner3d.js"></script></body></html>'''
ids = re.findall(r'\bid="([^"]+)"', page); assert len(ids) == len(set(ids)), [x for x in ids if ids.count(x) > 1]
bad = [a for a in re.findall(r'href="#([^"]+)"', page) if a not in ids]+[u for u in re.findall(r'(?:src|href)="(?!#|https?:)([^"?]+)', page) if not (D/u).exists()]; assert not bad, bad
(D/'index.html').write_text(page); (D/'.nojekyll').touch(); print('docs/index.html', len(page)//1024, 'KB, links and pictures OK')
