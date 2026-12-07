# Sonda archiwów (07.12.2026): ile zapisów stron pracodawców Rosatomu na hh.ru (i stron elektrowni) mają Internet Archive i Common Crawl,
# czy zapisy zawierają listę ofert i wynagrodzenia. NIE odpytuje hh.ru ani stron pracodawców - tylko archiwa (web.archive.org, index.commoncrawl.org).
# Użycie: python3 narzedzia/sonda_hh_archiwum.py <folder_wyniku>
import sys, os, json, re, time, gzip, io
import requests

OUT = sys.argv[1] if len(sys.argv) > 1 else 'data/log/sonda/hh_archiwum'
os.makedirs(OUT, exist_ok=True)
S = requests.Session(); S.headers.update({'User-Agent': 'Mozilla/5.0 (keura.eu nuclear-jobs archive research; contact via keura.eu)'})

# pracodawcy z hh.ru (id z publicznych stron pracodawców)
HH = {'akkuyu_nuclear': 885567, 'inzh_divizion_ase': 107434, 'atomenergoproekt': 571706, 'rosatom_service': 1775793, 'titan2_sus': 966628}
DOMENY_HH = ['hh.ru', 'rabota.by', 'hh.kz', 'hh.uz']
# strony elektrowni i inwestorów (kopie w archiwach)
STRONY = {'npcbl_bd': 'npcbl.gov.bd', 'rooppur_bd': 'rooppurnpp.gov.bd', 'nppa_eg': 'nppa.gov.eg', 'nppd_ir': 'nppd.co.ir', 'aeoi_ir': 'aeoi.org.ir',
          'belaes_by': 'belaes.by', 'akkuyu_com': 'akkuyu.com', 'paks2_karrier': 'karrier.paks2.hu', 'ase_ec': 'ase-ec.ru', 'rosatom_career': 'rosatom-career.ru',
          'uzatom': 'uzatom.uz', 'npcil': 'npcil.nic.in'}

def get(url, **kw):
    for proba in range(3):
        try:
            r = S.get(url, timeout=120, **kw); time.sleep(2.5)
            if r.status_code in (429, 503, 504): time.sleep(30 * (proba + 1)); continue
            return r
        except Exception as e:
            err = e; time.sleep(20 * (proba + 1))
    return None

def ia(url, match='prefix', limit=50000, filtr=None):
    p = {'url': url, 'matchType': match, 'output': 'json', 'fl': 'timestamp,original,statuscode', 'collapse': 'urlkey', 'limit': limit}
    if filtr: p['filter'] = filtr
    r = get('https://web.archive.org/cdx/search/cdx', params=p)
    if r is None or r.status_code != 200: return {'err': None if r is None else r.status_code}
    try: w = r.json()[1:]
    except ValueError: return {'err': 'nie-JSON'}
    lata = {}
    for ts, u, sc in w: lata[ts[:4]] = lata.get(ts[:4], 0) + 1
    return {'n': len(w), 'lata': dict(sorted(lata.items())), 'przyklady': w[:6], 'ostatnie': w[-4:]}

# lista indeksów Common Crawl (ostatnie 6 przebiegów + kilka starszych co rok)
cc = []
r = get('https://index.commoncrawl.org/collinfo.json')
if r is not None and r.status_code == 200:
    ix = r.json(); cc = [x['id'] for x in ix[:6]] + [x['id'] for x in ix[6::8]][:6]

def cc_licz(url, match='prefix'):
    wyn = {}
    for c in cc:
        r = get(f'https://index.commoncrawl.org/{c}-index', params={'url': url, 'matchType': match, 'output': 'json', 'limit': 2000})
        if r is None: wyn[c] = 'blad'; continue
        if r.status_code == 404: wyn[c] = 0; continue
        if r.status_code != 200: wyn[c] = f'HTTP {r.status_code}'; continue
        linie = [json.loads(l) for l in r.text.splitlines() if l.strip()]
        wyn[c] = len(linie)
        if linie and 'przyklad' not in wyn: wyn['przyklad'] = {k: linie[0].get(k) for k in ('url', 'timestamp', 'status', 'filename', 'offset', 'length')}
    return wyn

def zawartosc_ia(ts, u):
    """Czy zapis ma listę ofert (linki /vacancy/<nr>) i kwoty (₽ / руб / от ... до ...)."""
    r = get(f'https://web.archive.org/web/{ts}id_/{u}')
    if r is None or r.status_code != 200: return {'err': None if r is None else r.status_code}
    t = r.text
    return {'bajtow': len(t), 'linki_ofert': len(set(re.findall(r'/vacancy/(\d{5,})', t))), 'kwoty': len(re.findall(r'(₽|руб\.|\bот \d[\d\s]{3,}|\bдо \d[\d\s]{3,})', t)),
            'tytuly': re.findall(r'data-qa="vacancy-serp__vacancy-title"[^>]*>([^<]{5,90})<', t)[:8]}

wynik = {'cc_indeksy': cc, 'hh': {}, 'strony': {}}
for k, i in HH.items():
    d = {}
    for dom in DOMENY_HH:
        d[dom + '_employer'] = ia(f'{dom}/employer/{i}')
    d['hh.ru_search_employer_id'] = ia('hh.ru/search/vacancy', filtr=f'original:.*employer_id={i}.*', limit=20000)
    d['cc_hh.ru_employer'] = cc_licz(f'hh.ru/employer/{i}*', match='exact') if cc else 'brak indeksów'
    # dwa przykładowe zapisy: najstarszy i najnowszy z kodem 200
    for klucz in ('hh.ru_employer', 'hh.ru_search_employer_id'):
        z = d.get(klucz, {})
        ok = [x for x in (z.get('przyklady', []) + z.get('ostatnie', [])) if x[2] == '200']
        if ok:
            d[klucz + '_zawartosc_stary'] = zawartosc_ia(ok[0][0], ok[0][1])
            d[klucz + '_zawartosc_nowy'] = zawartosc_ia(ok[-1][0], ok[-1][1])
    wynik['hh'][k] = d
    print(k, {kk: (v.get('n') if isinstance(v, dict) else v) for kk, v in d.items() if 'zawartosc' not in kk}, flush=True)
    json.dump(wynik, open(os.path.join(OUT, 'wynik.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for k, dom in STRONY.items():
    d = {'ia': ia(dom, match='domain', limit=20000)}
    if cc: d['cc'] = cc_licz(dom, match='domain')
    # adresy wyglądające na oferty / ogłoszenia rekrutacyjne
    ad = [x[1] for x in d['ia'].get('przyklady', [])]
    wynik['strony'][k] = d
    print(k, d['ia'].get('n'), d['ia'].get('lata'), {c: v for c, v in d.get('cc', {}).items() if c != 'przyklad'}, flush=True)
    json.dump(wynik, open(os.path.join(OUT, 'wynik.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
