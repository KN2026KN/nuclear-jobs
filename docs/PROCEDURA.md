> OD 11.2026 (rozbudowa świat): robot zbiera ok. 20 źródeł z Polski, Europy i świata (lista: docs/ZRODLA_SWIAT.md). Co noc pobiera pełne listy ofert,
> a pełną treść tylko nowych ofert (pamięć `data/cache/znane_<źródło>.json`; rebuild bierze treść starszych ofert z wcześniejszych dni `raw/`).
> Limity: treści 18 min na noc (KP_LIMIT_NOCY), lista jednego źródła 4 min, całe zbieranie przerywane po 24 min; nieskończone treści - następnej nocy.
> Lista niepełna (błąd w połowie, limit) -> wczytanie bez zamykania ofert. Przebieg ręczny: workflow_dispatch „Nocny robot”; test bez bazy i strony: „Test zbierania”.
> Push NIE uruchamia już nocnego robota (od 11.2026).
> Każda oferta dostaje: kraj (ISO), projekt i typ obiektu (kod/kp_projekty.py), język ogłoszenia (langdetect), znacznik tylko_analiza
> (Rosatom, Rosja, Białoruś, Węgry - w bazie tak, na stronie nigdy). Strona /praca (PL, szkic 7194) i wersja EN (szkic, slug nuclear-jobs)
> aktualizowane co noc; publikacja tylko na komendę właściciela. Statystyki: docs/STATYSTYKI.md.

> OD 31.10.2026 zbieraniem zajmuje się robot GitHub Actions (`.github/workflows/zbieranie.yml`, `collect/collect.py`) codziennie ok. 03:40 - 04:40 czasu polskiego, bez komputera. Raport rano (07:52) wysyła zadanie Claude. Poniższa procedura przez Chrome to tryb zapasowy.

# Keura praca baza: procedura codziennego zbierania ofert

Folder: `Pobrane\Keura praca baza\`
- `raw\RRRR-MM-DD\` surowe pliki z danego dnia (nigdy nie usuwamy)
- `kp.sqlite` baza z historią (oferty, wersje treści, obserwacje dzienne, zdarzenia)
- `Keura praca baza - stan RRRR-MM-DD.xlsx` eksport do przeglądania (nowy plik co tydzień, stare zostają)
- `kod\` parsery, słownik, skrypty JS do przeglądarki

## Kroki (Chrome z rozszerzeniem Claude, komputer włączony)
1. Dla każdej firmy otworzyć NOWĄ kartę (Chrome pozwala na 1 automatyczne pobranie na kartę):
   - Bechtel: https://jobs.bechtel.com/us/en/search-results?qcountry=Poland, uruchomić `kod\js\collect_bechtel.js`
   - Westinghouse: https://careers.westinghousenuclear.com/search/?q=&locationsearch=Poland, uruchomić `kod\js\collect_wec.js`
   - PEJ: https://pej.pl/o-nas/kariera/oferty-pracy/, uruchomić `kod\js\collect_pej.js`
   Każdy skrypt ustawia `window.KP.saved=1` po zapisaniu pliku do Pobrane.
2. Skopiować `Pobrane\kp_*_RRRRMMDD.*` do `raw\RRRR-MM-DD\` (kopiowanie, bez usuwania).
3. Wczytać do bazy: `python3 kod/build_day.py raw/RRRR-MM-DD RRRR-MM-DD kp.sqlite`
   - oferta nowa -> zdarzenie „nowa”; zmiana wynagrodzenia, tytułu, trybu lub treści -> „zmiana” + nowa wersja; brak na stronie -> „zamknięta”; powrót -> „wznowiona”.
4. W poniedziałki: `python3 kod/export_xlsx.py kp.sqlite "Keura praca baza - stan RRRR-MM-DD.xlsx"`.
5. Jeśli któraś firma zwróci 0 ofert albo wyraźnie mniej niż poprzednio (>30%), NIE wczytywać jej jako pełnej listy (zamknęłoby to oferty), tylko zgłosić.

## Zasady
- Źródło: wyłącznie oficjalne strony pracodawców.
- Pomijamy nazwiska rekruterów i przełożonych (są w surowych danych Bechtel, nie trafiają do bazy).
- Pełne teksty tylko do analizy wewnętrznej, publikujemy statystykę.
- Słownik wymagań: `kod\kp_tags.py`, zmiany po akceptacji.

> 11.11.2026 - wynagrodzenia: oprócz zakresów parser bierze też pojedynczą kwotę z okresem albo etykietą (np. HPC „Basic PAYE: £29.34/hr”, „Projected annual earnings: £91,854”); dodatki (allowance, bonus, zakwaterowanie) pomijane; kwota „miesięczna” > 25 000 EUR/GBP/USD/CHF/CAD liczona jako roczna. Ofert z płacą: 255 -> 526. Poprzednia wersja: kod/Archiwum/kp_parse_11-11-2026.py.

## Praca na obiekcie jądrowym (12.11.2026)
Oferta z obiektu jądrowego (elektrownia w budowie lub w eksploatacji, SMR, składowisko i likwidacja - np. Vogtle, Hinkley Point C)
liczy się w całości, także stanowiska niejądrowe (administrator IT, księgowość, ochrona). Obiekt rozpoznajemy po tytule i lokalizacji
(w archiwum także po adresie strony, np. `/waynesboro-ga/`), potem po początku treści - słownik `kod/kp_projekty.py`.
Reaktory badawcze, fuzja i instytucje (NCBJ, IAEA) - bez tego wyjątku: tam nadal wymagana treść jądrowa.

## Archiwa - błędy (12.11.2026)
Zapytania CDX stronicowane (resumeKey, paczki po 5000), czas 180 s, do 5 prób z przerwami 30 - 240 s. Gdy cały rok się nie uda,
robot pyta miesiąc po miesiącu. Powód błędu i liczba kolejnych błędów: `blad`, `bledow` w data/archiwum/glebokosc.json.
Nieudane strony ofert - do 3 prób w kolejne noce. Liczba ofert jądrowych przeliczana na końcu każdego przebiegu wg bieżącej reguły.

## Klasy pracodawców i obszary (12.11.2026, decyzje właściciela 1a 2a 3a 4a)
- `data/pracodawcy/klasy.json`: A - firma jądrowa (operator obiektu, właściciel technologii, paliwo, odpady) - każda oferta, także administracja i IT;
  B - energetyka mieszana (EDF, ČEZ, Vattenfall, Fortum, Southern...) - tylko obiekty jądrowe lub treść jądrowa; jądrowe spółki i działy B (NNB, Sizewell C, Edvance) wpisane jako A;
  C - reszta (dostawcy, wykonawcy) - tylko treść jądrowa. Reaktory badawcze, fuzja i instytucje - bez wyjątku.
- Obszar: 16 obszarów, `kod/kp_obszar.py` (tytuł w wielu językach, potem kategoria źródła, przy tytułach ogólnych - początek treści).
- Stanowisko jądrowe / wspierające: `kp_jadro.stanowisko_jadrowe` - wspierające = obszar administracyjny (IT, finanse, HR, prawo, ochrona, zakupy, inne) bez słów jądrowych w tytule;
  staż oceniany po kierunku. Na /praca przełącznik „Tylko stanowiska jądrowe” (domyślnie wyłączony); w statystyce tabela „Obszary i rodzaj stanowiska”.

## Zgoda właściciela strony (13.11.2026)
- `narzedzia/robots_sprawdz.py` (workflow „Sprawdzenie robots.txt źródeł”) - robots.txt wszystkich źródeł; wynik `data/zrodla/robots.md`.
- `data/zrodla/zakazy.json` - źródła z zakazem; `collect/collect.py` pomija je zawsze. Przy zakazie: link do strony kariery albo prośba o zgodę.
- SmartRecruiters - oficjalne publiczne API ogłoszeń (robots.txt domeny api zabrania przeglądania stron, nie dotyczy API) - do potwierdzenia w regulaminie API.

## Jakość danych (14.11.2026)
- Stała zasada właściciela: błędy w danych (kwoty, kraje, klasyfikacja „Inne”, śmieciowe tytuły) poprawiamy od razu, gdy je widać, i sprawdzamy pętlą diagnostyka -> poprawka -> diagnostyka aż do wyniku.
- Diagnostyka z treściami ofert tylko w prywatnym repo keura: workflow „diag_zarobki.yml” (parametr źródło -> trafienia filtra jądrowego `KP_DEBUG_JADRO`).
- Wynagrodzenia: kraj oferty z waluty i znaczników w tytule/lokalizacji (nie kraj pracodawcy; wyjątek organizacje międzynarodowe); stawki dzienne (HPC „PAYE/Umbrella”) jako okres „dzien”; dodatki (allowance, per diem) to nie pensja; kwota roczna poza 6 - 400 tys. EUR odrzucana.
- Filtr jądrowy: linie powtarzające się w ofertach o ≥ 4 różnych tytułach (stopka o firmie) i karty innych ofert („Salary Location … Expiry Date”) nie liczą się; grupy energetyczne klasy B potrzebują słowa jądrowego w tytule/lokalizacji albo 2 razy w treści.

## 19.11.2026
- Decyzja właściciela (wariant 2): /praca - oferty z Polski na górze, potem Europa, potem świat; w każdej grupie wybrane sortowanie (wynagrodzenie / najnowsze / kończące się). `strona/praca/skrypt.js`, funkcja `grupa`.
- Źródła: OPG - lista z kanału RSS (wyszukiwarka ładowana JavaScriptem, pusta od 13.11); NDA - stronicowanie `?pg=` i linki do stron spółek (NRS, Dounreay, NTS, Tribepad); SNN - do 15 stron listy.
- Druga próba po 90 s dla źródeł z pustą listą albo HTTP 403 (pracuj.pl, SNN, UKAEA - nocne blokady przejściowe; w dzień te same strony działały). Test 19.11 wieczorem: OPG 18, NDA 25, UKAEA 10, SNN 60, pracuj 12 ofert.

## 07.12.2026 - archiwa, nowe kraje, nocny robot, zlecenia (audyt właściciela: „robimy wszystko, wszystkie kraje i projekty, tylko dla siebie”)
- Archiwa (`.github/workflows/archiwa.yml`): 3 części równolegle (macierz `ARCH_CZESC=i/3`, podział celów wg crc32 klucza), każda do 5 h, potem job „scal”
  (`kod/archiwum_scal.py`) łączy stan części w `data/archiwum/glebokosc.json`. Poprzednio 1 przebieg 5 h 40 min przerabiał ok. 1 rok jednego celu, a log był pusty
  (wynik drukowany dopiero na końcu, przebieg ucinany). Teraz linia logu po każdym celu: `data/log/archiwa-RRRR-MM-DD-czescN.txt`, scalenie: `...-scalenie.txt`.
- Pełne przeliczenie ofert jądrowych w archiwum tylko po zmianie `kod/kp_jadro.py` (skrót w `data/archiwum/regula_jadrowa.txt`).
- Duplikaty celów (ten sam adres archiwum pod kilkoma nazwami): status `duplikat`, `duplikat_z`, liczby wyzerowane (stare w `*_przed_duplikatem`), pliki zostają.
  Wykryte 07.12.2026: AtkinsRéalis x3 (GB, CA, „Jacobs Polska / AtkinsRéalis Polska” - 12 419 ofert jądrowych przypisanych Polsce było całym koncernem),
  Westinghouse x3 (careers., Westinghouse Sweden, Mangiarotti - cała domena westinghousenuclear.com), Urenco x3, BWXT x2, Assystem x2, Southern x2, TVO x2, ÚJV x2, SNN/FCN, NCBJ, CGN, SE.
  Zostaje cel ręczny, potem ten z największą liczbą przerobionych lat. Cel `westinghouse_electric_sweden` = cała domena Westinghouse (kraj US).
- Kalkulator zarobków (`kod/zarobki.py`): dla pracodawców międzynarodowych kraj oferty z archiwum z tytułu, adresu i początku treści (wcześniej kraj celu).
- Zmiana adresu celu = start od nowa (stare lata w `lata_poprzedni_url`). PEJ: `pej.pl/o-nas/kariera` (stary `pej.pl/kariera` nie miał ofert).
- Filtr adresów CDX (`filtr` w celu): pracuj.pl tylko adresy z jądrowym słowem w ścieżce (`pracuj_oferty_jadrowe`).
- Nowe cele archiwum (`data/archiwum/cele.json`, 07.12.2026): ZEA (ENEC careers, Nawah), Egipt (NPPA - El Dabaa), Bangladesz (NPCBL, Rooppur), Indie (NPCIL careers),
  Chiny (CGN, SPIC), Korea (KHNP, KEPCO E&C, Doosan Enerbility), Czechy (ČEZ kariera, EDU II, ÚJV), Słowacja (SE), Węgry (Paks II, MVM Paks), Białoruś (BelAES),
  Rosja (Rosatom, Rosenergoatom, ASE, Titan-2, Greenatom, Atomenergomash), Uzbekistan, Kazachstan, Finlandia (Fennovoima), Japonia (JAEA), Argentyna (NA-SA),
  Wielka Brytania (HPC Jobs Service, EDF careers, Sizewell C), Polska (NCBJ, PAA, nabory KPRM, profile PEJ i Bechtel na pracuj.pl, pracuj.pl z filtrem).
  Rosja, Białoruś, Węgry, Rosatom - jak dotąd: w bazie tak, na stronie nigdy (`tylko_analiza`).
- hh.ru - NIE zbieramy (`data/zrodla/zakazy.json`, sonda 07.12.2026: robots.txt `Disallow: *?*`, umowa użytkownika pkt 9.7 zakazuje robotów, API 403 bez aplikacji).
  Droga zgodna z zasadami: aplikacja właściciela na dev.hh.ru i token API.
- Nocny robot (`zbieranie.yml`): trzy uruchomienia dziennie (02:37, 08:47, 14:57 UTC); job „sprawdz” pomija przebieg z harmonogramu, gdy `raw/<dzień>` już jest
  (harmonogram GitHub zgubił dzień 02.12.2026).
- Zlecenia bez tokenu (`.github/workflows/zlecenie.yml`): commit pliku `zlecenia/teraz.txt` z jedną linią `<zadanie> [argumenty]` uruchamia zadanie z białej listy:
  `sonda_hh`, `sonda_cdx <lista>`, `sonda_swiat <lista>`, `test_zbierania <źródła>`, `archiwa_test <cele>`. Wynik: `data/log/zlecenia/`, `data/log/sonda/`.
