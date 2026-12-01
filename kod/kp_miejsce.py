# keura.eu/praca - porządkowanie pola „miejsce” (01.12.2026)
import json, re
PUSTE = {'', 'other', 'others', 'multiple', 'multiple locations', 'various', 'unspecified', 'remote', 'n/a', 'na', 'tbd'}
POPRAWKI = {'hpc main site': 'Hinkley Point C', 'sth solna': 'Solna'}
PL_NAZWY = {'krakow': 'Kraków', 'cracow': 'Kraków', 'warsaw': 'Warszawa', 'gdansk': 'Gdańsk', 'lodz': 'Łódź', 'poznan': 'Poznań',
            'wroclaw': 'Wrocław', 'swierk': 'Otwock-Świerk', 'rozan': 'Różan', 'wloclawek': 'Włocławek', 'choczewo': 'Lubiatowo-Kopalino'}
MALE = {'de', 'del', 'la', 'las', 'los', 'le', 'les', 'du', 'des', 'di', 'da', 'y', 'et', 'sur', 'en', 'am', 'an', 'der', 'van', 'von'}

def _zly(x):
    return x.lower() in PUSTE or bool(re.fullmatch(r'[A-Z]{2,3}', x))

def _wielkie(x):
    if not (x.isupper() and len(x) > 3):
        return x
    s = [w.capitalize() if i == 0 or w.lower() not in MALE else w.lower() for i, w in enumerate(x.lower().split(' '))]
    return ' '.join('-'.join(p.capitalize() for p in w.split('-')) if '-' in w else w for w in s)

def miejsce(city, locs, projekt, kraj):
    """Miasto dla strony: bez „OTHER” i kodów krajów, polskie nazwy polskich miast, bez WIELKICH LITER.
    Gdy pracodawca nie podał miasta: pierwsze miasto z listy lokalizacji oferty, potem projekt (np. „Cernavodă”), inaczej puste."""
    c = (city or '').strip()
    if _zly(c):
        c = ''
    if not c and locs:
        try:
            L = json.loads(locs) if isinstance(locs, str) else locs
        except Exception:
            L = re.split(r'[;|]', str(locs))
        for x in (L if isinstance(L, list) else [L]):
            x = (x.get('city') or x.get('name') or '') if isinstance(x, dict) else str(x)
            x = x.split(',')[0].strip()
            if x and not _zly(x):
                c = x
                break
    if not c and projekt:
        c = projekt
    c = POPRAWKI.get(c.lower(), c)
    if kraj == 'PL':
        c = PL_NAZWY.get(c.lower(), c)
    return _wielkie(c)

if __name__ == '__main__':
    T = [('OTHER', '', '', 'US', ''), ('HPC Main Site', '', '', 'GB', 'Hinkley Point C'), ('SAN SEBASTIAN DE LOS REYES', '', '', 'ES', 'San Sebastian de los Reyes'),
         ('GB', '', 'Sellafield', 'GB', 'Sellafield'), ('Sth Solna', '', '', 'SE', 'Solna'), ('BILBAO', '', '', 'ES', 'Bilbao'), ('Krakow', '', '', 'PL', 'Kraków'),
         ('Warsaw', '', '', 'PL', 'Warszawa'), ('Gdansk', '', '', 'PL', 'Gdańsk'), ('', '["Pierrelatte, France"]', '', 'FR', 'Pierrelatte'), ('', '', 'Cernavodă', 'RO', 'Cernavodă'),
         ('', '', '', 'FR', ''), ('Other', '[{"city":"Cranberry Township"}]', '', 'US', 'Cranberry Township'), ('Otwock-Świerk', '', '', 'PL', 'Otwock-Świerk')]
    bad = [(t, miejsce(*t[:4])) for t in T if miejsce(*t[:4]) != t[4]]
    print('ok' if not bad else bad)
