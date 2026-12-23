# Nowe źródła ofert (11.2026): Polska (PAA i nabory KPRM, CLOR), Europa (EDF UK / HPC, Sizewell C, Orano, CEA, Kozloduy NPP,
# Nuclearelectrica, ČEZ, Slovenské elektrárne, Vattenfall), według sondy z runnera GitHub (data/log/sonda/).
# Każde źródło: lista co noc (pełna lista aktualnych ofert) + pełna treść tylko nowych ofert (pamięć data/cache/znane_<źródło>.json),
# z limitem czasu na źródło. Format pliku dziennego: raw/RRRR-MM-DD/kp_sw_<źródło>_<dzień>.json
#   {'fetched', 'zrodlo', 'pracodawca', 'kraj', 'filtr', 'lista': [{id, url, tytul, ...}], 'tresci': {id: {tekst, ...}}}
# Tylko GET. Bez formularzy, logowania, kont. Bez nazwisk rekruterów (treść czyszczona w kp_parse).
import html as _html
import os, re, sys, json, time, datetime, urllib.parse
from bs4 import BeautifulSoup
from siec import S, get, znane, zapisz_znane, czas_ok, START, poprzedni_dzien

NOW = datetime.datetime.now(datetime.timezone.utc).isoformat()

def tekst_strony(html, sel=None):
    s = BeautifulSoup(html, 'html.parser')
    for x in s(['script', 'style', 'noscript', 'nav', 'header', 'footer', 'form', 'iframe', 'svg']): x.decompose()
    m = None
    for c in ([sel] if sel else []) + ['article', 'main', '[role=main]', '.job-description', '.content', '#content']:
        m = s.select_one(c)
        if m and len(m.get_text(strip=True)) > 200: break
        m = None
    m = m or s.body or s
    t = re.sub(r'[ \t\xa0]+', ' ', m.get_text('\n'))
    h1 = s.select_one('h1')
    return (h1.get_text(' ', strip=True) if h1 else ''), re.sub(r'\s*\n\s*', '\n', t).strip()[:30000]

def zapisz(out, day, zrodlo, meta, lista, tresci):
    json.dump({'fetched': NOW, 'zrodlo': zrodlo, 'lista_pelna': PELNA.get(zrodlo, True), **meta, 'lista': lista, 'tresci': tresci},
              open(os.path.join(out, f'kp_sw_{zrodlo}_{day}.json'), 'w', encoding='utf-8'), ensure_ascii=False)

def tresci_nowych(zrodlo, lista, day, limit_s, sel=None, pobierz=None, out=None):
    zn = znane(zrodlo); t0 = time.time()
    T = dict(poprzedni_dzien(os.path.join(out, f'kp_sw_{zrodlo}_{day}.json')).get('tresci') or {}) if out else {}
    for it in lista:
        if it['id'] in zn or it['id'] in T or it.get('bez_tresci'): continue
        if not czas_ok(t0, limit_s): break
        try:
            if pobierz: T[it['id']] = pobierz(it)
            else:
                h1, t = tekst_strony(get(it['url']).text, sel); T[it['id']] = {'h1': h1, 'tekst': t}
            zn[it['id']] = day
        except Exception as e:
            print(zrodlo, it['id'], str(e)[:150])
            if 'wstrzymane' in str(e) or 'Workday treść' in str(e): print(zrodlo, 'treści wstrzymane po odmowie serwera'); break
    zapisz_znane(zrodlo, zn, {x['id'] for x in lista})
    return T

def linki(url, wzorzec, idrx):
    """(lista ofert z jednej strony listy): linki pasujące do wzorca, id z idrx, tytuł = tekst linku (najdłuższy)."""
    html = get(url).text; s = BeautifulSoup(html, 'html.parser'); L = {}
    for a in s.find_all('a', href=True):
        h = urllib.parse.urljoin(url, a['href'].replace('&amp;', '&'))
        if not re.search(wzorzec, h): continue
        m = re.search(idrx, h); i = m.group(1) if m else h
        t = re.sub(r'\s+', ' ', a.get_text(' ', strip=True))
        if i not in L or len(t) > len(L[i]['tytul']): L[i] = {'id': i, 'url': h.split('?')[0] if '?' in h and 'jobs.cz' in h else h, 'tytul': t}
    if not L and '<loc>' in html:   # 07.12.2026: mapa strony XML (np. Slovenské elektrárne - pracovna-ponuka-sitemap.xml), tytuł z adresu
        for h in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', html):
            if not re.search(wzorzec, h): continue
            m = re.search(idrx, h); i = m.group(1) if m else h
            L[i] = {'id': i, 'url': h, 'tytul': re.sub(r'[-_]+', ' ', h.rstrip('/').rsplit('/', 1)[-1]).strip().capitalize()}
    return list(L.values()), html

PELNA = {}   # źródło -> czy lista jest kompletna (False: błąd w połowie, limit stron albo czasu - wtedy bez zamykania ofert)
LIMIT_LISTY = 240   # s na listę jednego źródła

def stronicuj(szablon, wzorzec, idrx, maks_stron, start=1, krok=1, zrodlo=None):
    wszystkie = {}; p = start; pelna = False; t0 = time.time()
    for n in range(maks_stron):
        if time.time() - t0 > LIMIT_LISTY or time.time() - START > 3000: print('lista: limit czasu', zrodlo); break
        try: L, _h = linki(szablon.format(p=p), wzorzec, idrx)
        except Exception as e:
            print('lista', szablon.format(p=p), str(e)[:120])
            if n == 0: raise
            if 'HTTP 404' in str(e): pelna = True        # strona za ostatnią = koniec listy
            break
        nowe = [x for x in L if x['id'] not in wszystkie]
        for x in nowe: wszystkie[x['id']] = x
        if not nowe or '{p}' not in szablon: pelna = True; break
        p += krok
    if zrodlo: PELNA[zrodlo] = pelna
    print(f'lista {zrodlo}: {len(wszystkie)} ofert, stron {n + 1}, {round(time.time() - t0)} s, pełna: {pelna}', flush=True)
    return list(wszystkie.values())

# ---------------------------------------------------------------- Polska
def kprm(out, day):
    """nabory.kprm.gov.pl (służba cywilna): PAA (instytucja 1020) + branża „atomistyka” (1486) + fraza „jądrow”."""
    baza = 'https://nabory.kprm.gov.pl/'
    zap = {'paa': 'Ad%5Bid_institution%5D%5B0%5D=inst1020', 'atom': 'Ad%5Bbranch_ids%5D%5B0%5D=1486', 'fraza': 'Ad%5Bphrase%5D=j%C4%85drow'}
    L = {}; PELNA['kprm'] = True
    for nazwa, q in zap.items():
        for p in range(1, 30 if nazwa != 'fraza' else 6):     # fraza: tylko 5 stron najnowszych (reszta to oferty niejądrowe)
            try: s = BeautifulSoup(get(f'{baza}?{q}&search-button=&page={p}&per-page=10').text, 'html.parser')
            except Exception as e:
                print('kprm', nazwa, p, str(e)[:120]); PELNA['kprm'] = False; break
            items = s.select('a.single'); przed = len(L)
            for a in items:
                pola = {}
                for r in a.select('.r'):
                    sp = r.select_one('span'); b = r.select_one('b')
                    if sp and b: pola[sp.get_text(strip=True).rstrip(':').lower()] = b.get_text(' ', strip=True)
                nr = (a.select_one('.id').get_text(strip=True) if a.select_one('.id') else '').replace('NR', '').strip()
                t = a.select_one('.title')
                i = nr or a['href']
                L.setdefault(i, {'id': i, 'url': urllib.parse.urljoin(baza, a['href']), 'tytul': t.get_text(' ', strip=True) if t else '',
                                 'pracodawca': pola.get('urząd'), 'dzial': pola.get('dział'), 'miasto': pola.get('miejscowość'), 'wazne_do': pola.get('ważne do'), 'zapytania': []})['zapytania'].append(nazwa)
            if len(items) < 10 or len(L) == przed: break
    dzis = datetime.date.today().isoformat()
    def termin(w):
        m = re.match(r'(\d{2})\.(\d{2})\.(\d{4})', w or '')
        return f'{m.group(3)}-{m.group(2)}-{m.group(1)}' if m else '9999'
    lista = [x for x in L.values() if termin(x.get('wazne_do')) >= dzis]     # 11.11.2026: po terminie - pomijamy (bez treści)
    print(f'kprm: {len(L)} na liście, {len(lista)} w terminie', flush=True)
    if not lista:   # 01.12.2026: brak otwartych naborów (wszystkie „ARCHIWALNE”) to stan normalny, nie błąd źródła
        print('kprm: brak otwartych naborów - źródło działa', flush=True); return 0, 0
    T = tresci_nowych('kprm', lista, day, 150, sel='.job-details, .content, main', out=out)
    zapisz(out, day, 'kprm', {'pracodawca': None, 'kraj': 'PL', 'filtr': 'kprm'}, lista, T)
    return len(lista), len(T)

def clor(out, day):
    """CLOR - ogłoszenia jako pliki PDF; tytuł z linku, bez pełnej treści."""
    u = 'https://clor.waw.pl/ogloszenia/praca-i-praktyki.html'
    s = BeautifulSoup(get(u).text, 'html.parser'); lista = []
    for a in s.find_all('a', href=True):
        h = urllib.parse.urljoin(u, a['href'])
        if re.search(r'/praca_i_praktyki/.*\.pdf', h, re.I) and not re.search(r'RODO|Formularz|klauzul', h, re.I):
            t = re.sub(r'\s+', ' ', (a.find_parent(['p', 'li', 'td', 'div']) or a).get_text(' ', strip=True))[:300]
            lista.append({'id': h.rsplit('/', 1)[-1], 'url': h, 'tytul': t or a.get_text(' ', strip=True), 'bez_tresci': True})
    zapisz(out, day, 'clor', {'pracodawca': 'Centralne Laboratorium Ochrony Radiologicznej (CLOR)', 'kraj': 'PL', 'filtr': None}, lista, {})
    return len(lista)

# ---------------------------------------------------------------- Wielka Brytania (SuccessFactors RMK, jak Westinghouse)
def _sf(out, day, zrodlo, base, zapytanie, pracodawca, limit_s, kraj='GB', filtr=None):
    from collect import sf_lista, sf_szczegoly
    WL = sf_lista(base, zapytanie)
    if not WL: raise RuntimeError(f'{zrodlo}: pusta lista')
    stare = poprzedni_dzien(os.path.join(out, f'kp_sw_{zrodlo}_{day}.json')).get('tresci') or {}
    J = sf_szczegoly(base, WL, zrodlo, day, limit_s, {k: {'descHtml': v.get('html'), 'meta': v.get('meta')} for k, v in stare.items()})
    lista = [{'id': x['path'], 'url': base + x['path'], 'tytul': x['title'], 'lokalizacja': x['loc'], 'data': x['date']} for x in WL]
    tresci = {k: {'html': v.get('descHtml'), 'meta': v.get('meta')} for k, v in J.items()}
    zapisz(out, day, zrodlo, {'pracodawca': pracodawca, 'kraj': kraj, 'filtr': filtr}, lista, tresci)
    return len(lista), len(J)

def iter_(out, day):
    return _sf(out, day, 'iter', 'https://iter.jobs.hr.cloud.sap', 'q=&locationsearch=', 'ITER Organization', 90, kraj='FR')

def fortum(out, day):
    # Fortum: tylko wyszukiwanie „nuclear” + filtr jądrowy na treści (Loviisa, ydinvoima)
    return _sf(out, day, 'fortum', 'https://jobs.fortum.com', 'q=nuclear&locationsearch=', 'Fortum', 90, kraj='FI', filtr='jadrowy')

def opg(out, day):
    # Ontario Power Generation (Darlington, Pickering, Darlington SMR) - poziom 2 (świat), filtr jądrowy
    # 19.11.2026: wyniki wyszukiwania ładuje JavaScript (tabela pusta od 13.11) - lista z oficjalnego kanału RSS strony kariery
    base = 'https://jobs.opg.com'
    try: return _sf(out, day, 'opg', base, 'q=nuclear&locationsearch=', 'Ontario Power Generation', 90, kraj='CA', filtr='jadrowy')
    except RuntimeError as e:
        if 'pusta lista' not in str(e): raise
    from collect import sf_szczegoly
    x = BeautifulSoup(get(f'{base}/services/rss/job/?locale=en_GB&keywords=(nuclear)').text, 'html.parser')
    WL = []
    for it in x.find_all('item'):
        link = (it.find('link').next_sibling if it.find('link') and not it.find('link').get_text(strip=True) else it.find('link').get_text(strip=True)) if it.find('link') else ''
        link = str(link or (it.find('guid').get_text(strip=True) if it.find('guid') else '')).strip()
        if not link.startswith(base): continue
        WL.append({'path': link[len(base):], 'title': it.find('title').get_text(strip=True) if it.find('title') else '', 'loc': '',
                   'date': it.find('pubdate').get_text(strip=True) if it.find('pubdate') else ''})
    if not WL: raise RuntimeError('opg: pusta lista (wyszukiwarka i RSS)')
    stare = poprzedni_dzien(os.path.join(out, f'kp_sw_opg_{day}.json')).get('tresci') or {}
    J = sf_szczegoly(base, WL, 'opg', day, 90, {k: {'descHtml': v.get('html'), 'meta': v.get('meta')} for k, v in stare.items()})
    lista = [{'id': w['path'], 'url': base + w['path'], 'tytul': w['title'], 'lokalizacja': w['loc'], 'data': w['date']} for w in WL]
    zapisz(out, day, 'opg', {'pracodawca': 'Ontario Power Generation', 'kraj': 'CA', 'filtr': 'jadrowy'}, lista,
           {k: {'html': v.get('descHtml'), 'meta': v.get('meta')} for k, v in J.items()})
    return len(lista), len(J)

def hpc(out, day):
    return _sf(out, day, 'hpc', 'https://hpcjobsservice.edfenergy.com', 'q=&locationsearch=', 'Hinkley Point C / Sizewell C Jobs Service (EDF i wykonawcy)', 180)

def szc(out, day):
    return _sf(out, day, 'szc', 'https://jobs.sizewellc.com', 'q=&locationsearch=', 'Sizewell C', 120)

def edfuk(out, day):
    lista = stronicuj('https://careers.edfenergy.com/jobs?page={p}', r'/job/[^/]+-jid-\d+', r'jid-(\d+)', 40, zrodlo='edfuk')
    if not lista: raise RuntimeError('EDF Energy: pusta lista')
    T = tresci_nowych('edfuk', lista, day, 150, out=out)
    zapisz(out, day, 'edfuk', {'pracodawca': 'EDF Energy', 'kraj': 'GB', 'filtr': 'jadrowy'}, lista, T)
    return len(lista), len(T)

# ---------------------------------------------------------------- Francja
def orano(out, day):
    lista = stronicuj('https://jobs.orano.group/en_US/jobs/SearchJobs/?jobOffset={p}', r'/jobs/JobDetail/', r'/JobDetail/[^/]*/(\d+)', 90, start=0, krok=12, zrodlo='orano')
    if not lista: raise RuntimeError('Orano: pusta lista')
    T = tresci_nowych('orano', lista, day, 180, out=out)
    zapisz(out, day, 'orano', {'pracodawca': 'Orano', 'kraj': 'FR', 'filtr': None}, lista, T)
    return len(lista), len(T)

def cea(out, day):
    lista = stronicuj('https://www.emploi.cea.fr/offre-de-emploi/liste-offres.aspx?page={p}', r'/offre-de-emploi/emploi-[^/]+_\d+\.aspx', r'_(\d+)\.aspx', 100, zrodlo='cea')
    if not lista: raise RuntimeError('CEA: pusta lista')
    T = tresci_nowych('cea', lista, day, 180, out=out)
    zapisz(out, day, 'cea', {'pracodawca': 'CEA', 'kraj': 'FR', 'filtr': 'jadrowy'}, lista, T)
    return len(lista), len(T)

# ---------------------------------------------------------------- Europa Środkowa i Wschodnia, Skandynawia
def kznpp(out, day):
    lista = stronicuj('https://www.kznpp.org/bg/jobs?page={p}', r'/bg/jobs/\d+$', r'/jobs/(\d+)', 10, zrodlo='kznpp')
    if not lista: raise RuntimeError('Kozloduy NPP: pusta lista')
    T = tresci_nowych('kznpp', lista, day, 60, out=out)
    zapisz(out, day, 'kznpp', {'pracodawca': 'АЕЦ Козлодуй (Kozloduy NPP)', 'kraj': 'BG', 'filtr': None}, lista, T)
    return len(lista), len(T)

def snn(out, day):
    lista = stronicuj('https://nuclearelectrica.ro/snn/category/joburi/page/{p}/', r'nuclearelectrica\.ro/snn/\d{4}/\d{2}/\d{2}/[^/]+/?$', r'/snn/(\d{4}/\d{2}/\d{2}/[^/]+)', 15, zrodlo='snn')   # 19.11.2026: 6 stron nie starczało (lista niepełna)
    if not lista: raise RuntimeError('Nuclearelectrica: pusta lista')
    T = tresci_nowych('snn', lista, day, 90, out=out)
    zapisz(out, day, 'snn', {'pracodawca': 'Nuclearelectrica (SNN)', 'kraj': 'RO', 'filtr': None}, lista, T)
    return len(lista), len(T)

def cez(out, day):
    # ČEZ publikuje oferty w swoim serwisie kdejinde.jobs.cz (portal jobs.cz, prowadzony przez ČEZ) - tylko jądrowe
    lista = stronicuj('https://beta.jobs.cz/prace/?keywords%5B%5D=%C4%8CEZ&page={p}', r'kdejinde\.jobs\.cz/pd/\d+', r'/pd/(\d+)', 40, zrodlo='cez')
    if not lista: raise RuntimeError('ČEZ: pusta lista')
    T = tresci_nowych('cez', lista, day, 150, out=out)
    zapisz(out, day, 'cez', {'pracodawca': 'ČEZ', 'kraj': 'CZ', 'filtr': 'jadrowy'}, lista, T)
    return len(lista), len(T)

def seas(out, day):
    # Slovenské elektrárne publikują oferty na profesia.sk (link z ich strony kariery) - tylko jądrowe
    lista = stronicuj('https://www.profesia.sk/praca/slovenske-elektrarne/C5070?page_num={p}', r'profesia\.sk/praca/slovenske-elektrarne/O\d+', r'/O(\d+)', 15, zrodlo='seas')
    if not lista: raise RuntimeError('Slovenské elektrárne: pusta lista')
    T = tresci_nowych('seas', lista, day, 120, out=out)
    zapisz(out, day, 'seas', {'pracodawca': 'Slovenské elektrárne', 'kraj': 'SK', 'filtr': 'jadrowy'}, lista, T)
    return len(lista), len(T)

def vattenfall(out, day):
    lista = stronicuj('https://careers.vattenfall.com/global/jobs?page={p}', r'/global/job/[^/]+-jid-\d+', r'jid-(\d+)', 60, zrodlo='vattenfall')
    if not lista: raise RuntimeError('Vattenfall: pusta lista')
    T = tresci_nowych('vattenfall', lista, day, 150, out=out)
    zapisz(out, day, 'vattenfall', {'pracodawca': 'Vattenfall', 'kraj': 'SE', 'filtr': 'jadrowy'}, lista, T)
    return len(lista), len(T)

# seas (Slovenské elektrárne na profesia.sk): lista ładowana skryptem, 0 linków z serwera - wyłączone (11.2026), funkcja zostaje do ponownej próby
# ---------------------------------------------------------------- IAEA (Taleo): wyszukiwarka REST przez POST - tylko odczyt listy (decyzja właściciela 11.11.2026)
def iaea(out, day):
    import requests
    from siec import S
    api = 'https://iaea.taleo.net/careersection/rest/jobboard/searchjobs?lang=en&portal=8105100373'
    filtry = lambda ids: {'searchFilterSelections': [{'id': i, 'selectedValues': []} for i in ids]}
    lista = []; strona = 1; total = None
    while True:
        body = {'multilineEnabled': False, 'sortingSelection': {'sortBySelectionParam': '3', 'ascendingSortingOrder': 'false'},
                'fieldData': {'fields': {'KEYWORD': '', 'LOCATION': ''}, 'valid': True},
                'filterSelectionParam': filtry(['POSTING_DATE', 'LOCATION', 'JOB_FIELD']),
                'advancedSearchFiltersSelectionParam': filtry(['ORGANIZATION', 'LOCATION', 'JOB_FIELD', 'JOB_NUMBER', 'URGENT_JOB', 'EMPLOYEE_STATUS', 'STUDY_LEVEL', 'WILL_TRAVEL', 'JOB_SHIFT']),
                'pageNo': strona}
        time.sleep(1.2)
        r = S.post(api, json=body, headers={'Content-Type': 'application/json', 'tz': 'GMT+01:00', 'tzname': 'Europe/Vienna',
                                            'Referer': 'https://iaea.taleo.net/careersection/ex/jobsearch.ftl?lang=en'}, timeout=40)
        if r.status_code != 200: raise RuntimeError(f'IAEA: HTTP {r.status_code} {r.text[:200]}')
        d = r.json(); req = d.get('requisitionList') or []
        if strona == 1: print('iaea diag', list(d.keys())[:10], json.dumps(req[:1])[:400], json.dumps(d.get('pagingData'))[:200], flush=True)
        for x in req:
            col = x.get('column') or []
            nr = x.get('contestNo') or x.get('jobId')
            try: lok = json.loads(col[1])[0] if len(col) > 1 else ''
            except Exception: lok = str(col[1]) if len(col) > 1 else ''
            cz = lok.split('-')
            miasto = cz[2] if len(cz) > 2 else 'Vienna'
            dl = re.match(r'(\d{4}-\d{2}-\d{2})', col[2]) if len(col) > 2 else None
            lista.append({'id': str(nr), 'url': 'https://iaea.taleo.net/careersection/ex/jobdetail.ftl?job=' + urllib.parse.quote(str(nr)) + '&lang=en',
                          'tytul': col[0] if col else '', 'miasto': miasto, 'lokalizacja': f'{miasto}, {cz[0] if cz else "Austria"}',
                          'wazne_do': dl.group(1) if dl else None})
        pg = d.get('pagingData') or {}; total = pg.get('totalCount') or total or 0
        if not req or strona * (pg.get('pageSize') or 25) >= total or strona > 20: break
        strona += 1
    if not lista: raise RuntimeError('IAEA: pusta lista')
    def pobierz(it):
        h = get(it['url']).text
        m = re.search(r'name="initialHistory"[^>]*value="([^"]*)"', h)
        if m:
            import html as H, urllib.parse as up
            v = up.unquote(H.unescape(m.group(1)))
            czesci = [c for c in v.split('!|!') if len(c) > 200]
            t = BeautifulSoup(max(czesci, key=len), 'html.parser').get_text('\n') if czesci else ''
        else:
            t = tekst_strony(h)[1]
        t = t.replace('!*!', '').replace('\\:', ':')
        return {'tekst': re.sub(r'\s*\n\s*', '\n', t).strip()[:30000]}
    T = tresci_nowych('iaea', lista, day, 120, pobierz=pobierz, out=out)
    zapisz(out, day, 'iaea', {'pracodawca': 'IAEA', 'kraj': 'AT', 'filtr': None}, lista, T)
    return len(lista), len(T)

def osge(out, day):
    """01.12.2026: ORLEN Synthos Green Energy (BWRX-300) - kariera.osge.com (softgarden). Lista z publicznego widżetu strony
    (POST, tylko odczyt - to samo zapytanie, które wysyła przeglądarka). 0 ofert = brak naborów, nie błąd."""
    from siec import S
    api = 'https://pcw-api.softgarden.de/widget-api/job-list/jobAds/'
    lista = []; strona = 1
    while strona <= 20:
        body = {'userId': '35a0ed6a-087f-4bdc-bbc1-02e1e02bd6ba', 'projectId': '7122d622-eb6e-42e7-beb8-65c8abeea05d',
                'pageId': 'e1767421-511c-46f3-ac0a-936e27b95afd', 'isStandalone': False, 'locale': 'pl', 'isActiveCustomJobPages': True,
                'isUseLayoutsOfSubsidiaries': False, 'filterStatus': {'careerLevel': False, 'category': True, 'partnership': True, 'region': True, 'location': True, 'company': False},
                'pageNumber': strona, 'numberOfJobsOnPage': 12, 'listState': {'search': '', 'location': {}, 'filters': {}, 'filterPredictions': {}},
                'jobListTitleNew': 'Nowa', 'isForCurrentLocale': False}
        time.sleep(1.2)
        r = S.post(api, json=body, headers={'Content-Type': 'application/json', 'Origin': 'https://kariera.osge.com', 'Referer': 'https://kariera.osge.com/'}, timeout=40)
        if r.status_code != 200: raise RuntimeError(f'OSGE: HTTP {r.status_code} {r.text[:200]}')
        d = (r.json() or {}).get('data') or {}
        jobs = d.get('jobs') or []
        if strona == 1: print('osge diag', d.get('jobsLength'), json.dumps(jobs[:1], ensure_ascii=False)[:600], flush=True)
        for j in jobs:
            i = str(j.get('id') or j.get('jobDbPVId') or j.get('jobId') or j.get('jobAdId') or '')
            u = j.get('jobUrl') or j.get('url') or j.get('link') or j.get('applyUrl') or ''
            if u and not u.startswith('http'): u = urllib.parse.urljoin('https://kariera.osge.com/', u)
            if not u and i: u = f'https://kariera.osge.com/job/{i}'
            if not (i or u): continue
            lok = j.get('location') or j.get('locations') or j.get('city') or 'Warszawa'
            if isinstance(lok, list): lok = ', '.join(str(x.get('city') if isinstance(x, dict) else x) for x in lok)
            if isinstance(lok, dict): lok = lok.get('city') or lok.get('name') or 'Warszawa'
            lista.append({'id': i or u, 'url': u, 'tytul': j.get('title') or j.get('jobTitle') or j.get('name') or '', 'miasto': str(lok).split(',')[0].strip(),
                          'lokalizacja': f'{lok}, Polska', 'data': str(j.get('releaseDate') or j.get('createdAt') or '')[:10]})
        if len(jobs) < 12 or len(lista) >= (d.get('jobsLength') or 0): break
        strona += 1
    if not lista:
        print('osge: brak otwartych ofert - źródło działa', flush=True); return 0, 0
    T = tresci_nowych('osge', lista, day, 60, out=out)
    zapisz(out, day, 'osge', {'pracodawca': 'ORLEN Synthos Green Energy (OSGE)', 'kraj': 'PL', 'filtr': None, 'sektor': 'bud'}, lista, T)
    return len(lista), len(T)

def f4e(out, day):
    """01.12.2026: Fusion for Energy (Barcelona) - lista z publicznej strony e-rekrutacji f4e-jobs.gestmax.eu (GET, HTML).
    Link = ogłoszenie na oficjalnej stronie F4E (#vacancy-f4e=<id>/1); treść = pola z listy (pełne ogłoszenie jest w PDF)."""
    lista = []
    for p in range(1, 6):
        s = BeautifulSoup(get(f'https://f4e-jobs.gestmax.eu/search/{p}-job-list').text, 'html.parser')
        items = s.select('.list-group-item')
        for it in items:
            h = it.select_one('h3'); tytul = re.sub(r'\(New window\)', '', h.get_text(' ', strip=True)).strip() if h else ''
            pola = {}
            for d in it.select('.listdiv-item'):
                l = d.select_one('.listdiv-label'); v = d.select_one('.listdiv-value')
                if l and v: pola[l.get_text(' ', strip=True).rstrip(' :').lower()] = v.get_text(' ', strip=True)
            a = it.select_one('a[href*="/apply/"]'); m = re.search(r'/apply/(\d+)', a['href']) if a else None
            if not (tytul and m): continue
            pdf = it.select_one('a[href$=".pdf"]')
            miejsce = pola.get('place of employment', 'Barcelona (Spain)')
            dl = re.match(r'(\d{2})/(\d{2})/(\d{4})', pola.get('closing date for applications', ''))
            tekst = '\n'.join([tytul] + [f'{k.capitalize()}: {v}' for k, v in pola.items() if v] +
                              ['Fusion for Energy (F4E) - EU Joint Undertaking for ITER and the Development of Fusion Energy.'] +
                              ([f'Vacancy notice: {urllib.parse.urljoin("https://f4e-jobs.gestmax.eu/", pdf["href"])}'] if pdf else []))
            lista.append({'id': m.group(1), 'url': f'https://fusionforenergy.europa.eu/vacancies/#vacancy-f4e={m.group(1)}/1', 'tytul': tytul,
                          'miasto': miejsce.split('(')[0].strip(), 'lokalizacja': re.sub(r'\s*\(\s*([^)]+)\)', r', \1', miejsce).strip(),
                          'wazne_do': f'{dl.group(3)}-{dl.group(2)}-{dl.group(1)}' if dl else None, '_tekst': tekst})
        if len(items) < 10: break
    if not lista:
        print('f4e: brak otwartych ogłoszeń - źródło działa', flush=True); return 0, 0
    T = {x['id']: {'h1': x['tytul'], 'tekst': x.pop('_tekst')} for x in lista}
    zapisz(out, day, 'f4e', {'pracodawca': 'Fusion for Energy (F4E)', 'kraj': 'ES', 'filtr': None, 'sektor': 'nau'}, lista, T)
    return len(lista), len(T)

def zuop(out, day):
    """01.12.2026: ZUOP (Otwock-Świerk, Różan) - ogłoszenia na gov.pl/web/zuop/pracuj-w-zuop (GET, HTML; lista kafelków „art-prev”).
    Strona o procesie rekrutacji to nie oferta. 0 ofert = brak naborów, nie błąd (ZUOP ogłasza też na pracuj.pl)."""
    baza = 'https://www.gov.pl/web/zuop/pracuj-w-zuop'
    s = BeautifulSoup(get(baza).text, 'html.parser'); lista = []; byly = set()
    for a in s.select('article .art-prev .title a[href]'):
        h = urllib.parse.urljoin(baza, a['href']); m = re.search(r'/web/zuop/([a-z0-9-]+)', h)
        if not m or 'proces-rekrutacji' in h or m.group(1) in byly: continue
        byly.add(m.group(1))
        lista.append({'id': m.group(1), 'url': h, 'tytul': a.get_text(' ', strip=True), 'miasto': 'Otwock-Świerk', 'lokalizacja': 'Otwock-Świerk, Polska'})
    if not lista:
        print('zuop: brak otwartych ofert - źródło działa', flush=True); return 0, 0
    T = tresci_nowych('zuop', lista, day, 60, sel='article', out=out)
    zapisz(out, day, 'zuop', {'pracodawca': 'Zakład Unieszkodliwiania Odpadów Promieniotwórczych (ZUOP)', 'kraj': 'PL', 'filtr': None, 'sektor': 'odp'}, lista, T)
    return len(lista), len(T)

def framatome_us(out, day):
    """01.12.2026: Framatome Inc. (USA, Kanada) - iCIMS careers-framatome.icims.com. Lista z widoku „in_iframe=1” (GET, HTML),
    stronicowanie pr=0,1,…; link publiczny bez parametrów, treść z widoku in_iframe."""
    baza = 'https://careers-framatome.icims.com'
    L = {}; pelna = False
    for p in range(0, 15):
        h = get(f'{baza}/jobs/search?pr={p}&in_iframe=1').text
        sp = BeautifulSoup(h, 'html.parser'); nowe = 0
        for a in sp.find_all('a', href=True):
            m = re.search(r'/jobs/(\d+)/([^/?]+)/job', a['href'])
            if not m: continue
            t = re.sub(r'\s+', ' ', a.get_text(' ', strip=True))
            t = re.sub(r'^Title\s*', '', t)
            if m.group(1) not in L: nowe += 1
            if m.group(1) not in L or len(t) > len(L[m.group(1)]['tytul']):
                L[m.group(1)] = {'id': m.group(1), 'url': f'{baza}/jobs/{m.group(1)}/{m.group(2)}/job', 'tytul': t}
        if not nowe: pelna = True; break
    PELNA['framatome_us'] = pelna
    lista = list(L.values())
    print(f'lista framatome_us: {len(lista)} ofert, pełna: {pelna}', flush=True)
    if not lista: raise RuntimeError('Framatome US: pusta lista')
    def pobierz(it):
        h1, t = tekst_strony(get(it['url'] + '?in_iframe=1').text, '.iCIMS_JobContent, #iCIMS_Content, .iCIMS_MainWrapper')
        m = re.search(r'Job Locations?\s*\n?\s*([A-Z]{2})-([A-Z]{2})-([^\n|]+)', t)
        if m: it['lokalizacja'] = f"{m.group(3).strip()}, {m.group(2)}, {m.group(1)}"; it['miasto'] = m.group(3).strip()
        return {'h1': h1, 'tekst': t}
    T = tresci_nowych('framatome_us', lista, day, 120, pobierz=pobierz, out=out)
    zapisz(out, day, 'framatome_us', {'pracodawca': 'Framatome', 'kraj': 'US', 'filtr': None, 'sektor': 'dos'}, lista, T)
    return len(lista), len(T)

def edf_rss(out, day):
    """01.12.2026: Grupa EDF (w tym Framatome, Edvance, DPN) - oficjalne kanały RSS systemu Talentsoft edf-recrute.talent-soft.com
    (strona „Flux RSS et autres flux”, offerRss.ashx; każdy kanał = 20 najnowszych ofert). Suma kanałów (wszystkie, specjalizacje,
    umowy, kraje, wykształcenie) daje coraz pełniejszy obraz z każdą nocą. Treść = opis z kanału; link = oferta na edf.fr.
    Bez JSON-API strony edf.fr (klucz strony; regulamin EDF zakazuje ekstrakcji bez zgody - decyzja 01.12.2026)."""
    import html as H, xml.etree.ElementTree as ET
    baza = 'https://edf-recrute.talent-soft.com'
    idx = BeautifulSoup(get(f'{baza}/offre-de-emploi/tous-les-flux-rss.aspx').text, 'html.parser')
    kanaly = []
    for a in idx.find_all('a', href=True):
        h = urllib.parse.urljoin(baza, a['href'].replace('&amp;', '&'))
        if 'offerRss.ashx' not in h: continue
        q = urllib.parse.parse_qs(urllib.parse.urlparse(h).query)
        klucze = {k for k in q if k != 'LCID'}
        if not klucze or klucze & {'Rss_Specialisation', 'Rss_Contract', 'Rss_JobCountry', 'Rss_DiplomaCode', 'Rss_CustomCodeTableItem'}:
            if h not in kanaly: kanaly.append(h)
    def _iso(d):
        try: return datetime.datetime.strptime(d.strip().replace(' Z', ''), '%a, %d %b %Y %H:%M:%S').date().isoformat()
        except Exception: return ''
    L = {}; bledy = 0; t0 = time.time()
    for h in kanaly:
        if time.time() - t0 > 420: print('edf_rss: limit czasu kanałów', flush=True); break
        time.sleep(0.8)
        try: root = ET.fromstring(get(h).content)
        except Exception as e:
            bledy += 1; print('edf_rss', h[-60:], str(e)[:100]); continue
        for it in root.iter('item'):
            link = (it.findtext('link') or '').strip(); tytul = (it.findtext('title') or '').strip()
            m = re.search(r'offre/detail/([\w-]+)', link) or re.match(r'([\w-]+-\d+) - ', tytul)
            if not m: continue
            i = m.group(1)
            if i in L: continue
            opis = BeautifulSoup(H.unescape(it.findtext('description') or ''), 'html.parser').get_text('\n')
            kat = [c.text or '' for c in it.findall('category')]
            miasto = kat[-1].strip().title() if kat else ''
            L[i] = {'id': i, 'url': link.split('?')[0], 'tytul': re.sub(r'^[\w-]+-\d+ - ', '', tytul), 'miasto': miasto,
                    'data': _iso(it.findtext('pubDate') or ''), '_tekst': re.sub(r'\s*\n\s*', '\n', opis).strip()[:30000]}
    print(f'edf_rss: kanałów {len(kanaly)}, błędów {bledy}, ofert w kanałach {len(L)}', flush=True)
    if not L: raise RuntimeError('EDF RSS: pusta lista')
    # 01.12.2026: aktualność ofert. Kanał RSS pokazuje tylko najnowsze, a EDF nie podaje terminu. Oferty z poprzednich nocy
    # trzymamy dalej i sprawdzamy, czy ogłoszenie wciąż istnieje na stronie Talentsoft (publiczna strona oferty; po wycofaniu
    # przekierowuje na stronę główną z komunikatem „n'existe pas ou plus”). Martwe wypadają z listy -> baza je zamyka.
    import glob as G, gzip as Z
    prev = {}; T = {}
    pliki = sorted(f for f in G.glob(os.path.join(os.path.dirname(out.rstrip('/')), '*', 'kp_sw_edf_rss_*.json.gz')) if os.path.dirname(f) != out.rstrip('/'))
    if pliki:
        try:
            d = json.load(Z.open(pliki[-1], 'rt', encoding='utf-8')); T = dict(d.get('tresci') or {})
            prev = {x['id']: x for x in d.get('lista') or []}
        except Exception as e: print('edf_rss: poprzednia lista', str(e)[:100])
    def zyje(i):
        r = S.get(f'{baza}/offre-de-emploi/emploi-x_{i.split("-")[-1]}.aspx', timeout=40, allow_redirects=True)
        if 'accueil.aspx' in r.url or re.search(r"n.existe pas ou plus", r.text): return False, ''
        if r.status_code != 200: return None, ''
        return True, BeautifulSoup(r.text, 'html.parser').get_text('\n')
    for x in L.values():
        x['sprawdzono'] = day
        t = x.pop('_tekst')
        if x['id'] not in T: T[x['id']] = {'h1': x['tytul'], 'tekst': t}
    stare = sorted((v for k, v in prev.items() if k not in L), key=lambda v: v.get('sprawdzono') or '')
    martwe = sprawdzone = 0; t1 = time.time()
    for v in stare:
        if time.time() - t1 < 360:
            time.sleep(0.8)
            try: ok, _ = zyje(v['id'])
            except Exception: ok = None
            if ok is False: martwe += 1; T.pop(v['id'], None); continue
            if ok: v['sprawdzono'] = day; sprawdzone += 1
        L[v['id']] = v
    lista = list(L.values()); T = {k: T[k] for k in L if k in T}
    print(f'edf_rss: z poprzednich nocy {len(stare)}, sprawdzone {sprawdzone}, wycofane {martwe}; razem {len(lista)}', flush=True)
    PELNA['edf_rss'] = True       # lista = wszystkie oferty uznane za aktualne; brakujące baza zamyka
    zapisz(out, day, 'edf_rss', {'pracodawca': 'Groupe EDF', 'kraj': 'FR', 'filtr': 'jadrowy', 'sektor': 'eks'}, lista, T)
    return len(lista), len(T)

# ---------------------------------------------------------------- pracodawcy z konfiguracji (11.11.2026): data/pracodawcy/podlaczone.json
# typ „linki”: strona listy (opcjonalnie {p} = numer strony) + wzorzec linku oferty; „workday”: publiczna wyszukiwarka JSON (POST, tylko odczyt);
# „smartrecruiters”: publiczne API; „sf”: SuccessFactors RMK; „przegladarka” (17.12.2026): strona ładowana skryptem, Playwright bez okna. filtr „jadrowy” = tylko oferty z treścią jądrową.
def _konfig():
    try: return json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'pracodawcy', 'podlaczone.json'), encoding='utf-8'))
    except Exception as e:
        print('podlaczone.json:', e); return []

def _wd_post(S, api, off):
    # 11.12.2026 (decyzja właściciela, wariant 2): przy HTTP 429 jedna grzeczna ponowna próba po czasie z nagłówka Retry-After (do 60 s);
    # bez zmiany nagłówków i adresów - jeśli Workday dalej odmawia, źródło kończy się błędem „odmowa” i czeka do następnej nocy
    for proba in (1, 2):
        r = S.post(api, json={'appliedFacets': {}, 'limit': 20, 'offset': off, 'searchText': ''}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=40)
        if r.status_code != 429: r.raise_for_status(); return r
        ra = r.headers.get('Retry-After', '')
        if proba == 2 or not ra.isdigit() or int(ra) > 60: raise RuntimeError(f'Workday HTTP 429 odmowa (Retry-After: {ra or "brak"})')
        time.sleep(int(ra) + 1)

def _workday(url):
    from siec import S
    m = re.match(r'(https://([^.]+)\.(wd\d+)\.myworkdayjobs\.com)/(?:[a-z]{2}-[A-Z]{2}/)?([^/?]+)', url)
    base, tenant, site = m.group(1), m.group(2), m.group(4)
    api = f'{base}/wday/cxs/{tenant}/{site}/jobs'; L = []; off = 0
    while off < 2000:
        time.sleep(1.2)
        r = _wd_post(S, api, off)
        d = r.json(); jp = d.get('jobPostings') or []
        for j in jp:
            L.append({'id': j.get('externalPath'), 'url': f'{base}/en-US/{site}' + j.get('externalPath', ''), 'tytul': j.get('title', ''), 'lokalizacja': j.get('locationsText', ''), 'data': j.get('postedOn', '')})
        off += 20
        if off == 20: total = d.get('total') or 0   # 11.12.2026: Workday podaje total tylko w pierwszej odpowiedzi
        if not jp or off >= total: break
    stop = []
    def tresc(it):
        # 11.12.2026: przy odmowie (429 / nie-JSON) przestajemy pytać o treści tej nocy - reszta w kolejnych nocach
        if stop: raise RuntimeError('Workday: treści wstrzymane po odmowie')
        time.sleep(3)
        r = S.get(f'{base}/wday/cxs/{tenant}/{site}' + it['id'], headers={'Accept': 'application/json'}, timeout=40)
        if r.status_code == 429 or 'json' not in r.headers.get('Content-Type', ''): stop.append(1); raise RuntimeError(f'Workday treść: HTTP {r.status_code}')
        j = r.json().get('jobPostingInfo') or {}
        return {'html': j.get('jobDescription', ''), 'meta': {'jobLocation': j.get('location', ''), 'datePosted': j.get('startDate', '')}}
    return L, tresc, True

def _smartr(firma):
    L = []; off = 0
    while off < 2000:
        d = get(f'https://api.smartrecruiters.com/v1/companies/{firma}/postings?limit=100&offset={off}').json()
        for j in d.get('content') or []:
            loc = j.get('location') or {}
            L.append({'id': j['id'], 'url': f"https://jobs.smartrecruiters.com/{firma}/{j['id']}", 'tytul': j.get('name', ''),
                      'lokalizacja': ', '.join(x for x in (loc.get('city'), (loc.get('country') or '').upper()) if x), 'data': (j.get('releasedDate') or '')[:10]})
        off += 100
        if off >= (d.get('totalFound') or 0): break
    def tresc(it):
        j = get(f"https://api.smartrecruiters.com/v1/companies/{firma}/postings/{it['id']}").json()
        sec = (j.get('jobAd') or {}).get('sections') or {}
        return {'html': ' '.join((sec.get(k) or {}).get('text', '') for k in ('companyDescription', 'jobDescription', 'qualifications', 'additionalInformation'))}
    return L, tresc, True

def _greenhouse(board):
    # 10.12.2026: publiczne API Greenhouse Job Board (boards-api.greenhouse.io) - lista z treścią w jednym zapytaniu, tylko odczyt
    d = get(f'https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true').json()
    L, H = [], {}
    for j in d.get('jobs') or []:
        i = str(j['id']); H[i] = _html.unescape(j.get('content') or '')
        L.append({'id': i, 'url': j.get('absolute_url') or f'https://job-boards.greenhouse.io/{board}/jobs/{i}', 'tytul': j.get('title', ''),
                  'lokalizacja': (j.get('location') or {}).get('name', ''), 'data': (j.get('updated_at') or '')[:10]})
    return L, (lambda it: {'html': H.get(it['id'], '')}), True

def _lever(firma):
    # 10.12.2026: publiczne API Lever (api.lever.co/v0/postings) - lista z treścią, tylko odczyt
    L, H = [], {}
    for j in get(f'https://api.lever.co/v0/postings/{firma}?mode=json').json():
        i = j['id']; c = j.get('categories') or {}
        H[i] = (j.get('description') or '') + ' '.join(f"<h3>{x.get('text','')}</h3>{x.get('content','')}" for x in j.get('lists') or []) + (j.get('additional') or '')
        L.append({'id': i, 'url': j.get('hostedUrl') or f'https://jobs.lever.co/{firma}/{i}', 'tytul': j.get('text', ''),
                  'lokalizacja': c.get('location', ''), 'data': time.strftime('%Y-%m-%d', time.gmtime((j.get('createdAt') or 0) / 1000))})
    return L, (lambda it: {'html': H.get(it['id'], '')}), True

def _erecruiter(cfg):
    # 11.12.2026: widżet eRecruiter na stronie kariery pracodawcy - to samo zapytanie co przeglądarka (GetHtml.ashx, JSONP z tabelą ofert);
    # link do ogłoszenia: skk.erecruiter.pl/Offer.aspx (strona publiczna), treść z niej
    import json as _json
    from bs4 import BeautifulSoup as _BS
    t = get(f'https://skk.erecruiter.pl//GetHtml.ashx?cfg={cfg}&filters=all&grid=all&jsoncallback=skk&_={int(time.time()*1000)}').text
    m = re.search(r'^[^(]*\((.*)\)\s*;?\s*$', t, re.S)
    w = m.group(1) if m else t
    try:
        v = _json.loads(w)
        def _s(x): return x if isinstance(x, str) else ' '.join(_s(y) for y in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []))
        w = _s(v)
    except Exception:
        w = w.replace('\\"', '"')
    L = []
    for tr in _BS(w, 'html.parser').select('tr[offerid]'):
        td = tr.find_all('td'); oid = tr['offerid']
        if not td: continue
        L.append({'id': oid, 'url': f'https://skk.erecruiter.pl/Offer.aspx?oid={oid}&cfg={cfg}', 'tytul': td[0].get_text(' ', strip=True),
                  'lokalizacja': td[-1].get_text(' ', strip=True) if len(td) > 1 else ''})
    return L, None, True

def _przegladarka(c):
    """17.12.2026 (decyzja właściciela): strony kariery ładowane skryptem (np. AtkinsRéalis - lista i oferty z API z tokenem)
    - zwykłe otwarcie stron w przeglądarce bez okna (Playwright + Chromium), tylko odczyt, przerwy 2 s; bez formularzy i logowania.
    url z {p} = numer strony listy; wzorzec / id jak w typie „linki”; treść = tekst wyrenderowanej strony oferty."""
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start(); br = pw.chromium.launch()
    pg = br.new_page(locale='en-US', viewport={'width': 1366, 'height': 900})
    def zamknij():
        try: br.close(); pw.stop()
        except Exception: pass
    def linki_strony():
        L = {}
        for h in pg.eval_on_selector_all('a[href]', 'els => els.map(e => e.href)'):
            if not re.search(c['wzorzec'], h): continue
            m = re.search(c.get('id', r'(.+)'), h); i = m.group(1) if m else h
            L.setdefault(i, {'id': i, 'url': h.split('?')[0], 'tytul': re.sub(r'[-_]+', ' ', h.split('?')[0].rstrip('/').rsplit('/', 1)[-1].replace(m.group(0) if m else '\x00', '')).strip().capitalize()})
        return L
    W = {}; pelna = False; t0 = time.time(); n = 0; puste = 0
    try:
        for n in range(c.get('strony', 1)):
            if time.time() - t0 > c.get('limit_listy', 300) or time.time() - START > 3000: print('lista: limit czasu', c['klucz']); break
            pg.goto(c['url'].format(p=n + 1), wait_until='domcontentloaded', timeout=60000)
            L = {}; pop = None; stab = 0
            for _ in range(25):   # do 25 s na wyrenderowanie listy przez skrypt strony; czekamy, aż zestaw linków się ustabilizuje (3 s bez zmian)
                pg.wait_for_timeout(1000); L = linki_strony()
                stab = stab + 1 if L and set(L) == pop else 0; pop = set(L)
                if stab >= 3: break
            nowe = [k for k in L if k not in W]
            for k in nowe: W[k] = L[k]
            if not nowe:
                puste += 1
                if puste >= 2 or not L: pelna = True; break   # 17.12.2026: jedna strona bez nowych to jeszcze nie koniec listy
            else: puste = 0
            if n + 1 == c.get('strony', 1) and c.get('pelna_po_limicie'): pelna = True   # wyszukiwanie wg trafności: dalsze strony bez ofert jądrowych
            time.sleep(2)
    except Exception:
        if not W: zamknij(); raise
        print('lista', c['klucz'], 'przerwana na stronie', n + 1, flush=True)
    print(f"lista pr_{c['klucz']} (przeglądarka): {len(W)} ofert, stron {n + 1}, {round(time.time() - t0)} s, pełna: {pelna}", flush=True)
    def tresc(it):
        time.sleep(2)
        pg.goto(it['url'], wait_until='domcontentloaded', timeout=60000)
        for _ in range(20):
            pg.wait_for_timeout(1000)
            h1, t = tekst_strony(pg.content(), c.get('sel'))
            if len(t) > 800 and '{{' not in t[:3000]: break
        if '{{' in t[:3000]: raise RuntimeError('strona oferty niewyrenderowana')
        return {'h1': h1, 'tekst': t}
    return list(W.values()), tresc, pelna, zamknij

def _reczny_import(c):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kod'))
    import reczne
    return reczne.wczytaj(c['klucz'])

def _z_importem(c, pob):
    """23.12.2026: lista z API Workday działa, ale treści odmówione (429) - treść z importu z Chrome, jeśli jest."""
    H = []
    def f(it):
        try: return pob(it)
        except RuntimeError as e:
            if 'Workday' not in str(e): raise
            if not H: H.append({o['id']: o.get('html', '') for o in ((_reczny_import(c) or {}).get('oferty') or [])})
            if H[0].get(it['id']): return {'html': H[0][it['id']]}
            raise
    return f

def _www_mapa(c, zr):
    """23.12.2026: oferty z mapy strony (sitemap) własnej strony kariery, gdy API Workday odmawia runnerowi.
    c['www_mapa'] = indeks map, c['www_wzor'] = wzorzec adresu oferty z grupą numeru (np. /job/(R\\d+)$).
    Id oferty znanej już z Workday (kończy się _<numer>) zostaje bez zmian; nowe oferty: id = numer."""
    r = get(c['www_mapa']); mapy = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', r.text)
    mapy = [u for u in mapy if u.endswith('.xml') and re.search(c.get('www_mapa_jezyk', r'-en\.xml$'), u)] or [c['www_mapa']]
    zn = znane(zr); po_numerze = {}
    for k in zn:
        m = re.search(r'_([A-Z]*\d+)(?:-\d+)?$', k)
        if m: po_numerze[m.group(1)] = k
    L = {}
    for mp in mapy:
        time.sleep(2); x = get(mp).text
        for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', x):
            m = re.search(c['www_wzor'], u)
            if not m: continue
            nr = m.group(1); slug = u.rstrip('/').split('/')[-3] if u.count('/') >= 5 else ''
            L[nr] = {'id': po_numerze.get(nr, nr), 'url': u, 'tytul': re.sub(r'[-_]+', ' ', urllib.parse.unquote(slug)).strip().capitalize(), 'lokalizacja': '', 'data': ''}
    if len(L) < 10: raise RuntimeError(f'mapa strony: tylko {len(L)} ofert')
    try: P = {o['id']: o for o in ((_reczny_import(c) or {}).get('oferty') or [])}   # tytuł i lokalizacja z ostatniego importu z Chrome
    except Exception: P = {}
    for it in L.values():
        if it['id'] in P: it.update({k: P[it['id']].get(k) or it[k] for k in ('tytul', 'lokalizacja', 'data')})
    def tresc(it):
        time.sleep(2)
        html = get(it['url']).text
        h1, t = tekst_strony(html, c.get('sel'))
        if h1: it['tytul'] = h1
        if not it.get('lokalizacja'):
            lok = [x for x in (re.search(r'"addressLocality"\s*:\s*"([^"]+)"', html), re.search(r'"addressCountry"\s*:\s*(?:\{[^}]*?"name"\s*:\s*)?"([^"]+)"', html)) if x]
            if lok: it['lokalizacja'] = ', '.join(x.group(1) for x in lok)
        return {'h1': h1, 'tekst': t}
    return list(L.values()), tresc, True

def _z_konfiguracji(c):
    def f(out, day):
        zr = 'pr_' + c['klucz']
        if c['typ'] == 'workday':
            try:
                lista, pob, pelna = _workday(c['url'])
                pob = _z_importem(c, pob)
            except RuntimeError as e:
                if '429 odmowa' in str(e) and c.get('www_mapa'):
                    # 23.12.2026 (właściciel: „чтобы мой компьютер вообще не нужен был”): własna strona kariery pracodawcy
                    # (robots.txt zezwala), id ofert znanych z Workday zachowane - bez duplikatów i bez ponownego pobierania treści
                    try:
                        lista, pob, pelna = _www_mapa(c, zr)
                        print(f"{zr}: Workday 429 - strona kariery {c['www_mapa']}, ofert {len(lista)}", flush=True)
                    except Exception as e3:
                        print(zr, 'strona kariery:', str(e3)[:150], flush=True); lista = None
                    if lista: e = None
                if e is None: pass
                else:
                # 11.12.2026: Workday odmawia runnerowi - ręczny import z przeglądarki właściciela (kod/reczne.py), jeśli świeży
                    if '429 odmowa' not in str(e): raise e
                    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kod'))
                    import reczne
                    imp = reczne.wczytaj(c['klucz'])
                    try: reczne.do_zebrania(c, imp)
                    except Exception as e2: print(zr, 'do_zebrania:', str(e2)[:150], flush=True)
                    if not imp: raise e
                    H = {o['id']: o.get('html', '') for o in imp['oferty']}
                    lista = [{k: o.get(k, '') for k in ('id', 'url', 'tytul', 'lokalizacja', 'data')} for o in imp['oferty']]
                    pob, pelna = (lambda it: {'html': H.get(it['id'], '')}), True
                    print(f"{zr}: Workday 429 - ręczny import z {imp.get('data', '?')}, ofert {len(lista)}", flush=True)
        elif c['typ'] == 'przegladarka': lista, pob, pelna, zamknij = _przegladarka(c)
        elif c['typ'] == 'smartrecruiters': lista, pob, pelna = _smartr(c['firma'])
        elif c['typ'] == 'greenhouse': lista, pob, pelna = _greenhouse(c['firma'])
        elif c['typ'] == 'lever': lista, pob, pelna = _lever(c['firma'])
        elif c['typ'] == 'erecruiter': lista, pob, pelna = _erecruiter(c['cfg'])
        elif c['typ'] == 'sf':
            return _sf(out, day, zr, c['url'], c.get('zapytanie', 'q=&locationsearch='), c['pracodawca'], c.get('limit_s', 40), kraj=c['kraj'], filtr=c.get('filtr'))
        else:
            lista = stronicuj(c['url'], c['wzorzec'], c.get('id', r'(.+)'), c.get('strony', 1), start=c.get('start', 1), krok=c.get('krok', 1), zrodlo=zr)
            pob, pelna = None, PELNA.get(zr, True)
        if not lista:
            if c['typ'] == 'przegladarka': zamknij()
            raise RuntimeError(f"{c['pracodawca']}: pusta lista")
        PELNA[zr] = pelna
        try: T = tresci_nowych(zr, lista, day, c.get('limit_s', 40), sel=c.get('sel'), pobierz=pob, out=out)
        finally:
            if c['typ'] == 'przegladarka': zamknij()
        zapisz(out, day, zr, {'pracodawca': c['pracodawca'], 'kraj': c['kraj'], 'filtr': c.get('filtr'), 'sektor': c.get('sektor')}, lista, T)
        return len(lista), len(T)
    return f

KOLEKTORY = {'kprm': kprm, 'clor': clor, 'hpc': hpc, 'szc': szc, 'edfuk': edfuk, 'orano': orano, 'cea': cea, 'kznpp': kznpp, 'snn': snn,
             'cez': cez, 'vattenfall': vattenfall, 'iter': iter_, 'fortum': fortum, 'opg': opg, 'iaea': iaea, 'osge': osge, 'f4e': f4e, 'zuop': zuop, 'framatome_us': framatome_us, 'edf_rss': edf_rss}
for _c in _konfig():
    if _c.get('aktywny', True): KOLEKTORY['pr_' + _c['klucz']] = _z_konfiguracji(_c)
