# 23.12.2026: czy runner GitHub dostanie oferty bez Chrome właściciela (decyzja właściciela: „чтобы мой компьютер вообще не нужен был”).
# Sprawdza: 1) API Workday 11 źródeł (czy dalej 429), 2) własną stronę kariery GE Vernova (careers.gevernova.com, robots.txt: Disallow pusty).
# Tylko zwykłe zapytania z przerwami, bez obchodzenia odmów. Wynik: data/log/sonda/workday_alt.json
import json, re, sys, time, requests
S = requests.Session(); S.headers['User-Agent'] = 'Mozilla/5.0 (compatible; KeuraJobsBot/1.0; +https://keura.eu/praca/)'
W = {}
for c in json.load(open('data/pracodawcy/podlaczone.json')):
    if not isinstance(c, dict) or c.get('typ') != 'workday': continue
    m = re.match(r'(https://([^.]+)\.(wd\d+)\.myworkdayjobs\.com)/(?:[a-z]{2}-[A-Z]{2}/)?([^/?]+)', c['url'])
    try:
        r = S.post(f'{m.group(1)}/wday/cxs/{m.group(2)}/{m.group(4)}/jobs', json={'appliedFacets': {}, 'limit': 20, 'offset': 0, 'searchText': ''}, timeout=30)
        W[c['klucz']] = {'http': r.status_code, 'total': (r.json().get('total') if 'json' in r.headers.get('Content-Type', '') else None)}
    except Exception as e: W[c['klucz']] = {'blad': str(e)[:120]}
    time.sleep(2)
G = {}
try:
    r = S.get('https://careers.gevernova.com/sitemap.xml', timeout=30); G['indeks'] = r.status_code
    mapy = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', r.text); G['mapy'] = mapy
    en = [u for u in mapy if '-en.xml' in u]
    time.sleep(2); r = S.get(en[0], timeout=60); G['mapa_en'] = r.status_code
    U = [u for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', r.text) if '/job/' in u]
    G['ofert_w_mapie'] = len(U); G['przyklady'] = U[:5]
    G['strony'] = []
    for u in U[:3]:
        time.sleep(3); r = S.get(u, timeout=60)
        t = re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', r.text))
        G['strony'].append({'url': u, 'http': r.status_code, 'dl_tekstu': len(re.sub(r'\s+', ' ', t)),
                            'nuclear': bool(re.search(r'nuclear', r.text, re.I)), 'workday_link': bool(re.search(r'myworkdayjobs', r.text))})
except Exception as e: G['blad'] = str(e)[:200]
json.dump({'czas': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'workday': W, 'gevernova_www': G}, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print(json.dumps(W), json.dumps(G)[:1500])
