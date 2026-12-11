// 11.12.2026 (wariant 1 właściciela): zbieranie ofert Workday w Chrome właściciela, na stronie kariery pracodawcy (to samo API, którego używa strona).
// Użycie: otworzyć stronę https://<tenant>.wdN.myworkdayjobs.com/<site>, wkleić skrypt, potem window.__knRun('<klucz>', '<pracodawca>');
// stan: window.__kn; po zakończeniu w lewym górnym rogu czerwony przycisk ZAPISZ KN - kliknięcie zapisuje plik do Pobranych
// (pobieranie wymaga kliknięcia użytkownika). Plik: kn-workday-<klucz>-<RRRRMMDD>.json -> python3 kod/reczne.py zaszyfruj <plik> <klucz>
window.__knRun = async (klucz, prac) => { window.__kn = {stan:'start', n:0, t:0};
 const m = location.pathname.match(/^\/(?:[a-z]{2}-[A-Z]{2}\/)?([^/]+)/); const site = m[1]; const tenant = location.hostname.split('.')[0];
 const base = location.origin, api = `${base}/wday/cxs/${tenant}/${site}`; const sl = ms => new Promise(r => setTimeout(r, ms));
 const L = []; let off = 0, total = 0;
 try {
  while (off < 2000) {
   const r = await fetch(api + '/jobs', {method:'POST', headers:{'Content-Type':'application/json','Accept':'application/json'}, body: JSON.stringify({appliedFacets:{}, limit:20, offset:off, searchText:''})});
   if (!r.ok) { window.__kn.stan = 'lista HTTP ' + r.status; break }
   const d = await r.json(); if (off === 0) total = d.total || 0; const jp = d.jobPostings || [];
   for (const j of jp) L.push({id:j.externalPath, url:`${base}/en-US/${site}` + j.externalPath, tytul:j.title||'', lokalizacja:j.locationsText||'', data:j.postedOn||''});
   off += 20; window.__kn.n = L.length; window.__kn.total = total; if (!jp.length || off >= total) break; await sl(1500);
  }
  for (const it of L) {
   await sl(1500); const r = await fetch(api + it.id, {headers:{'Accept':'application/json'}}); if (!r.ok) { window.__kn.stan = 'tresc HTTP ' + r.status; break }
   const j = (await r.json()).jobPostingInfo || {}; it.html = j.jobDescription || ''; if (!it.lokalizacja) it.lokalizacja = j.location || ''; window.__kn.t++;
  }
  const dz = new Date().toISOString().slice(0, 10);
  const a = document.createElement('a'); a.textContent = 'ZAPISZ KN';
  a.href = URL.createObjectURL(new Blob([JSON.stringify({zrodlo:klucz, pracodawca:prac, data:dz, zebrano_w:'Chrome wlasciciela', oferty:L})], {type:'application/json'}));
  a.download = `kn-workday-${klucz}-${dz.replaceAll('-', '')}.json`;
  Object.assign(a.style, {position:'fixed', top:'10px', left:'10px', zIndex:999999, background:'#c00', color:'#fff', padding:'20px', fontSize:'20px'}); document.body.appendChild(a);
  if (window.__kn.stan === 'start') window.__kn.stan = 'gotowe';
 } catch (e) { window.__kn.stan = 'blad ' + e }
};
