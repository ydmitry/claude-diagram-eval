#!/usr/bin/env python3
"""Builds docs/ (the site) from article.md and the saved runs.
    python3 build.py --runs RUNS   collect the figures and the data again (needs Pillow)
    python3 build.py               rebuild the two pages from article.md and docs/data
"""
import csv, html, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS, FIG, DATA = HERE/'docs', HERE/'docs/fig', HERE/'docs/data'
MODELS = [('haiku55','Haiku 5.5'),('sonnet56','Sonnet 5.6'),('opus56','Opus 5.6'),('fable52','Fable 5.2')]
NAME = dict(MODELS)
LEVELS = ['low','medium','high','xhigh','max']
esc = html.escape

def collect(runs: Path):
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image, ImageChops
    sys.path.insert(0, str(runs.parent))
    import figs as G, maxeffort as X, diverse as D
    from diverse_claims import DIVERSE, VOID
    rows, jobs = [], []
    for rnd in ('effort-round','ladder-round','diverse-round','max-round'):
        for m in sorted((runs/rnd).glob('f-*/meta.json')):
            d, x = m.parent, json.loads(m.read_text())
            level, model = x['arm'].split('-')
            made = (d/'figure.svg').exists()
            raw = json.loads((d/'make.raw.json').read_text()) if (d/'make.raw.json').exists() else {}
            s = None
            if made:
                s = X.core(d, x['claim']) if x['claim'] in X.CORE else D.shown(d, x['claim']) if x['claim'] in D.CLAIM else None
            rows.append({'claim':x['claim'],'model':model,'effort':level,'drawn':made,'cost_usd':round(x['cost'],4) if x.get('cost') else '',
                         'minutes':round(raw['duration_ms']/6e4,2) if raw else '','details_shown':s['yes'] if s else '','details_asked':s['of'] if s else '',
                         'details_missed':' | '.join(s['missed']) if s else ''})
            if made: jobs.append((d, f"{x['claim']}-{level}-{model}"))
    def pic(j):
        d, n = j
        i = Image.open(d/'pic.png').convert('RGB')
        b = ImageChops.difference(i, Image.new('RGB', i.size, 'white')).getbbox()
        p = 16
        i = i.crop((max(0,b[0]-p), max(0,b[1]-p), min(i.width,b[2]+p), min(i.height,b[3]+p)))
        i.save(FIG/f'{n}.webp', lossless=True)
        (FIG/f'{n}.svg').write_text((d/'figure.svg').read_text())
        return n, i.size
    with ThreadPoolExecutor(8) as ex: size = dict(ex.map(pic, jobs))
    rows.sort(key=lambda r: (r['claim'], LEVELS.index(r['effort']), list(NAME).index(r['model'])))
    with open(DATA/'figures.csv','w',newline='') as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    div = {c['id']: c for c in DIVERSE}
    out = []
    for c in sorted({r['claim'] for r in rows}):
        g = G.find(c)
        e = {'id':c,'text':g['text'],'claim':g['mark']}
        if c in X.CORE: e |= {'details':[g['parts'][i-1] for i in X.CORE[c]], 'details_before_the_cut':g['parts']}
        if c in div:
            void = [p for p in g['parts'] if (c,p) in VOID]
            e |= {'details':[p for p in g['parts'] if p not in void], 'planted_false_statement':div[c]['false']}
            if void: e['left_out_as_ambiguous'] = void
        out.append(e)
    (DATA/'claims.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (DATA/'sizes.json').write_text(json.dumps(size))

def load():
    rows = {(r['claim'], f"{r['effort']}-{r['model']}"): r for r in csv.DictReader(open(DATA/'figures.csv'))}
    return rows, {c['id']: c for c in json.loads((DATA/'claims.json').read_text())}, json.loads((DATA/'sizes.json').read_text())

def figure(claim, arm, lazy=True, level=True):
    r = ROWS[(claim, arm)]; effort, model = arm.split('-'); n = f'{claim}-{arm}'
    if r['drawn'] != 'True': return f'<figure><figcaption><b>{NAME[model]}</b></figcaption><p class="none">Drew nothing: it stopped to ask whether it could change the text.</p></figure>'
    w, h = SIZE[n]
    cap = f"<b>{NAME[model]}</b> <span>{effort + ' effort, ' if level else ''}${float(r['cost_usd']):.2f}</span>"
    alt = f"{NAME[model]}'s diagram, {effort} effort, for the claim: {CLAIMS[claim]['claim']}"
    return (f'<figure><figcaption>{cap}</figcaption><a href="fig/{n}.svg"><img src="fig/{n}.webp" width="{w//2}" height="{h//2}" alt="{esc(alt)}"'
            f'{" loading=lazy" if lazy else ""}></a></figure>')

def card(claim, arm, lazy, level, picked=False, small=False):
    r = ROWS[(claim, arm)]; effort, model = arm.split('-'); n = f'{claim}-{arm}'; w, h = SIZE[n]
    alt = f"{NAME[model]}'s diagram, {effort} effort, for the claim: {CLAIMS[claim]['claim']}"
    price = f"{effort} effort, ${float(r['cost_usd']):.2f}"
    return (f'<figure class="card {model}{" picked" if picked else ""}{" small" if small else ""}"><a href="fig/{n}.svg"><img src="fig/{n}.webp" width="{w//2}" height="{h//2}" alt="{esc(alt)}"'
            f'{" loading=lazy" if lazy else ""}></a><figcaption><b>{NAME[model]}</b>{"<em>my pick</em>" if picked else ""}<span>{price}</span></figcaption></figure>')

def plate(kind, claim, arms, lazy, number):
    """One comparison in the article: the pair large, and with `four` the two smaller models beside it under the claim itself."""
    if kind == 'levels': arms = [f'{l}-{m}' for l in arms for m in ('opus56', 'fable52')]
    arms = arms or ['low-opus56', 'low-fable52']
    level = any(not a.startswith('low') for a in arms)
    won = lambda a: kind != 'one' and not level and PICK[claim] == NAME[a.split('-')[1]]
    big = ''.join(card(claim, a, lazy, level, won(a)) for a in arms)
    label = f'<p class="label" id="example-{number}">Example {number}</p>'
    if kind != 'four': return f'<div class="plate {kind}">{label}{big}</div>'
    return (f'<div class="plate four-up">{label}<p class="says">{esc(CLAIMS[claim]["claim"])}</p>{big}<div class="side">'
            + ''.join(card(claim, f'low-{m}', lazy, level, small=True) for m in ('haiku55', 'sonnet56')) + '</div></div>')

def inline(s):
    s = esc(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)

def article(md):
    out, n = [], 0
    for b in re.split(r'\n\s*\n', md.strip()):
        b = b.strip()
        if m := re.fullmatch(r'\{\{(pair|one|four|levels) (\w+) ?(.*)\}\}', b):
            n += 1; out.append(plate(m[1], m[2], m[3].split(), n > 1, n))
        elif b.startswith('# '): out.append(f'<h1>{inline(b[2:])}</h1>')
        elif b.startswith('## '): out.append(f'<h2>{inline(b[3:])}</h2>')
        elif b.startswith('- '): out.append('<ul>' + ''.join(f'<li>{inline(l[2:])}</li>' for l in b.splitlines()) + '</ul>')
        elif b.startswith('|'):
            t = [[c.strip() for c in l.strip('|').split('|')] for l in b.splitlines()]
            out.append('<div class="scroll"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in t[0]) + '</tr></thead><tbody>' +
                       ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in t[2:]) + '</tbody></table></div>')
        else: out.append(f'<p>{inline(b)}</p>')
    return '\n'.join(out)

CSS = '''
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;background:#fff;color:#1b1d22;font:18px/1.6 Charter,"Bitstream Charter","Iowan Old Style",Georgia,serif}
main{max-width:44rem;margin:0 auto;padding:3rem 1.25rem 5rem}main.wide{max-width:96rem}
h1,h2,h3,figcaption,table,nav{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
h1{font-size:2.1rem;line-height:1.18;letter-spacing:-.015em;margin:0 0 1.2rem;text-wrap:balance}
h2{font-size:1.3rem;line-height:1.3;margin:2.8rem 0 .6rem}p,ul{margin:0 0 1.1rem}ul{padding-left:1.2rem}li{margin:.4rem 0}
a{color:#1d4fc4;text-underline-offset:.15em}code{font-size:.86em;background:#f2f3f5;padding:.1em .3em;border-radius:3px}
.row{display:grid;gap:1.5rem;margin:1.6rem 0 1.8rem}.pair{grid-template-columns:repeat(2,minmax(0,1fr))}
figure{margin:0;min-width:0}figcaption{font-size:.9rem;padding-bottom:.45rem;margin-bottom:.6rem;border-bottom:1px solid #d9dce2}
figcaption span{color:#5b6270;margin-left:.35rem}img{display:block;max-width:100%;height:auto}.none{font-size:.9rem;color:#5b6270}
.scroll{overflow-x:auto;margin:1.2rem 0 1.4rem}table{border-collapse:collapse;font-size:.92rem;width:100%;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:.5rem .9rem .5rem 0;border-bottom:1px solid #e3e5ea}th{color:#5b6270;font-weight:600}
.claim{border-top:1px solid #1b1d22;padding-top:1.1rem;margin-top:3rem;scroll-margin-top:1rem}.claim p{max-width:44rem}
.claim .pick{font:.92rem system-ui,sans-serif;color:#5b6270;margin-top:-.6rem}.four{grid-template-columns:repeat(4,minmax(0,1fr));align-items:start}details{margin-top:1rem}summary{cursor:pointer;font:600 .92rem system-ui,sans-serif;color:#1d4fc4}
nav{font-size:.92rem;line-height:2;max-width:60rem}nav a{margin-right:.8rem;white-space:nowrap}
.plate{display:grid;gap:1rem;margin:1.8rem 0 2rem;padding:1rem;background:#e9eef8;border-radius:14px}
.plate.pair{grid-template-columns:repeat(2,minmax(0,1fr))}.four-up{grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,.62fr);padding:1.5rem}
.label{grid-column:1/-1;margin:0;font:600 .92rem system-ui,-apple-system,"Segoe UI",sans-serif;color:#1d4fc4}.four-up .label{margin-bottom:-.6rem}
.says{grid-column:1/-1;font-size:1.35rem;line-height:1.4;margin:0 0 .4rem;max-width:44rem;text-wrap:balance}.side{display:grid;gap:1rem;grid-template-rows:1fr 1fr}
.card{display:flex;flex-direction:column;background:#fff;border-radius:8px;overflow:hidden}.card a{flex:1;display:flex;align-items:center;justify-content:center;padding:1.1rem .8rem}
.card figcaption{display:flex;align-items:baseline;gap:.6rem;margin:0;padding:.6rem .9rem;border:0;background:#f7f9fd}.card figcaption span{margin-left:auto;font-variant-numeric:tabular-nums}
.card em{font-style:normal;font-size:.8rem;color:#1d4fc4}.picked{box-shadow:0 0 0 2px #2f5fd0}.small figcaption{font-size:.82rem;padding:.45rem .8rem}.small a{padding:.9rem .7rem}
.plate.levels{grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:auto repeat(2,auto);grid-auto-flow:column;padding:1.5rem}
@media(max-width:44rem){.plate.levels{grid-template:none/repeat(2,minmax(0,1fr));grid-auto-flow:row;padding:1rem;gap:.7rem}.levels .card a{padding:.7rem .5rem}.levels figcaption{flex-wrap:wrap;font-size:.8rem}.levels figcaption span{margin-left:0}}
@media(min-width:72rem){.four-up,.plate.levels{width:68rem;margin-left:calc((100% - 68rem)/2)}}
@media(max-width:44rem){.four-up{grid-template-columns:minmax(0,1fr);padding:1rem}.side{grid-template:auto/repeat(2,minmax(0,1fr))}.says{font-size:1.15rem}.small figcaption{flex-wrap:wrap}}
@media(max-width:34rem){.plate.pair{grid-template-columns:minmax(0,1fr)}}
@media(max-width:70rem){.four{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:34rem){body{font-size:17px}.pair,.four{grid-template-columns:minmax(0,1fr)}h1{font-size:1.7rem}}
'''
def page(title, body, desc, wide=False):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><style>{CSS}</style></head>
<body><main{' class="wide"' if wide else ''}>
{body}
</main></body></html>
'''
def everything():
    b = ['<p><a href="index.html">Back to the article</a></p><h1>All 33 claims, drawn by four Claude models</h1>',
         '<p style="max-width:44rem">One try per model at low effort, nothing redrawn. Models run from the lowest list price to the highest. The price is what that diagram cost. Click a diagram to open its SVG.</p>',
         '<nav>' + ' '.join(f'<a href="#{c}">{c}</a>' for c in CLAIMS) + '</nav>']
    for c, x in CLAIMS.items():
        more = [l for l in LEVELS[1:] if any((c, f'{l}-{m}') in ROWS for m, _ in MODELS)]
        b.append(f'<section class="claim" id="{c}"><p dir="auto">{esc(x["claim"])}</p><p class="pick">Blind pick, Opus against Fable: <b>{PICK[c]}</b></p><div class="row four">' + ''.join(figure(c, f'low-{m}') for m, _ in MODELS) + '</div>')
        if more:
            b.append(f'<details><summary>Other effort levels: {", ".join(more)}</summary>' + ''.join(
                '<div class="row four">' + ''.join(figure(c, f'{l}-{m}', level=True) for m, _ in MODELS if (c, f'{l}-{m}') in ROWS) + '</div>' for l in more) + '</details>')
        b.append('</section>')
    return '\n'.join(b)

if __name__ == '__main__':
    if '--runs' in sys.argv: collect(Path(sys.argv[sys.argv.index('--runs')+1]).resolve())
    ROWS, CLAIMS, SIZE = load()
    PICK = {r['claim']: NAME.get(r['pick'], 'tie') for r in csv.DictReader(open(DATA/'blind-picks.csv'))}
    md = (HERE/'article.md').read_text()
    (DOCS/'index.html').write_text(page(md.splitlines()[0][2:], article(md), 'The same 33 diagrams drawn by Claude Opus 5.6 and Fable 5.2, side by side, with prices.'))
    (DOCS/'all.html').write_text(page('All 33 claims, drawn by four Claude models', everything(), 'Every diagram from the comparison, by Haiku 5.5, Sonnet 5.6, Opus 5.6 and Fable 5.2.', True))
    (DOCS/'.nojekyll').write_text('')
