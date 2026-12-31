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

# Lokale illustraties van Vikram behouden bij elke synchronisatie.
ART=pathlib.Path(__file__).resolve().parent/'mahal-art'
OVERRIDES={"armour":["assets/ridder-armour.webp","assets/hof/ridder-armour.webp"],"faces":["assets/ridder-harnas-gezichten.webp","assets/hof/ridder-harnas-gezichten.webp","assets/ridder-avontuur.webp"],"roles":["assets/ridder-rollen.webp","assets/hof/ridder-rollen.webp"],"duel":["assets/ridder-strijd.webp"],"hero":["assets/rijk-held.webp"]}
for naam,paden in OVERRIDES.items():
    beeld=ART/(naam+'.webp')
    if not beeld.is_file():continue
    for pad in paden:
        doel=OUT/pad
        doel.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(beeld,doel)
for p in OUT.rglob('*'):
    if p.relative_to(OUT).parts[0] in HOUDEN or p.suffix not in('.html','.xml','.webmanifest'):continue
    t=p.read_text(encoding='utf8')
    # Het script zelf blijft gelijk, anders klopt de beveiligingscode (CSP) niet meer.
    kop,sep,script=t.partition('<script type="module">')
    for a,c in ADRES.items():kop=kop.replace(a,c)
    if kop+sep+script!=t:p.write_text(kop+sep+script,encoding='utf8')
(OUT/'CNAME').write_text(DOMEIN+'\n');(OUT/'.nojekyll').write_text('')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n'+''.join('Sitemap: https://%s/%ssitemap.xml\n'%(DOMEIN,d+'/' if d else '') for d in MAPPEN.values()))
