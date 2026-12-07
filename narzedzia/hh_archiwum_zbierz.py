# Historia ofert pracodawców Rosatomu z hh.ru - WYŁĄCZNIE z kopii w Internet Archive (07.12.2026).
# hh.ru nie jest odpytywane (zakaz w umowie pkt 9.7 i robots.txt) - czytamy tylko web.archive.org.
# Zapisy: strony pracodawcy (hh.ru/employer/<id>) i strony wyszukiwania z employer_id albo z nazwą projektu w zapytaniu.
# Z każdej kopii: tytuł, wynagrodzenie, miasto, id oferty, data kopii. Wynik (zaszyfrowany jak reszta raw/): raw/archiwum/hh/<klucz>.json.gz
# Wszystko `tylko_analiza` - nigdy na stronę. Użycie: python3 narzedzia/hh_archiwum_zbierz.py [limit_sekund]
import os, re, sys, json, gzip, time, html as H
import requests
from urllib.parse import quote

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 5000
START = time.time()
S = requests.Session(); S.headers.update({'User-Agent': 'Mozilla/5.0 (keura.eu nuclear-jobs archive research; contact via keura.eu)'})
PRACODAWCY = {'akkuyu_nuclear': 885567, 'inzh_divizion_ase': 107434, 'atomenergoproekt': 571706, 'rosatom_service': 1775793,
              'titan2_sus': 966628, 'goskorporaciya_rosatom': 577743}
PROJEKTY = ['Аккую', 'Эль-Дабаа', 'Руппур', 'Бушер', 'Белорусская АЭС', 'Пакш', 'Куданкулам', 'Тяньвань', 'Сюйдапу', 'Египет АЭС', 'Турция АЭС', 'Бангладеш АЭС']
OUT = 'raw/archiwum/hh'; os.makedirs(OUT, exist_ok=True)
STAN = 'data/archiwum/hh_stan.json'

def czas(): return time.time() - START < LIMIT

def get(url, **kw):
    for p in range(4):
        try:
            r = S.get(url, timeout=150, **kw); time.sleep(2.0)
            if r.status_code in (429, 502, 503, 504): time.sleep(min(30 * 2 ** p, 240)); continue
            return r
        except requests.RequestException:
            time.sleep(min(20 * 2 ** p, 120))
    return None

def cdx(url, match='prefix', filtr=None):
    p = {'url': url, 'matchType': match, 'output': 'json', 'fl': 'timestamp,original', 'filter': ['statuscode:200'] + ([filtr] if filtr else []), 'collapse': 'digest', 'limit': 20000}
    r = get('https://web.archive.org/cdx/search/cdx', params=p)
    if r is None or r.status_code != 200: return None
    try: return [x for x in r.json()[1:] if len(x) == 2]
    except ValueError: return None

KARTA = re.compile(r'href="(?:https?://[a-z.]*hh\.ru)?/vacancy/(\d{5,})[^"]*"[^>]*>(.{3,300}?)</a>', re.S)
KWOTA = re.compile(r'((?:от|до)?\s*[\d   ]{3,}(?:\s*[–-]\s*[\d   ]{3,})?\s*(?:₽|руб\.?|RUB|USD|\$|EUR|€))', re.I)

def oferty(html):
    """Karty ofert z kopii strony hh.ru (różne wersje układu 2008-2026): id, tytuł, kwota w pobliżu karty, miasto."""
    out = {}
    for m in KARTA.finditer(html):
        i, t = m.group(1), re.sub(r'<[^>]+>|\s+', ' ', H.unescape(m.group(2))).strip()
        if len(t) < 3 or i in out: continue
        okno = re.sub(r'<[^>]+>', ' ', html[m.end():m.end() + 2500]); okno = H.unescape(re.sub(r'\s+', ' ', okno))
        k = KWOTA.search(okno[:700])
        miasto = re.search(r'data-qa="vacancy-serp__vacancy-address"[^>]*>([^<]{2,80})<', html[m.end():m.end() + 4000])
        out[i] = {'id': i, 'tytul': t[:200], 'kwota': k.group(1).strip() if k else None, 'miasto': H.unescape(miasto.group(1)).strip() if miasto else None}
    return list(out.values())

def main():
    stan = json.load(open(STAN, encoding='utf-8')) if os.path.exists(STAN) else {}
    cele = [(k, f'hh.ru/employer/{i}', 'prefix', None) for k, i in PRACODAWCY.items()]
    cele += [(k + '_wyszukiwanie', 'hh.ru/search/vacancy', 'prefix', f'original:.*employer_id={i}([^0-9].*)?$') for k, i in PRACODAWCY.items()]
    for p in PROJEKTY:
        enc = quote(p)   # w archiwum adres zapisany z kodowaniem %D0%..; (?i) - wielkość liter w kodach dowolna
        cele.append(('projekt_' + re.sub(r'\W+', '_', p.lower()), 'hh.ru/search/vacancy', 'prefix', f'original:(?i).*text=[^&]*{re.escape(enc)}.*'))
    for k, url, match, filtr in cele:
        if not czas(): break
        st = stan.setdefault(k, {'zrobione': [], 'oferty': 0})
        w = cdx(url, match, filtr)
        if w is None: st['blad'] = 'CDX'; print(k, 'CDX błąd', flush=True); continue
        st.pop('blad', None); st['kopii'] = len(w)
        plik = f'{OUT}/{k}.json.gz'
        dane = json.load(gzip.open(plik, 'rt', encoding='utf-8')) if os.path.exists(plik) else {'cel': k, 'kopie': {}}
        nowe = 0
        for ts, u in w:
            if not czas(): break
            if ts in dane['kopie'] or ts in st['zrobione']: continue
            r = get(f'https://web.archive.org/web/{ts}id_/{u}')
            st['zrobione'].append(ts)
            if r is None or r.status_code != 200: continue
            of = oferty(r.text)
            dane['kopie'][ts] = {'url': u, 'oferty': of}; nowe += 1
        json.dump(dane, gzip.open(plik, 'wt', encoding='utf-8'), ensure_ascii=False)
        st['oferty'] = len({o['id'] for c in dane['kopie'].values() for o in c['oferty']})
        st['z_kwota'] = len({o['id'] for c in dane['kopie'].values() for o in c['oferty'] if o.get('kwota')})
        lata = {}
        for ts in dane['kopie']: lata[ts[:4]] = lata.get(ts[:4], 0) + 1
        st['lata'] = dict(sorted(lata.items()))
        print(f'{k}: kopii w archiwum {len(w)}, pobrane nowe {nowe}, ofert unikalnych {st["oferty"]} (z kwotą {st["z_kwota"]}), lata {st["lata"]}', flush=True)
        json.dump(stan, open(STAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('hh archiwum: czas', int(time.time() - START), 's', flush=True)

if __name__ == '__main__': main()
