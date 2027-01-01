#!/usr/bin/env python3
"""Haalt de site op uit marcgeukens/Schaakacademie.be en zet ze klaar voor dit domein.
Gebruik: python3 .github/sync.py <map van Schaakacademie.be>   (draait elk uur via .github/workflows/sync.yml)
Pas hier niets met de hand aan: wijzigingen horen in Schaakacademie.be, anders zijn ze na de volgende keer weg."""
import shutil,sys,pathlib
SRC=pathlib.Path(sys.argv[1]);OUT=pathlib.Path(__file__).resolve().parent.parent
DOMEIN='chessmahal.com';MAPPEN={'in':'','hi':'hi','ta':'ta','bn':'bn','mr':'mr','te':'te'}  # bronmap -> doelmap
ADRES={'https://schaakacademie.be/en/':'https://chesselot.com/','https://schaakacademie.be/sw/':'https://chesselot.com/sw/','https://schaakacademie.be/es/':'https://chesselot.com/es/','https://schaakacademie.be/latam/':'https://chesselot.com/latam/','https://schaakacademie.be/zh/':'https://chesselot.com/zh/','https://schaakacademie.be/yue/':'https://chesselot.com/yue/','https://schaakacademie.be/fr/':'https://chesselot.com/fr/','https://schaakacademie.be/in/':'https://chessmahal.com/','https://schaakacademie.be/hi/':'https://chessmahal.com/hi/','https://schaakacademie.be/de/':'https://chesselot.com/de/','https://schaakacademie.be/pt/':'https://chesselot.com/pt/','https://schaakacademie.be/tr/':'https://chesselot.com/tr/','https://schaakacademie.be/ar/':'https://chesselot.com/ar/','https://schaakacademie.be/ta/':'https://chessmahal.com/ta/','https://schaakacademie.be/bn/':'https://chessmahal.com/bn/','https://schaakacademie.be/mr/':'https://chessmahal.com/mr/','https://schaakacademie.be/te/':'https://chessmahal.com/te/'}
HOUDEN={'.git','.github','README.md','LICENSE'}
if not (SRC/next(iter(MAPPEN))/'index.html').exists():sys.exit('Bron onvolledig')
MAPPEN={b:d for b,d in MAPPEN.items() if (SRC/b/'index.html').exists()}
for x in OUT.iterdir():
    if x.name in HOUDEN:continue
    shutil.rmtree(x) if x.is_dir() else x.unlink()
for b,d in MAPPEN.items():shutil.copytree(SRC/b,OUT/d,dirs_exist_ok=True)
sys.path.insert(0,str(SRC/'vertaling'));import verhuis
# Het Nederlands staat op Chesselot onder /nl/
if DOMEIN=='chesselot.com':verhuis.maak(SRC,OUT/'nl');MAPPEN['nl']='nl'
for p in OUT.rglob('*'):
    if p.relative_to(OUT).parts[0] in HOUDEN or p.suffix not in('.html','.xml','.webmanifest'):continue
    t=p.read_text(encoding='utf8')
    # Het script zelf blijft gelijk, anders klopt de beveiligingscode (CSP) niet meer.
    kop,sep,script=t.partition('<script type="module">')
    for a,c in ADRES.items():kop=kop.replace(a,c)
    kop=verhuis.adressen(kop)
    if kop+sep+script!=t:p.write_text(kop+sep+script,encoding='utf8')
NAAM='Chess Mahal' if 'mahal' in DOMEIN else 'Chesselot'
# Onbekend adres: bekende korte namen gaan meteen naar de juiste pagina, de rest krijgt een vriendelijke pagina met een weg terug.
WEG={'regels':'nl/uitleg/','rules':'learn/','avontuur':'nl/rijk.html','adventure':'realm.html','rijk':'nl/rijk.html','leren':'nl/uitleg/'} if NAAM=='Chesselot' else {'rules':'learn/','adventure':'realm.html'}
import json
(OUT/'404.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>'+NAAM+'</title><style>body{margin:0;min-height:100vh;display:grid;place-content:center;justify-items:center;text-align:center;gap:16px;padding:24px;box-sizing:border-box;background:#0d1729;color:#f4ead2;font:18px/1.5 system-ui,sans-serif}b{font-size:84px;line-height:1}h1{margin:0;font:700 34px Georgia,serif;color:#ffd98d}p{margin:0;max-width:30em}a{display:inline-block;padding:13px 26px;border-radius:14px;background:#efbd59;color:#1b1407;font-weight:700;text-decoration:none}</style><script>var w='+json.dumps(WEG)+',p=location.pathname.replace(/^[/]|[/]$|[.]html$/g,"").toLowerCase();if(w[p])location.replace("/"+w[p])</script></head><body><b>♞</b><h1>This square is empty</h1><p>The knight jumped to a page that isn’t here.</p><a href="/">'+NAAM+'</a></body></html>',encoding='utf8')
(OUT/'CNAME').write_text(DOMEIN+'\n');(OUT/'.nojekyll').write_text('')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n'+''.join('Sitemap: https://%s/%ssitemap.xml\n'%(DOMEIN,d+'/' if d else '') for d in MAPPEN.values()))
