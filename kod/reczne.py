# 11.12.2026 (decyzja właściciela, wariant 1): ręczny import ofert Workday zebranych w przeglądarce właściciela (Chrome),
# gdy Workday odmawia runnerowi GitHub (HTTP 429). Plik importu w repo publicznym tylko zaszyfrowany:
# klucz publiczny X25519 jawnie (data/reczne/klucz_publiczny.txt), prywatny zaszyfrowany sekretem RAW_KEY (raw/_klucze/reczne.bin.enc).
# Format pliku data/reczne/<klucz>-<RRRRMMDD>.json.zas: eph_pub(32) + nonce(12) + AES-GCM(JSON).
# Użycie: python3 kod/reczne.py klucz            (jednorazowo, w akcji z RAW_KEY)
#         python3 kod/reczne.py zaszyfruj plik.json klucz_zrodla   (lokalnie, tylko klucz publiczny)
import os, sys, json, glob, base64, datetime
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

def wczytaj(klucz_zrodla, max_dni=8):
    """Najnowszy import dla źródła, nie starszy niż max_dni; None gdy brak."""
    if not os.path.exists(PRYW): return None
    pl = sorted(glob.glob(os.path.join(KAT, f'{klucz_zrodla}-????????.json.zas')))
    if not pl: return None
    d = datetime.datetime.strptime(pl[-1][-17:-9], '%Y%m%d').date()
    if (datetime.date.today() - d).days > max_dni: return None
    return json.loads(odszyfruj(open(pl[-1], 'rb').read(), open(PRYW, 'rb').read()))

if __name__ == '__main__':
    if sys.argv[1] == 'klucz':
        if os.path.exists(PRYW + '.enc') or os.path.exists(PUB): sys.exit('klucz już istnieje')
        p = X25519PrivateKey.generate(); os.makedirs(os.path.dirname(PRYW), exist_ok=True); os.makedirs(KAT, exist_ok=True)
        open(PRYW, 'wb').write(p.private_bytes(ser.Encoding.Raw, ser.PrivateFormat.Raw, ser.NoEncryption()))
        open(PUB, 'w').write(base64.b64encode(p.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)).decode() + '\n')
        print('klucz wygenerowany')
    elif sys.argv[1] == 'zaszyfruj':
        src, kl = sys.argv[2], sys.argv[3]
        dane = open(src, 'rb').read(); json.loads(dane)
        wyj = os.path.join(KAT, f'{kl}-{datetime.date.today():%Y%m%d}.json.zas')
        open(wyj, 'wb').write(zaszyfruj(dane, base64.b64decode(open(PUB).read().strip()))); print(wyj)
