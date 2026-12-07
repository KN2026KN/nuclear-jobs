# Sonda hh.ru (07.12.2026): czy runner GitHub ma dostęp, co mówi robots.txt i umowa użytkownika, jak wygląda wyszukiwarka i API.
# Tylko odczyt (GET). Oferty z hh.ru trafią do bazy wyłącznie jako `tylko_analiza` (Rosatom, Rosja, Białoruś, Węgry - nigdy na stronie).
# Użycie: python3 narzedzia/sonda_hh.py <folder_wyniku>
import sys, os, json, re, time, urllib.parse
import requests

OUT = sys.argv[1] if len(sys.argv) > 1 else 'data/log/sonda/hh'
os.makedirs(OUT, exist_ok=True)
UA_WWW = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36',
          'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8'}
UA_API = {'User-Agent': 'KeuraNuclearResearch/1.0 (dzmitry@keura.eu)', 'HH-User-Agent': 'KeuraNuclearResearch/1.0 (dzmitry@keura.eu)'}
ZAPYTANIA = ['Аккую', 'Эль-Дабаа', 'Руппур', 'АЭС Бангладеш', 'Пакш', 'Белорусская АЭС', 'Куданкулам', 'Тяньвань', 'Сюйдапу', 'Бушер',
             'АЭС Узбекистан', 'АЭС Казахстан', 'Ленинградская АЭС-2', 'Курская АЭС-2', 'Росатом инженер по качеству']
wynik = {}

def get(url, h, **kw):
    t = time.time()
    try:
        r = requests.get(url, headers=h, timeout=40, **kw)
        return r, round(time.time() - t, 1)
    except Exception as e:
        return e, round(time.time() - t, 1)
    finally:
        time.sleep(2.0)

def zapisz(nazwa, tekst):
    open(os.path.join(OUT, nazwa), 'w', encoding='utf-8').write(tekst)

# 1. robots.txt
r, s = get('https://hh.ru/robots.txt', UA_WWW)
if isinstance(r, Exception): wynik['robots'] = {'err': str(r)[:200]}
else:
    wynik['robots'] = {'status': r.status_code, 's': s, 'bytes': len(r.text)}
    zapisz('robots.txt', r.text[:60000])
    blok = []; ua = []
    for l in r.text.splitlines():
        l = l.strip()
        if l.lower().startswith('user-agent'): ua = [l]
        elif l.lower().startswith(('disallow', 'allow')) and ua and ua[0].endswith('*'):
            blok.append(l)
    wynik['robots']['dla_wszystkich'] = blok[:120]
    wynik['robots']['search_vacancy_zakaz'] = [l for l in blok if 'search' in l.lower() or 'vacanc' in l.lower()]

# 2. umowa użytkownika - fragmenty o robotach, parsowaniu, automatycznym zbieraniu
for nazwa, url in [('umowa', 'https://hh.ru/article/agreement'), ('umowa_konto', 'https://hh.ru/account/agreement'), ('api_regulamin', 'https://dev.hh.ru/admin/developer_agreement')]:
    r, s = get(url, UA_WWW)
    if isinstance(r, Exception): wynik[nazwa] = {'err': str(r)[:200]}; continue
    tx = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r.text, flags=re.S | re.I)
    tx = re.sub(r'<[^>]+>', ' ', tx); tx = re.sub(r'\s+', ' ', tx)
    frag = []
    for m in re.finditer(r'(автоматизир|парс|робот|скрипт|программн\w* средств|копирован|сбор\w* (информац|данн)|массов)', tx, re.I):
        frag.append(tx[max(0, m.start() - 250):m.end() + 250])
    wynik[nazwa] = {'status': r.status_code, 'final': r.url, 'bytes': len(r.text), 'fragmenty': frag[:20]}

# 3. API (oficjalne) - wyszukiwanie wakansji
api = {}
for q in ZAPYTANIA:
    r, s = get('https://api.hh.ru/vacancies', UA_API, params={'text': q, 'per_page': 20})
    if isinstance(r, Exception): api[q] = {'err': str(r)[:200]}; continue
    d = {'status': r.status_code, 's': s}
    try:
        j = r.json(); d.update(found=j.get('found'), pages=j.get('pages'))
        d['przyklady'] = [{'id': v.get('id'), 'name': v.get('name'), 'employer': (v.get('employer') or {}).get('name'), 'area': (v.get('area') or {}).get('name'),
                           'salary': v.get('salary'), 'archived': v.get('archived'), 'published_at': v.get('published_at')} for v in (j.get('items') or [])[:5]]
        if r.status_code != 200: d['body'] = r.text[:400]
    except ValueError:
        d['body'] = r.text[:400]
    api[q] = d
wynik['api'] = api

# 4. API - szczegóły jednej oferty i oferty archiwalne (sprawdzenie, czy archiwalne są dostępne po id)
pierwsza = next((p['id'] for d in api.values() for p in d.get('przyklady', []) if p.get('id')), None)
if pierwsza:
    r, s = get(f'https://api.hh.ru/vacancies/{pierwsza}', UA_API)
    if not isinstance(r, Exception):
        try:
            j = r.json()
            wynik['api_oferta'] = {'status': r.status_code, 'pola': sorted(j.keys()), 'archived': j.get('archived'), 'opis_znakow': len(j.get('description') or '')}
        except ValueError:
            wynik['api_oferta'] = {'status': r.status_code, 'body': r.text[:300]}

# 5. Strona wyszukiwarki (WWW) - na wypadek blokady API
www = {}
for q in ZAPYTANIA[:4]:
    url = 'https://hh.ru/search/vacancy?' + urllib.parse.urlencode({'text': q, 'area': '', 'items_on_page': 20})
    r, s = get(url, UA_WWW)
    if isinstance(r, Exception): www[q] = {'err': str(r)[:200]}; continue
    ids = sorted(set(re.findall(r'hh\.ru/vacancy/(\d+)', r.text)) | set(re.findall(r'/vacancy/(\d+)', r.text)))
    m = re.search(r'(Найден\w*[^<]{0,60}ваканс\w*)', r.text)
    www[q] = {'status': r.status_code, 's': s, 'bytes': len(r.text), 'final': r.url[:200], 'ids': len(ids), 'naglowek': m.group(1) if m else None,
              'captcha': bool(re.search(r'captcha|капч', r.text, re.I))}
wynik['www'] = www

# 6. Wayback - czy archiwum ma strony ofert hh.ru (historia sprzed dziś)
wb = {}
for q, u in [('vacancy_prefix', 'hh.ru/vacancy/'), ('akkuyu_search', 'hh.ru/search/vacancy?text=%D0%90%D0%BA%D0%BA%D1%83%D1%8E')]:
    r, s = get('https://web.archive.org/cdx/search/cdx', UA_API, params={'url': u, 'matchType': 'prefix', 'output': 'json', 'limit': 5, 'fl': 'timestamp,original'})
    wb[q] = {'err': str(r)[:200]} if isinstance(r, Exception) else {'status': r.status_code, 'body': r.text[:600]}
wynik['wayback'] = wb

json.dump(wynik, open(os.path.join(OUT, 'wynik.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if k in ('robots',) else '...') for k, v in wynik.items()}, ensure_ascii=False)[:3000])
for q, d in api.items(): print('API', q, d.get('status'), d.get('found'))
for q, d in www.items(): print('WWW', q, d.get('status'), d.get('ids'), d.get('captcha'))
