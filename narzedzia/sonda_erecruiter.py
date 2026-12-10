# 10.12.2026: polscy pracodawcy na eRecruiter (widżet skk.erecruiter.pl) - identyfikator konfiguracji (cfg) ze strony kariery
# i liczba ofert na publicznej liście Offers.aspx. Tylko GET, tylko liczby i tytuły (bez treści ofert).
import re, json, time, requests, sys
sys.path.insert(0, 'narzedzia')
from sonda_swiat import UA
STRONY = {'udt': 'https://www.udt.gov.pl/kariera', 'pxm': 'https://www.pxinfrastruktura.pl/kariera', 'budimex': 'https://budimex.pl/kariera/oferty-pracy/',
          'tfk': 'https://www.tele-fonika.com/kariera/aktualne-oferty', 'doraco': 'https://www.doraco.pl/pl/kariera/oferty-pracy', 'famak': 'https://famak.pl/kariera/',
          'mostostal_waw': 'https://www.mostostal.waw.pl/kariera/oferty-pracy', 'polimex': 'https://www.polimex-mostostal.pl/kariera'}
S = requests.Session(); S.headers.update(UA); wyn = {}
for k, u in STRONY.items():
    o = {'url': u}
    try:
        r = S.get(u, timeout=30); o['status'] = r.status_code
        h = r.text
        o['cfg'] = sorted(set(re.findall(r'cfg=([0-9a-f]{32})', h)))
        o['skrypty'] = sorted(set(re.findall(r'https?://[a-z]+\.erecruiter\.pl/[^"\'\s<>]{0,120}', h)))[:8]
        for c in o['cfg'][:3]:
            time.sleep(2)
            for wz in ('https://skk.erecruiter.pl/Code.ashx?cfg=' + c,):
                try:
                    x = S.get(wz, timeout=30); oid = sorted(set(re.findall(r'oid=(\d+)', x.text)))
                    tyt = [re.sub(r'<[^>]+>|\s+', ' ', t).strip()[:70] for t in re.findall(r'<a[^>]+Offer\.aspx\?oid=\d+[^>]*>(.*?)</a>', x.text, re.S)][:8]
                    o.setdefault('listy', []).append({'u': wz, 'status': x.status_code, 'ofert': len(oid), 'tytuly': tyt, 'bajty': len(x.text), 'adresy': sorted(set(re.findall(r'https?://[a-z.]*erecruiter\.pl/[A-Za-z0-9_./-]{0,60}', x.text)))[:12], 'poczatek': x.text[:300]})
                except Exception as e: o.setdefault('listy', []).append({'u': wz, 'err': str(e)[:100]})
    except Exception as e: o['err'] = str(e)[:120]
    wyn[k] = o; print(k, json.dumps(o, ensure_ascii=False)[:600], flush=True); time.sleep(2)
try:
    t = S.get('https://skk.erecruiter.pl/tools.js', timeout=30).text
    wyn['_tools'] = {'bajty': len(t), 'ashx': sorted(set(re.findall(r'[A-Za-z_/]+\.ashx[^"\'\s]{0,80}', t))), 'aspx': sorted(set(re.findall(r'[A-Za-z_/]+\.aspx[^"\'\s]{0,80}', t)))}
    print(wyn['_tools'])
except Exception as e: print('tools', e)
json.dump(wyn, open('data/log/sonda/sonda_erecruiter.json', 'w'), ensure_ascii=False, indent=1)
