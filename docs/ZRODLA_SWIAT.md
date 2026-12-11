# Źródła ofert - świat (stan 10.11.2026)

Decyzje właściciela (10.11.2026): cały świat, priorytet Europa; bez Rosatomu i spółek, Rosji, Białorusi i Węgier (Paks II też) - takie oferty
trafiają do bazy ze znacznikiem `tylko_analiza` i nigdy na stronę; nic płatnego; link do strony pracodawcy, portal tylko gdy pracodawca sam tam publikuje.

Sondy: `narzedzia/sonda_swiat.py` + `.github/workflows/sonda_swiat.yml` (runner GitHub, tylko GET), wyniki i skróty HTML w `data/log/sonda/lista1..3/`.
Sesje Claude w chmurze nie mają dostępu do stron kariery (proxy 403) - każdą sondę i zbieranie uruchamiamy na runnerze GitHub.

## Podłączone (collect/collect.py, collect/swiat.py)
| Źródło (klucz) | Kraj | Platforma | Ofert na liście (10.11) | Filtr | Uwagi |
|---|---|---|---|---|---|
| Bechtel (`bechtel`) | świat | Phenom | ok. 1 110 (cała lista) | Polska + oferty jądrowe | lista co noc, treść tylko nowych kandydatów |
| Westinghouse (`wec`) | świat | SuccessFactors RMK | ok. 1 111 | wszystkie | dawniej tylko Polska |
| PEJ (`pej`) | PL | WordPress | 7 | wszystkie | bez zmian |
| pracuj.pl (`pracuj`) | PL | Next.js | 25 znalezionych / 13 jądrowych | `kp_jadro` | 14 słów kluczowych („ochrona radiologiczna” usunięta 11.11.2026) |
| NCBJ (`ncbj`) | PL | Drupal | 7 | `kp_jadro` | bez zmian |
| Nabory KPRM (`kprm`) | PL | własna | PAA + branża „atomistyka” + fraza „jądrow” | PAA wszystkie, reszta `kp_jadro` | służba cywilna (PAA, ministerstwa) |
| CLOR (`clor`) | PL | Joomla, ogłoszenia PDF | 3 | wszystkie | bez pełnej treści (PDF) |
| Hinkley Point C Jobs Service (`hpc`) | GB | SuccessFactors RMK (kafelki) | ok. 100 | wszystkie | EDF i partnerzy HPC |
| Sizewell C (`szc`) | GB | SuccessFactors RMK | 29 | wszystkie | |
| EDF Energy (`edfuk`) | GB | strona „-jid-” | 36 | `kp_jadro` | |
| Orano (`orano`) | FR | Avature | 787 | wszystkie | 12 na stronę |
| CEA (`cea`) | FR | Talentsoft | 836 | `kp_jadro` (FR: nucléaire…) | duża lista, treść stopniowo |
| ITER Organization (`iter`) | FR | SAP SuccessFactors | ok. 15 | wszystkie | |
| Kozloduy NPP (`kznpp`) | BG | własna | 6 | wszystkie | BG |
| Nuclearelectrica (`snn`) | RO | WordPress | 42 | wszystkie | RO |
| ČEZ (`cez`) | CZ | jobs.cz (kdejinde.jobs.cz - serwis ČEZ) | 188 | `kp_jadro` (CZ: jadern…) | portal, bo ČEZ publikuje tylko tam |
| Vattenfall (`vattenfall`) | SE / DE / NL | strona „-jid-” | 249 | `kp_jadro` (SV: kärnkraft, Ringhals, Forsmark) | treść stopniowo |
| Fortum (`fortum`) | FI / SE | SuccessFactors RMK | 22 (wyszukiwanie „nuclear”) | `kp_jadro` | |
| IAEA (`iaea`) | AT | Taleo, wyszukiwarka REST (POST, tylko odczyt - zgoda właściciela 11.11.2026) | 13 | wszystkie | treść z jobdetail.ftl |
| Ontario Power Generation (`opg`) | CA | SuccessFactors RMK | wyszukiwanie „nuclear” | `kp_jadro` | poziom 2 (świat) |

## Sprawdzone, NIE podłączone
| Źródło | Wynik sondy | Co dalej |
|---|---|---|
| ENEC + Nawah (careers.enec.ae, SAP SuccessFactors) | 01.12.2026: podłączone (`pr_enec`), 54 oferty, Barakah; stare adresy enec.gov.ae / careers.nawah.ae nie odpowiadają nawet z Polski | ✅ |
| F4E (fusionforenergy.europa.eu/vacancies) | 01.12.2026: podłączone (`f4e`, lista HTML z f4e-jobs.gestmax.eu, link do ogłoszenia na stronie F4E) | ✅ |
| EDF FR + Framatome FR + Edvance (Talentsoft edf-recrute.talent-soft.com) | 01.12.2026: podłączone `edf_rss` - oficjalne kanały RSS (141 kanałów, 554 oferty, po filtrze jądrowym 184); oferta widoczna 60 dni od publikacji (brak terminu w kanale). JSON-API edf.fr NIE używane (regulamin EDF zakazuje ekstrakcji bez zgody) - wysłać prośbę o zgodę/pełny feed (list PDF 01.12.2026) | ✅ częściowo |
| Framatome | 01.12.2026: USA/Kanada - iCIMS careers-framatome.icims.com, kolektor `framatome_us` gotowy, ale runner GitHub dostaje HTTP 405 (wyłączony z nocy); Francja - przez stronę EDF (Talentsoft) | czeka na decyzję o innym miejscu uruchamiania |
| Sellafield Ltd (careers.sellafieldsite.co.uk/vacancies) | 01.12.2026: podłączone (`pr_sellafield`, lista w HTML, GET; bez praktyk szkolnych) | ✅ |
| Slovenské elektrárne (profesia.sk) | lista ładowana skryptem | wyłączone |
| OSGE (kariera.osge.com, softgarden) | 01.12.2026: podłączone (`osge`, widżet softgarden POST tylko odczyt; robots.txt pozwala); 01.12.2026 brak otwartych ofert | ✅ |
| UDT (eRecruiter) | tylko formularze, brak listy ofert | ogłoszenia UDT trafiają też na pracuj.pl |
| ZUOP, KCOR (BIP) | 01.12.2026: ZUOP ogłasza na gov.pl/web/zuop/pracuj-w-zuop (dziś bez ofert) i na pracuj.pl (łapane słowami „odpady promieniotwórcze”, „Świerk”); KCOR = ochrona radiologiczna w ochronie zdrowia (medycyna) - poza zakresem do decyzji o medycynie nuklearnej | do decyzji |
| TVO | strona „open positions” bez listy (zewnętrzny system) | do rozpoznania |
| Kozloduy NPP-Newbuild, NDA, Urenco, Sogin, NPCIL | brak połączenia | |
| UKAEA, Rolls-Royce SMR, CNL, NEK, OKG, SKB, SCK CEN, NRG, Enresa, Tecnatom, Axpo, newcleo, Fermi Energia | 404 pod zgadywanym adresem | rozpoznanie właściwego adresu - kolejna sonda |
| Bruce Power, X-energy (Workday), TerraPower (Greenhouse) | platformy z publicznym API JSON | poziom 2 - do podłączenia, gdy zostaną minuty |
| Energoatom | 403 | |

## Rozpoznanie reszty (ES, BE, NL, CH, DE, IT, SI, LT, EE, USA, CA, IN) - ocena kosztu
| Kraj | Pracodawcy | Ocena kosztu |
|---|---|---|
| Hiszpania | CNAT, ANAV, Enresa, ENUSA, Tecnatom, Westinghouse Madryt (już w `wec`), F4E Barcelona | średni: strony własne, część przez portale (InfoJobs); F4E przez e-rekrutację UE |
| Belgia | Engie Electrabel, SCK CEN, Tractebel | średni: SCK CEN własna strona (adres do ustalenia), Engie - SuccessFactors (filtr jądrowy) |
| Holandia | EPZ, NRG / PALLAS, Urenco NL | niski: kilka ofert, strony WordPress |
| Szwajcaria | Axpo, Alpiq / KKG, KKL | średni: portale firm energetycznych, filtr jądrowy |
| Niemcy | PreussenElektra, RWE Nuclear, EnBW, BGZ, BGE, Framatome GmbH, Urenco | średni-wysoki: wycofywanie; duże portale koncernów (SAP), filtr „Kernkraft / Rückbau” |
| Włochy | Sogin, newcleo, Ansaldo Nucleare | niski-średni: Sogin bez połączenia z runnera |
| Słowenia | NEK, GEN energija | niski: kilka ofert rocznie |
| Litwa / Estonia | INPP (Ignalina), Fermi Energia | niski |
| USA | Southern Nuclear, TVA, Constellation, Duke, Holtec, TerraPower, X-energy (+ Westinghouse, Bechtel już są) | wysoki wolumen; Workday i Greenhouse mają API JSON - tanie technicznie, drogie minutowo (tysiące ofert) |
| Kanada | OPG (podłączone), Bruce Power (Workday), NB Power, CNL, NWMO | średni |
| Indie | NPCIL | brak połączenia; ogłoszenia PDF |

## Zasady
- Każda oferta: kraj, miasto, projekt, sektor, język, pracodawca, link, wynagrodzenie jeśli podane (`kod/kp_parse.py: wzbogac()`, `kod/kp_projekty.py`).
- Kontrola eksportu tylko w bazie (`tags.kontrola_eksportu`), nigdy na stronie. Nazwiska i kontakty rekruterów usuwane z treści (`_bez_osob`).
- Zapytania: tylko GET (wyjątek do rozważenia: wyszukiwarki POST typu Taleo - tylko odczyt), >= 1,2 s między zapytaniami do jednej domeny (`collect/siec.py`).

## Potencjalni pracodawcy (11.11.2026)
`data/pracodawcy/kandydaci.tsv` - 226 firm i instytucji w 23 krajach (bez Rosatomu, Rosji, Białorusi, Węgier): dozór i regulatorzy, operatorzy i inwestorzy,
dostawcy z doświadczeniem w dostawach dla elektrowni jądrowych, inżynieria, badania (reaktory badawcze, laboratoria), medycyna nuklearna (izotopy), fuzja, odpady i wycofywanie.
Sonda stron kariery: `narzedzia/sonda_pracodawcy.py` (workflow „Sonda potencjalnych pracodawców”), wynik `data/pracodawcy/sonda.json`, widoczny w panelu „Oferty pracy” w kokpicie WP.
Kolejne podłączenia: najpierw Europa, w kolejności: regulatorzy i operatorzy z działającą stroną kariery, potem dostawcy z platformami z API (Workday, SuccessFactors, Teamtailor, Greenhouse).

## Pracodawcy z konfiguracji (11.11.2026) - `data/pracodawcy/podlaczone.json`
Dodanie pracodawcy = wpis w pliku (klucz, nazwa, kraj, sektor, typ: linki / sf / workday / smartrecruiters, adres listy, wzorzec linku oferty, filtr jądrowy), bez zmian w kodzie.
Test: workflow „Test zbierania” ze źródłem `pr_<klucz>`. Nieudane zostają w pliku z `aktywny: false` i powodem.
Aktywne od 11.11.2026: ANAV, GNS, Nagra, Blykalla, Altrad Endel (filtr), Axpo (filtr), PSI (filtr), Egis (filtr), NDA group, UKAEA.
Wyłączone: Kernkraftwerk Gösgen, Engie Electrabel (SuccessFactors - nowy układ), Seibersdorf, Urenco, Slovenské elektrárne (skrypt), Studsvik, GRS (brak linków), AWE (Workday 422), IFJ PAN.

## 07.12.2026 - nowe kraje i projekty („wszystkie kraje i projekty, tylko dla siebie”)
Bieżące zbieranie (podłączone):
| Źródło | Kraj | Sposób | Wynik testu 07.12.2026 |
|---|---|---|---|
| JAEA (`pr_jaea`) | JP | linki `jaea.go.jp/saiyou/career/<nr>/`, klasa A | 5 ofert |
| Slovenské elektrárne (`pr_seas`, Mochovce, Bohunice) | SK | mapa strony `pracovna-ponuka-sitemap.xml` (nowa obsługa `<loc>` w `linki()`), filtr jądrowy | 53 oferty, 17 jądrowych |

Sprawdzone, NIE podłączone (sonda `narzedzia/sonda/lista7..9`):
| Źródło | Wynik | Uwagi |
|---|---|---|
| hh.ru | robots.txt `Disallow: *?*`, umowa pkt 9.7 - zakaz robotów, API 403 | `data/zrodla/zakazy.json`. API wymaga aplikacji dla pracodawców (API dla kandydatów wyłączone 15.12.2025), warunki API pkt 3.11 nakazują usuwać oferty przeniesione do archiwum - sprzeczne z historią. Decyzja: nie zbieramy |
| Rosatom, Rosenergoatom, ASE (ase-ec.ru), rosatom-career.ru | brak połączenia z runnera GitHub (blokada adresów zagranicznych) | tylko Internet Archive |
| Akkuyu (akkuyu.com/kariyer, /en/career) | strona bez listy ofert w HTML (3 KB) | tylko Internet Archive |
| Paks II (karrier.paks2.hu, DataCenter) | lista ładowana skryptem | Internet Archive; ewentualnie rozpoznanie API |
| Titan-2, BelAES, MVM Paks, KHNP, KEPCO E&C, CGN, Eletronuclear | strona główna bez listy ofert | Internet Archive |
| NPCBL (Rooppur), NPPA (El Dabaa), NPCIL careers, FANR, Nawah, NA-SA, Kozloduy NPP-NB, Uzatom, ČEZ kariera | brak połączenia z runnera | Internet Archive |
| EDU II (njzedu.cz) | oferty na kdejinde.jobs.cz | jobs.cz - zakaz w robots.txt (jak ČEZ) |
| Tecnatom, TVO, Kazatomprom | 404 pod zgadywanym adresem | do ustalenia adresu |

Internet Archive - nowe cele: `data/archiwum/cele.json` (opis w docs/PROCEDURA.md, 07.12.2026). Test 07.12.2026: ENEC (Barakah) 60 ofert jądrowych (2023 - 2026), Paks II 7.

## 07.12.2026 (wieczór) - projekty Rosatomu za granicą: wynik

Wszystko poniżej: tylko_analiza (w bazie, nigdy na stronie).

| Projekt | Archiwum hh.ru (Internet Archive) | Bieżące oferty | Uwagi |
| --- | --- | --- | --- |
| Akkuyu (TR) | strona pracodawcy: 10 kopii, 1 oferta; wyszukiwanie 2023: 20 ofert, 17 z kwotą | brak (kariyer.net 403, hh zakaz) | |
| El Dabaa (EG) | wyszukiwania po nazwie projektu: 0 kopii | brak (wuzzuf, forasna 403) | ogłoszenia Ministerstwa Pracy Egiptu - ręcznie |
| Rooppur (BD) | 0 kopii | brak (strony niedostępne z GitHub) | |
| Bushehr (IR) | błąd CDX | brak | |
| BelAES (BY) | 0 kopii wyszukiwań | gsz.gov.by, business_entity=203499: 86 ofert (test 07.12.2026) - podłączone `pr_gsz_belaes` | US BelAES (592874): 0 ofert, wyłączone |
| Paks II (HU) | 0 kopii | brak (profession.hu daje szum) | |
| Kudankulam (IN) | 0 kopii | brak (NPCIL bez ofert w HTML) | |
| Tianwan / Xudapu (CN) | 0 kopii | brak | |

Pracodawcy Rosatomu w archiwum hh.ru (strony pracodawcy): ASE / Dywizja Inżynieryjna 72 oferty (69 z kwotą, 2008 - 2024), Atomenergoprojekt 31 (16), Goskorporacja Rosatom 89 (8), Rosatom Serwis 3 (0), Titan-2 błąd CDX.
Wyszukiwania z employer_id: ASE, Atomenergoprojekt i Goskorporacja to te same 10 kopii (jedno wyszukiwanie z kilkoma employer_id) - 101 ofert, 28 z kwotą; liczyć raz.

## 10.12.2026 - noc: limity czasu, nowe API, klasyfikacja „Inne”
- Przyczyna braku Westinghouse/OPG/8 źródeł pr_* od 06.12: limit nocy 1080 s i `timeout 1440` z czasów repo prywatnego; po dodaniu `edf_rss` (~10 min) ostatnie źródła się nie mieściły. Teraz: `KP_LIMIT_NOCY` 2700 s, lista do 3000 s, druga próba do 3300 s, `timeout 3600` (zadanie 120 min). Druga próba także po błędach połączenia.
- Nowe typy konfiguracji: `greenhouse` (boards-api.greenhouse.io, jedno zapytanie z treścią) i `lever` (api.lever.co v0).
- Podłączone (test 10.12.2026): Kairos 86, Oklo 49, The Nuclear Company 56, General Matter 145, TerraPower 106 (Greenhouse); Last Energy 24, Commonwealth Fusion Systems 139 (Lever); TechnicAtome 60, Boccard 77, Assystem 1015 (SmartRecruiters, dwa ostatnie z filtrem jądrowym); NuScale 24 (Jobvite, lista HTML); Polimex Infrastruktura 10 i Budimex 12 (linki eRecruiter, filtr jądrowy).
- Nie działa: Workday z runnera GitHub (HTTP 429/422 dla Amentum, AWE, Duke, X-energy, GE Vernova, Curtiss-Wright, Bruce Power, Vistra, Energy Northwest, Arabelle) - blokada po stronie Workday, nie obchodzimy; Holtec (SF 401); UDT, DORACO, FAMAK (widżet eRecruiter `GetHtml.ashx` bez parametrów zwraca pustą listę, wyłączone); TF Kable (tylko formularze).
- Test zbierania nie zapisuje już surowych plików `kp_*` w repo publicznym (tylko podsumowanie liczb: `narzedzia/test_podsumuj.py`).
- Klasyfikacja: słowniki obszaru i zawodu uzupełnione na podstawie 133/108 ofert „Inne” (diagnostyka w repo prywatnym `diag_inne.yml`, kilka minut); odsiew ogłoszeń testowych („Majo - Test 2”).
- 11.12.2026: UDT 13, DORACO 11, FAMAK 15 - podłączone nowym typem `erecruiter` (widżet `GetHtml.ashx?filters=all&grid=all`, parametry podejrzane w przeglądarce; filtr jądrowy). Workday w przeglądarce działa (X-energy 99 ofert), z runnera nadal 429 - zostaje poza nocnym zbieraniem.
- 11.12.2026: Workday - wariant 2 (grzeczna próba z runnera, `_wd_post`, odmowa = `'odmowa': True` w raporcie) i wariant 1 (ręczny import z Chrome właściciela: `narzedzia/workday_przegladarka.js` -> plik w Pobranych -> `kod/reczne.py zaszyfruj` -> `data/reczne/<klucz>-RRRRMMDD.json.zas`, klucz X25519, prywatny w `raw/_klucze/reczne.bin.enc`; robot używa importu, gdy Workday odmawia, ważność 8 dni). Pierwszy import: Bruce Power 23, AWE 66, Arabelle 365. Zadanie zaplanowane codziennie 18:43 (Warszawa) - tylko gdy komputer właściciela włączony, w osobnej karcie.
