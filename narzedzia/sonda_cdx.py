# Sonda Internet Archive (07.12.2026): dla listy kandydatów na cele archiwum - czy archiwum ma zapisy, od kiedy,
# ile adresów w ostatnim roku i ile z nich wygląda na strony ofert (ten sam wzorzec co kod/archiwum.py).
# Użycie: python3 narzedzia/sonda_cdx.py <lista.json> <folder_wyniku>
import sys, os, json, time, re
import requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kod'))
from archiwum import SZCZEGOL, SMIECI

lst = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
S = requests.Session(); S.headers.update({'User-Agent': 'Mozilla/5.0 (keura.eu nuclear-jobs archive research; contact via keura.eu)'})
wyn = {}

def cdx(c, **p):
    q = {'url': c['url'], 'matchType': c.get('match', 'prefix'), 'output': 'json', 'fl': 'timestamp,original', 'filter': 'statuscode:200', 'collapse': 'urlkey'}
    q.update(p)
    for proba in range(3):
        try:
            r = S.get('https://web.archive.org/cdx/search/cdx', params=q, timeout=120)
            time.sleep(2.5)
            if r.status_code == 200:
                w = r.json() if r.text.strip() else []
                return [x for x in w[1:] if len(x) == 2] if w else []
            err = f'HTTP {r.status_code}'
        except Exception as e:
            err = type(e).__name__
        time.sleep(20 * (proba + 1))
    return err

for k, c in lst.items():
    d = {'url': c['url']}
    w = cdx(c, limit=1)
    if isinstance(w, str): d['err'] = w
    elif not w: d['najstarszy'] = None
    else:
        d['najstarszy'] = w[0][0][:8]
        for rok in ('2025', '2020'):
            x = cdx(c, **{'from': rok, 'to': rok, 'limit': 5000})
            if isinstance(x, str): d[rok] = x; continue
            sz = [u for _, u in x if SZCZEGOL.search(u) and not SMIECI.search(u)]
            d[rok] = {'adresow': len(x), 'ofert_wg_wzorca': len(sz), 'przyklady': sz[:5]}
    wyn[k] = d
    print(k, d.get('najstarszy'), d.get('err', ''), {r: (v if isinstance(v, str) else (v['adresow'], v['ofert_wg_wzorca'])) for r, v in d.items() if r in ('2025', '2020')}, flush=True)
    json.dump(wyn, open(os.path.join(out, 'wynik.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
