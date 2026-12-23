# 11.12.2026 (decyzja właściciela, wariant 1): ręczny import ofert Workday zebranych w przeglądarce właściciela (Chrome),
# gdy Workday odmawia runnerowi GitHub (HTTP 429). Plik importu w repo publicznym tylko zaszyfrowany:
# klucz publiczny X25519 jawnie (data/reczne/klucz_publiczny.txt), prywatny zaszyfrowany sekretem RAW_KEY (raw/_klucze/reczne.bin.enc).
# Format pliku data/reczne/<klucz>-<RRRRMMDD>.json.zas: eph_pub(32) + nonce(12) + AES-GCM(JSON).
# Użycie: python3 kod/reczne.py klucz            (jednorazowo, w akcji z RAW_KEY)
#         python3 kod/reczne.py zaszyfruj plik.json klucz_zrodla   (lokalnie, tylko klucz publiczny; od 23.12.2026 gzip przed szyfrowaniem)
import os, sys, json, glob, base64, datetime, gzip
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization as ser

KAT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'reczne')
PRYW = os.path.join(os.path.dirname(KAT), '..', 'raw', '_klucze', 'reczne.bin')
PUB = os.path.join(KAT, 'klucz_publiczny.txt')

def _kdf(wsp, eph, pub):
    return HKDF(hashes.SHA256(), 32, salt=eph + pub, info=b'keura-reczne-v1').derive(wsp)

def zaszyfruj(dane, klucz_pub):
    e = X25519PrivateKey.generate(); ep = e.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)
    k = _kdf(e.exchange(X25519PublicKey.from_public_bytes(klucz_pub)), ep, klucz_pub); n = os.urandom(12)
    return ep + n + AESGCM(k).encrypt(n, dane, b'keura-reczne')

def odszyfruj(b, pryw):
    p = X25519PrivateKey.from_private_bytes(pryw); pub = p.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)
    k = _kdf(p.exchange(X25519PublicKey.from_public_bytes(b[:32])), b[:32], pub)
    return AESGCM(k).decrypt(b[32:44], b[44:], b'keura-reczne')

def _jawne(b):
    """23.12.2026: od tej daty JSON przed szyfrowaniem jest kompresowany gzip; starsze pliki bez kompresji."""
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b

def wczytaj(klucz_zrodla, max_dni=14):
    """Najnowszy import dla źródła, nie starszy niż max_dni; None gdy brak.
    23.12.2026 (decyzja właściciela): max_dni 8 -> 14; import dzienny może być przyrostowy (pole "przyrost": 1) -
    lista pełna, treści tylko ofert, których robot nie znał (data/cache/znane_pr_<klucz>.json). Treści brakujące
    w najnowszym pliku uzupełniane z wcześniejszych importów (do max_dni wstecz)."""
    if not os.path.exists(PRYW): return None
    pl = sorted(glob.glob(os.path.join(KAT, f'{klucz_zrodla}-????????.json.zas')))
    if not pl: return None
    dz = lambda f: datetime.datetime.strptime(f[-17:-9], '%Y%m%d').date()
    if (datetime.date.today() - dz(pl[-1])).days > max_dni: return None
    pryw = open(PRYW, 'rb').read()
    imp = json.loads(_jawne(odszyfruj(open(pl[-1], 'rb').read(), pryw)))
    brak = {o['id'] for o in imp['oferty'] if not o.get('html')}
    for f in reversed(pl[:-1]):
        if not brak or (datetime.date.today() - dz(f)).days > max_dni: break
        try: st = json.loads(_jawne(odszyfruj(open(f, 'rb').read(), pryw)))
        except Exception: continue
        H = {o['id']: o for o in st.get('oferty', []) if o.get('html') and o['id'] in brak}
        for o in imp['oferty']:
            if o['id'] in H: o['html'] = H[o['id']]['html']; o['lokalizacja'] = o.get('lokalizacja') or H[o['id']].get('lokalizacja', ''); brak.discard(o['id'])
    return imp

def do_zebrania(c, imp):
    """23.12.2026: robot zapisuje data/reczne/do_zebrania.json - źródła Workday, które odmawiają runnerowi (429)
    i czekają na import z przeglądarki; zadanie importu czyta ten plik zamiast tekstu logu."""
    p = os.path.join(KAT, 'do_zebrania.json')
    try: D = json.load(open(p))
    except Exception: D = {}
    pl = sorted(glob.glob(os.path.join(KAT, f"{c['klucz']}-????????.json.zas")))
    D[c['klucz']] = {'pracodawca': c['pracodawca'], 'url': c['url'], 'odmowa': f'{datetime.date.today()}',
                     'ostatni_import': f"{pl[-1][-17:-13]}-{pl[-1][-13:-11]}-{pl[-1][-11:-9]}" if pl else None,
                     'import_uzyty': bool(imp), 'ofert': len(imp['oferty']) if imp else 0}
    json.dump(D, open(p, 'w'), ensure_ascii=False, indent=1, sort_keys=True)

if __name__ == '__main__':
    if sys.argv[1] == 'klucz':
        if os.path.exists(PRYW + '.enc') or os.path.exists(PUB): sys.exit('klucz już istnieje')
        p = X25519PrivateKey.generate(); os.makedirs(os.path.dirname(PRYW), exist_ok=True); os.makedirs(KAT, exist_ok=True)
        open(PRYW, 'wb').write(p.private_bytes(ser.Encoding.Raw, ser.PrivateFormat.Raw, ser.NoEncryption()))
        open(PUB, 'w').write(base64.b64encode(p.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)).decode() + '\n')
        print('klucz wygenerowany')
    elif sys.argv[1] == 'zaszyfruj':
        src, kl = sys.argv[2], sys.argv[3]
        dane = open(src, 'rb').read(); json.loads(dane); dane = gzip.compress(dane, 9)
        wyj = os.path.join(KAT, f'{kl}-{datetime.date.today():%Y%m%d}.json.zas')
        open(wyj, 'wb').write(zaszyfruj(dane, base64.b64decode(open(PUB).read().strip()))); print(wyj)
