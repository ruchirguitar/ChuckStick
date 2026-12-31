#!/usr/bin/env python3
"""Make the wiki pages from docs/.

    python3 scripts/make_wiki.py                 pages in wiki/, with links that work in this repository
    python3 scripts/make_wiki.py OUT OWNER/REPO  pages ready to push to the GitHub wiki of OWNER/REPO
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = [('build-guide', 'Build-Guide', 'Build guide'), ('parts-list', 'Parts-List', 'Parts list'), ('band-table', 'Band-Table', 'Band table and blueprints'),
         ('tuning', 'Tuning', 'Tuning'), ('mounting', 'Mounting-and-Ground', 'Mounting and ground'), ('safety', 'Safety', 'Safety'),
         ('troubleshooting', 'Troubleshooting', 'Troubleshooting'), ('how-it-works', 'How-It-Works', 'How it works')]
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT/'wiki'
repo = sys.argv[2] if len(sys.argv) > 2 else None
names = {a+'.md': b for a, b, _ in PAGES}
ext = '' if repo else '.md'

def link(m):
    bang, text, url = m.groups()
    if re.match(r'https?:|#', url): return m.group(0)
    path, _, frag = url.partition('#'); frag = '#'+frag if frag else ''
    if path in names: return f'{bang}[{text}]({names[path]}{ext}{frag})'
    full = (ROOT/'docs'/path).resolve().relative_to(ROOT).as_posix()
    if not repo: return f'{bang}[{text}](../{full}{frag})'
    if bang: return f'![{text}](https://raw.githubusercontent.com/{repo}/main/{full})'
    return f'[{text}](https://github.com/{repo}/{"tree" if (ROOT/full).is_dir() else "blob"}/main/{full}{frag})'

# GitHub wikis cannot play a video file, so a picture links to the player on the web page
VIDEO = 'https://ruchirguitar.github.io/ChuckStick/#video'
poster = f'https://raw.githubusercontent.com/{repo}/main/docs/site/build-reel.jpg' if repo else '../docs/site/build-reel.jpg'
REEL = f'<a href="{VIDEO}"><img src="{poster}" width="270" alt="Watch the 42 second build video"></a>\n\n**[▶ Watch the build in 42 seconds]({VIDEO})**'
fix = lambda s: re.sub(r'(!?)\[([^\]]*)\]\(([^)\s]+)\)', link, s)
out.mkdir(parents=True, exist_ok=True)
for a, b, _ in PAGES: (out/f'{b}.md').write_text(fix((ROOT/'docs'/f'{a}.md').read_text()))
g = out/'Build-Guide.md'; t = g.read_text(); assert t.count('## 20 m numbers') == 1; g.write_text(t.replace('## 20 m numbers', REEL+'\n\n## 20 m numbers'))
index = '\n'.join(f'- [{t}]({a}.md)' for a, _, t in PAGES)
(out/'Home.md').write_text(fix(f'''# ChuckStick wiki

![ChuckStick](images/banner.png)

ChuckStick is a homebrew HF whip antenna built around a drill chuck adapter. One stick covers one band, from 10 m to 80 m. New here? Start with the [build guide](build-guide.md).

{index}

## Watch the build

{REEL}

## What goes where

![What goes where](images/overview.png)

> Built and tested on 10, 15, 20 and 40 m, with some trial and error in the tuning. The other bands are calculated only. Read [Safety](safety.md) first, and do not drive with the antenna fitted.

If ChuckStick is useful to you, you can [buy me a coffee ☕](https://buymeacoffee.com/ruchir.vu22pr).
'''))
(out/'_Sidebar.md').write_text(('**[[ChuckStick|Home]]**\n\n' if repo else '**[ChuckStick](Home.md)**\n\n') + fix(index) + f'\n- [Build video]({VIDEO})\n')
