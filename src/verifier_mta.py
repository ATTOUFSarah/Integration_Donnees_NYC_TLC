"""Vérifie la liste utilisée pour Q6 avec les identifiants du portail MTA."""
import csv,json,urllib.request
from commun import RACINE,ecrire
url='https://data.ny.gov/resource/yfdc-w5jh.json?$limit=100'
with urllib.request.urlopen(url,timeout=90) as rep:
    officiel={int(r['taxi_zone']) for r in json.load(rep)}
with open(RACINE/'docs/zones_peage.csv',encoding='utf8') as f:
    local={int(r['LocationID']) for r in csv.DictReader(f)}
ecrire('controle_MTA.json',dict(url=url,officiel=sorted(officiel),ecart=sorted(local^officiel)))
assert local==officiel
