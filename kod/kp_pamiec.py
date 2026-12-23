# 23.12.2026: pamięć wyników funkcji tekstowych na czas odbudowy bazy. Odbudowa czyta treść każdej oferty z każdego dnia,
# a treść prawie się nie zmienia; bez pamięci czas rósł z każdym dniem i robot przekraczał limit.
# Tylko dla funkcji czystych (ten sam tekst = ten sam wynik), których wyniku nikt nie zmienia w miejscu.
from functools import wraps

def pamietaj(f):
    pam = {}
    @wraps(f)
    def g(*a, **k):
        try:
            kl = (a, tuple(sorted(k.items()))) if k else a
            return pam[kl]
        except KeyError:
            w = pam[kl] = f(*a, **k); return w
        except TypeError:      # argument, którego nie da się zapamiętać (lista) - liczymy zwyczajnie
            return f(*a, **k)
    return g
