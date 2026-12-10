# 10.12.2026: sonda publicznych API systemów rekrutacyjnych (Workday, Greenhouse, Lever, SmartRecruiters, SAP SF CSB) dla kandydatów z data/pracodawcy/sonda.json.
# Tylko odczyt list ofert. Zapis: liczba ofert, ile z jądrowym słowem w tytule, przykładowe kraje/miasta. BEZ treści ofert (repo publiczne).
import json, re, sys, time, requests
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36', 'Accept-Language': 'en-US,en;q=0.8'}
S = requests.Session(); S.headers.update(UA)
JAD = re.compile(r'nuclear|nucl[ée]aire|reactor|radiat|radiolog|atom|kernkraft|jądrow|smr\b|fusion|plant operator|senior reactor|health physics|fuel', re.I)
WD = re.compile(r'https://([a-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([A-Za-z0-9_-]+)')
GH = re.compile(r'(?:boards|job-boards)(?:-api)?\.greenhouse\.io/(?:embed/job_board\?for=|v1/boards/)?([a-z0-9_-]+)', re.I)
LV = re.compile(r'jobs\.lever\.co/([a-z0-9_-]+)', re.I)
SR = re.compile(r'(?:jobs|careers)\.smartrecruiters\.com/([A-Za-z0-9_-]+)')
SF = re.compile(r'https://([a-z0-9-]+\.jobs\.hr\.cloud\.sap)')

def wd(t, w, s):
    api = f'https://{t}.{w}.myworkdayjobs.com/wday/cxs/{t}/{s}/jobs'; L = []; off = 0
    while off < 2000:
        r = S.post(api, json={'appliedFacets': {}, 'limit': 20, 'offset': off, 'searchText': ''}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=30)
        if r.status_code != 200: return {'blad': f'HTTP {r.status_code}'}
        d = r.json(); jp = d.get('jobPostings') or []
        L += [(j.get('title', ''), j.get('locationsText', '')) for j in jp]; off += 20
        if not jp or off >= (d.get('total') or 0): break
        time.sleep(1)
    return L
def gh(b):
    r = S.get(f'https://boards-api.greenhouse.io/v1/boards/{b}/jobs', timeout=30)
    if r.status_code != 200: return {'blad': f'HTTP {r.status_code}'}
    return [(j.get('title', ''), (j.get('location') or {}).get('name', '')) for j in r.json().get('jobs', [])]
def lv(b):
    r = S.get(f'https://api.lever.co/v0/postings/{b}?mode=json', timeout=30)
    if r.status_code != 200: return {'blad': f'HTTP {r.status_code}'}
    return [(j.get('text', ''), (j.get('categories') or {}).get('location', '')) for j in r.json()]
def sr(b):
    r = S.get(f'https://api.smartrecruiters.com/v1/companies/{b}/postings?limit=100', timeout=30)
    if r.status_code != 200: return {'blad': f'HTTP {r.status_code}'}
    d = r.json(); return [(j.get('name', ''), ((j.get('location') or {}).get('city') or '') + ',' + ((j.get('location') or {}).get('country') or '')) for j in d.get('content', [])] + [('', '')] * max(0, (d.get('totalFound') or 0) - 100)
def sf(h):
    r = S.post(f'https://{h}/services/recruiting/v1/jobs', json={'locale': 'en_US', 'pageNumber': 0, 'sortBy': '', 'keywords': '', 'location': '', 'facetFilters': {}, 'brand': '', 'skills': [], 'categoryId': 0, 'alertId': '', 'rcmCandidateId': ''}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=30)
    if r.status_code != 200: return {'blad': f'HTTP {r.status_code}'}
    d = r.json(); res = d.get('jobSearchResult') or []
    return [((x.get('response') or {}).get('unifiedStandardTitle') or (x.get('response') or {}).get('urlTitle', ''), ','.join((x.get('response') or {}).get('jobLocationShort') or [])) for x in res] + [('', '')] * max(0, (d.get('totalJobs') or 0) - len(res))

def podsumuj(L):
    if isinstance(L, dict): return L
    return {'ofert': len(L), 'jadrowe_w_tytule': sum(1 for t, _ in L if JAD.search(t or '')), 'miejsca': sorted({(m or '')[:40] for _, m in L if m})[:8]}

kand = json.load(open('data/pracodawcy/sonda.json', encoding='utf-8'))
extra = json.load(open('narzedzia/sonda_ats_extra.json', encoding='utf-8')) if len(sys.argv) < 2 else []
wyn = []
for x in kand + extra:
    if x.get('kraj') in ('RU', 'BY', 'HU') or not (x.get('platforma') or x.get('ats')): continue
    rec = {'nazwa': x['nazwa'], 'kraj': x['kraj'], 'platforma': x.get('platforma'), 'kariera': x.get('kariera')}
    try:
        html = ''
        for u in [x.get('ats_url'), x.get('kariera'), x.get('www')]:
            if not u: continue
            try:
                r = S.get(u, timeout=25); html += r.url + ' ' + r.text
            except Exception as e: rec.setdefault('bledy', []).append(str(e)[:80])
        znal = {}
        for m in WD.finditer(html):
            if m.group(3) not in ('wday', 'en-US', 'cxs'): znal.setdefault('workday', set()).add(m.groups())
        for m in GH.finditer(html): znal.setdefault('greenhouse', set()).add(m.group(1).lower())
        for m in LV.finditer(html): znal.setdefault('lever', set()).add(m.group(1).lower())
        for m in SR.finditer(html): znal.setdefault('smartrecruiters', set()).add(m.group(1))
        for m in SF.finditer(html): znal.setdefault('sf', set()).add(m.group(1))
        for k, v in (x.get('ats') or {}).items(): znal.setdefault(k, set()).update(v if isinstance(v, list) else [v])
        for typ, ids in znal.items():
            for i in list(ids)[:3]:
                try:
                    if typ == 'workday': L = wd(*(i if isinstance(i, tuple) else WD.match(i).groups()))
                    elif typ == 'greenhouse': L = gh(i)
                    elif typ == 'lever': L = lv(i)
                    elif typ == 'smartrecruiters': L = sr(i)
                    else: L = sf(i)
                    rec.setdefault('api', []).append({'typ': typ, 'id': '/'.join(i) if isinstance(i, tuple) else i, **podsumuj(L)})
                except Exception as e:
                    rec.setdefault('api', []).append({'typ': typ, 'id': str(i), 'blad': str(e)[:120]})
                time.sleep(1)
    except Exception as e:
        rec['blad'] = str(e)[:150]
    print(json.dumps(rec, ensure_ascii=False), flush=True); wyn.append(rec)
json.dump(wyn, open('data/log/sonda/sonda_ats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
