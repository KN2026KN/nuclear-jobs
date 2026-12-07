# Scalenie stanu archiwów po przebiegu równoległym (07.12.2026): data/archiwum/czesci/*.json -> data/archiwum/glebokosc.json,
# oznaczenie duplikatów, przeliczenie liczby ofert jądrowych tylko po zmianie reguły (kod/kp_jadro.py), podsumowanie do logu.
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from archiwum import GL, wczytaj, cele, duplikaty, przelicz_gdy_zmiana, zapisz_stan

G = wczytaj(GL, {})
czesci = sorted(glob.glob('data/archiwum/czesci/*.json'))
n = 0
for p in czesci:
    for k, v in json.load(open(p, encoding='utf-8')).items(): G[k] = v; n += 1
C = cele()
for k, z in duplikaty(C, G).items():
    g = G.setdefault(k, {'firma': C[k]['firma'], 'kraj': C[k]['kraj'], 'url': C[k]['url'], 'lata': {}})
    if g.get('status') != 'duplikat':
        g['status_przed_duplikatem'] = g.get('status'); g['jadrowych_razem_przed_duplikatem'] = g.get('jadrowych_razem', 0)
    g.update(status='duplikat', duplikat_z=z, jadrowych_razem=0, ofert_razem=0)
zapisz_stan(G)
przelicz_gdy_zmiana(G)
st = {}
for g in G.values(): st[g['status']] = st.get(g['status'], 0) + 1
print(f'scalenie: części {len(czesci)}, celów z części {n}, celów razem {len(G)}, statusy {st}')
for p in czesci: os.remove(p)   # pliki robocze przebiegu (nie trafiają do repozytorium)
