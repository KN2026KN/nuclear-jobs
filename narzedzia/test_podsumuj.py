# 10.12.2026: podsumowanie testu zbierania bez treści ofert (repo publiczne): liczby ofert i treści na plik
import json, glob, sys, collections
for f in sorted(glob.glob(sys.argv[1] + '/kp_*.json')):
    d = json.load(open(f)); L = d.get('lista') or []
    kr = collections.Counter((x.get('lokalizacja') or '')[:25] for x in L).most_common(4)
    print('PLIK', f.split('/')[-1], 'lista', len(L), 'tresci', len(d.get('tresci') or {}), 'miejsca', kr)
