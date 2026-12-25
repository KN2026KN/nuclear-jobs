# 25.12.2026 (ZM-2026-068, zgoda właściciela): oferty, które w treści podają ISO 19443, ASME NQA-1 albo ISO 9001 - sygnał dla rejestru ISO 19443 w panelu keura.eu.
# Bez pobierania stron: czyta bazę z nocnego przebiegu. Wynik: prywatna strona WP „kp-oferty-normy” (jak kp-statystyki-dane); wtyczka kcs przypisuje oferty do firm.
# ISO 9001 liczymy tylko przy stanowiskach jakości, audytu, dostawców i BHP (w innych ofertach to zwykle opis firmy). Bez Rosji i Białorusi, bez danych osób.
# Użycie: python3 kod/oferty_normy.py <baza.sqlite> <dzień> <wynik.json> [publikuj]
import html, json, os, re, sqlite3, sys
NORMY = [('ISO 19443', re.compile(r'\b(?:ISO|EN|PN)?[\s/-]{0,3}19443\b')), ('ASME NQA-1', re.compile(r'\bNQA[\s‑–-]{0,2}1\b', re.I)), ('ISO 9001', re.compile(r'\bISO[\s:/-]{0,2}9001\b', re.I))]
JAK = re.compile(r'qualit|jako[sś]ci|kvalit|calidad|\bQA\b|\bQC\b|\bQ?HSE\b|\bQSE\b|\bBHP\b|audit|suppl|dostawc|fournisseur|proveedor|lieferant|procurement|zakup|s[uû]ret[eé]|inspec|inspek|compliance', re.I)
KONTAKT = re.compile(r'\S+@\S+|\+?\d[\d\s().-]{7,}\d')
NAZWY = {'bechtel': 'Bechtel', 'westinghouse': 'Westinghouse Electric Company', 'pej': 'Polskie Elektrownie Jądrowe (PEJ)', 'ncbj': 'Narodowe Centrum Badań Jądrowych (NCBJ)'}

def zbierz(db):
    o = []
    for firm, url, title, emp, txt in db.execute('''SELECT j.firm, j.url, j.title, v.employer, v.text FROM jobs j
        JOIN versions v ON v.id=(SELECT id FROM versions WHERE job_key=j.job_key ORDER BY seen DESC, id DESC LIMIT 1) WHERE j.status='open' '''):
        e = json.loads(emp or '{}')
        if e.get('kraj') in ('RU', 'BY') or not (url or '').startswith('http'): continue
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', txt or ''))); n = []; fr = ''
        for nazwa, rx in NORMY:
            m = rx.search(t) or rx.search(title or '')
            if not m or (nazwa == 'ISO 9001' and not JAK.search(title or '')): continue
            n.append(nazwa)
            if not fr and rx.search(t): fr = KONTAKT.sub('', t[max(0, m.start() - 130):m.end() + 130]).strip()
        if n: o.append({'e': NAZWY.get(firm) or e.get('name') or firm, 'k': e.get('kraj') or 'PL', 't': (title or '').strip()[:180], 'u': url, 'n': n, 'f': fr})
    w = {}
    for x in o: w.setdefault((x['e'], x['t'].lower(), tuple(x['n'])), x)   # ta sama oferta w kilku miastach: raz
    return sorted(w.values(), key=lambda x: (x['e'], x['t']))

def publikuj(d):
    import requests
    U, P = os.environ['WP_USER'], os.environ['WP_APP_PASSWORD']; UA = {'User-Agent': 'keura-robot/1.0 (+https://keura.eu)'}; API = 'https://keura.eu/wp-json/wp/v2/pages'; SLUG = 'kp-oferty-normy'
    j = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('&', '\\u0026')
    tresc = '<!-- wp:html --><script type="application/json" id="kp-normy">' + j + '</script><!-- /wp:html -->'
    r = requests.get(API, params={'slug': SLUG, 'status': 'private,draft,publish', 'context': 'edit', '_fields': 'id,status'}, auth=(U, P), headers=UA, timeout=60); r.raise_for_status(); s = r.json()
    w = requests.post(API + (f"/{s[0]['id']}" if s else ''), json={'title': 'KP oferty z normami - dane', 'slug': SLUG, 'status': 'private', 'content': tresc}, auth=(U, P), headers=UA, timeout=120); w.raise_for_status()
    print('oferty z normami: strona', w.json().get('id'), w.json().get('status'))

if __name__ == '__main__':
    o = zbierz(sqlite3.connect(sys.argv[1])); d = {'stan': sys.argv[2], 'oferty': o}
    json.dump(d, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    il = {n: sum(n in x['n'] for x in o) for n, _ in NORMY}; print('oferty z normami:', len(o), il, 'pracodawców', len({x['e'] for x in o}))
    if len(sys.argv) > 4 and sys.argv[4] == 'publikuj': publikuj(d)
