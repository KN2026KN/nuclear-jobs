// 11.12.2026 (wariant 1 właściciela): zbieranie ofert Workday w Chrome właściciela, na stronie kariery pracodawcy (to samo API, którego używa strona).
// Użycie: otworzyć stronę https://<tenant>.wdN.myworkdayjobs.com/<site>, wkleić skrypt, potem window.__knRun('<klucz>', '<pracodawca>');
// stan: window.__kn; po zakończeniu w lewym górnym rogu czerwony przycisk ZAPISZ KN - kliknięcie zapisuje plik do Pobranych
// (pobieranie wymaga kliknięcia użytkownika). Plik: kn-workday-<klucz>-<RRRRMMDD>.json -> python3 kod/reczne.py zaszyfruj <plik> <klucz>
// 12.12.2026: postęp zapisywany w IndexedDB przeglądarki (baza kn_import, na domenie pracodawcy). Po zamknięciu karty, uśpieniu komputera
// albo błędzie sieci wystarczy otworzyć stronę, wkleić skrypt i wywołać __knRun ponownie - pobrane treści ('h:'+id) nie są pobierane drugi raz.
// 23.12.2026 (decyzja właściciela: import codziennie): __knRun('<klucz>', '<pracodawca>', znane) - znane = tablica id z data/cache/znane_pr_<klucz>.json
// (oferty, których treść robot już ma). Treści pobierane i zapisywane tylko dla pozostałych; plik ma wtedy "przyrost": 1 (lista pełna).
// Po zakończeniu plik pobiera się sam (a.click()); przycisk ZAPISZ KN zostaje jako zapas. Stan: window.__kn.plik = nazwa pliku.
// Bez limitu liczby ofert (decyzja właściciela 12.12.2026: duże źródła, np. GE Vernova, też zbierać). Przerwy 1,5 s między zapytaniami.
window.__knDB = () => new Promise((ok, no) => { const q = indexedDB.open('kn_import', 1); q.onupgradeneeded = () => q.result.createObjectStore('s'); q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error) });
window.__knGet = async k => { const db = await __knDB(); return new Promise(ok => { const r = db.transaction('s').objectStore('s').get(k); r.onsuccess = () => ok(r.result); r.onerror = () => ok(undefined) }) };
window.__knPut = async (k, v) => { const db = await __knDB(); return new Promise(ok => { const t = db.transaction('s', 'readwrite'); t.objectStore('s').put(v, k); t.oncomplete = () => ok(); t.onerror = () => ok() }) };
window.__knRun = async (klucz, prac, znane) => { window.__kn = {stan:'start', n:0, t:0, nowe:0}; const Z = new Set(Array.isArray(znane) ? znane : []);
 const m = location.pathname.match(/^\/(?:[a-z]{2}-[A-Z]{2}\/)?([^/]+)/); const site = m[1]; const tenant = location.hostname.split('.')[0];
 const base = location.origin, api = `${base}/wday/cxs/${tenant}/${site}`; const sl = ms => new Promise(r => setTimeout(r, ms));
 const dz = new Date().toISOString().slice(0, 10);
 try {
  let L = await __knGet('lista:' + dz);
  if (!L) { L = []; let off = 0, total = 0;
   while (off < 5000) {
    const r = await fetch(api + '/jobs', {method:'POST', headers:{'Content-Type':'application/json','Accept':'application/json'}, body: JSON.stringify({appliedFacets:{}, limit:20, offset:off, searchText:''})});
    if (!r.ok) { window.__kn.stan = 'lista HTTP ' + r.status; return }
    const d = await r.json(); if (off === 0) total = d.total || 0; const jp = d.jobPostings || [];
    for (const j of jp) L.push({id:j.externalPath, url:`${base}/en-US/${site}` + j.externalPath, tytul:j.title||'', lokalizacja:j.locationsText||'', data:j.postedOn||''});
    off += 20; window.__kn.n = L.length; window.__kn.total = total; if (!jp.length || off >= total) break; await sl(1500);
   }
   await __knPut('lista:' + dz, L);
  }
  window.__kn.n = L.length; window.__kn.total = L.length;
  for (const it of L) {
   if (Z.has(it.id)) { window.__kn.t++; continue }
   window.__kn.nowe++;
   const c = await __knGet('h:' + it.id);
   if (c) { it.html = c.html; if (!it.lokalizacja) it.lokalizacja = c.lok; window.__kn.t++; continue }
   await sl(1500); const r = await fetch(api + it.id, {headers:{'Accept':'application/json'}}); if (!r.ok) { window.__kn.stan = 'tresc HTTP ' + r.status; return }
   const j = (await r.json()).jobPostingInfo || {}; it.html = j.jobDescription || ''; if (!it.lokalizacja) it.lokalizacja = j.location || '';
   await __knPut('h:' + it.id, {html: it.html, lok: j.location || ''}); window.__kn.t++;
  }
  const a = document.createElement('a'); a.textContent = 'ZAPISZ KN';
  a.href = URL.createObjectURL(new Blob([JSON.stringify({zrodlo:klucz, pracodawca:prac, data:dz, zebrano_w:'Chrome wlasciciela', przyrost: Z.size ? 1 : 0, znane: Z.size, oferty:L})], {type:'application/json'}));
  a.download = `kn-workday-${klucz}-${dz.replaceAll('-', '')}.json`;
  Object.assign(a.style, {position:'fixed', top:'10px', left:'10px', zIndex:999999, background:'#c00', color:'#fff', padding:'20px', fontSize:'20px'}); document.body.appendChild(a);
  window.__kn.plik = a.download; window.__kn.stan = 'gotowe';
  try { a.click() } catch (e) {}
 } catch (e) { window.__kn.stan = 'blad ' + e }
};
