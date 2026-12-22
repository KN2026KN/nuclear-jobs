function lataSpark(L){var ys=Object.keys(L).sort();if(!ys.length)return '<span class="mut">-</span>';var Y1=new Date().getFullYear(),Y0=Math.min(2005,+ys[0]),mx=1,w=4,g=1,h=20,b='';ys.forEach(function(y){mx=Math.max(mx,L[y].pobrane||0)});for(var y=Y0,i=0;y<=Y1;y++,i++){var v=(L[y]||{}).pobrane||0,bh=v?Math.max(2,Math.round(v/mx*h)):1;b+='<rect x="'+(i*(w+g))+'" y="'+(h-bh)+'" width="'+w+'" height="'+bh+'" fill="'+(v?'#1A6C7A':(L[y]?'#cbd5e1':'#eef2f6'))+'"><title>'+y+': '+v+' ofert'+(L[y]?'':' (brak w archiwum)')+'</title></rect>'}var W=i*(w+g)-g;return '<svg width="'+W+'" height="'+(h+11)+'" style="display:block">'+b+'<text x="0" y="'+(h+10)+'" font-size="9" fill="#64748b">'+Y0+'</text><text x="'+W+'" y="'+(h+10)+'" font-size="9" fill="#64748b" text-anchor="end">'+Y1+'</text></svg>'}
(function(){
var D=JSON.parse(document.getElementById('kp-stat').textContent),$=function(i){return document.getElementById(i)};
var esc=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var KR={PL:'Polska',CZ:'Czechy',SK:'Słowacja',BG:'Bułgaria',RO:'Rumunia',SI:'Słowenia',HR:'Chorwacja',FR:'Francja',GB:'Wielka Brytania',FI:'Finlandia',SE:'Szwecja',NL:'Holandia',BE:'Belgia',ES:'Hiszpania',CH:'Szwajcaria',DE:'Niemcy',IT:'Włochy',LT:'Litwa',EE:'Estonia',LV:'Łotwa',AT:'Austria',UA:'Ukraina',DK:'Dania',NO:'Norwegia',AE:'Zjednoczone Emiraty Arabskie',US:'Stany Zjednoczone',CA:'Kanada',IN:'Indie',KR:'Korea Południowa',JP:'Japonia',CN:'Chiny',ZA:'RPA',BR:'Brazylia',AR:'Argentyna',TR:'Turcja',EG:'Egipt',BD:'Bangladesz',IR:'Iran',HU:'Węgry',RU:'Rosja',BY:'Białoruś',SA:'Arabia Saudyjska',QA:'Katar',AU:'Australia',MX:'Meksyk',SG:'Singapur',VN:'Wietnam',PH:'Filipiny',PK:'Pakistan',UZ:'Uzbekistan',KZ:'Kazachstan',NZ:'Nowa Zelandia'};
var fl=function(k){return /^[A-Z]{2}$/.test(k)?'<img src="https://flagcdn.com/w40/'+k.toLowerCase()+'.png" alt="">':''};
var kr=function(k){return KR[k]||k};
var dd=function(s){return s?s.slice(8,10)+'.'+s.slice(5,7)+'.'+s.slice(0,4):''};
var P=D.pokrycie||{},K=Object.keys(P),N=0,E={};
var rows=K.map(function(k){var em=P[k],t=0;Object.keys(em).forEach(function(e){t+=em[e].n;E[e]=1});N+=t;
 return '<tr><td><span class="fl">'+fl(k)+esc(kr(k))+'</span></td><td class="n">'+t+'</td><td>'+Object.keys(em).map(function(e){return '<span class="em" title="'+esc(em[e].zrodla.join(', '))+'">'+esc(e)+' <i>'+em[e].n+'</i></span>'}).join('')+'</td></tr>'});
$('tP').innerHTML=rows.join('');
var Z=D.zrodla||{},zk=Object.keys(Z),zok=zk.filter(function(k){return Z[k].ok}).length;
$('kN').textContent=N;$('kK').textContent=K.length;$('kE').textContent=Object.keys(E).length;$('kZ').textContent=zok+' / '+zk.length;$('kA').textContent=D.tylko_analiza_otwarte||0;
$('sub').textContent='Stan na '+dd(D.dzien)+' · dane robota nocnego nuclear-jobs · strona widoczna tylko dla administratora';
var nn=function(n){return Array.isArray(n)?n.join(' / '):(n==null?'-':n)};
$('tZ').innerHTML=zk.map(function(k){var z=Z[k];return '<tr><td><b>'+esc(z.nazwa)+'</b> <span class="mut">'+k+'</span></td><td>'+esc(z.kraj)+'</td><td class="'+(z.ok?'ok':'bad')+'">'+(z.ok?'działa':'błąd')+'</td><td>'+(z.ok?nn(z.n):'<span class="bad">'+esc(z.blad||'')+'</span>')+'</td><td class="n">'+(z.s||0)+' s</td></tr>'}).join('');
var R=D.rotacja||{};$('rot').textContent=(R.pominiete||[]).length?'Tej nocy w rotacji pominięte: '+R.pominiete.join(', ')+' (zbierane co 2. noc).':'';
$('tX').innerHTML=(D.niepodlaczone||[]).map(function(x){return '<tr><td><b>'+esc(x[0])+'</b></td><td><span class="fl">'+fl(x[1])+esc(kr(x[1]))+'</span></td><td class="mut">'+esc(x[2])+'</td></tr>'}).join('');
var W=(D.wynagrodzenia||{}).kraj||{},wr=[];
Object.keys(W).forEach(function(k){W[k].forEach(function(w){wr.push([k,w])})});wr.sort(function(a,b){return b[1].n-a[1].n});
var per={mies:'mies.',rok:'rok',godz:'godz.',dzien:'dzień'};
$('tW').innerHTML=wr.map(function(x){var w=x[1];return '<tr><td><span class="fl">'+fl(x[0])+esc(kr(x[0]))+'</span></td><td>'+esc(w.waluta)+' / '+(per[w.okres]||w.okres)+'</td><td class="n">'+w.n+'</td><td class="n">'+w.mediana.toLocaleString('pl-PL')+'</td><td class="mut">'+w.min.toLocaleString('pl-PL')+' - '+w.max.toLocaleString('pl-PL')+'</td></tr>'}).join('');
var KAT={regulator:'dozór / regulator',operator:'operator / inwestor',dostawca:'dostawca',inzynieria:'inżynieria',badania:'badania',medycyna:'medycyna nuklearna',fuzja:'fuzja',odpady:'odpady i wycofywanie',instytucja:'instytucja międzynarodowa'};
var O=D.obszary||{},ok=Object.keys(O),KL=D.klasy||{};$('opo').textContent='otwarte oferty w terminie · klasy pracodawców: A (firma jądrowa, każda oferta) '+(KL.A||0)+' · B (energetyka mieszana, tylko obiekty jądrowe) '+(KL.B||0)+' · C (dostawcy, tylko treść jądrowa) '+(KL.C||0);
$('tO').innerHTML=ok.map(function(k){var o=O[k];return '<tr><td><b>'+esc(k)+'</b></td><td class="n">'+o.j+'</td><td class="n">'+o.w+'</td><td class="n">'+(o.j+o.w)+'</td></tr>'}).join('');
var A=D.archiwa||{},ak=Object.keys(A),ast={},ao=0,aj=0;ak.forEach(function(k){var a=A[k];ast[a.status]=(ast[a.status]||0)+1;ao+=a.ofert_razem||0;aj+=a.jadrowych_razem||0});
var akol={'dno':'ok','w toku':'','brak w archiwum':'mut','błąd archiwum':'bad','nowy':'mut'},ar=function(s){return s?s.slice(6,8)+'.'+s.slice(4,6)+'.'+s.slice(0,4):'-'};
$('apo').textContent=ak.length+' pracodawców · odzyskanych ofert '+ao+' (jądrowych '+aj+') · '+Object.keys(ast).map(function(k){return k+' '+ast[k]}).join(' · ')+'. „dno” = sięgnęliśmy do pierwszego zapisu w archiwum, głębiej danych nie ma.';
ak.sort(function(a,b){return (A[b].ofert_razem||0)-(A[a].ofert_razem||0)||String(A[a].najstarszy||'9').localeCompare(String(A[b].najstarszy||'9'))});
$('tA').innerHTML=ak.map(function(k){var a=A[k],L=a.lata||{},ly=Object.keys(L).sort().reverse();return '<tr><td><b>'+esc(a.firma)+'</b> <span class="mut">'+esc(a.url)+'</span></td><td><span class="fl">'+fl(a.kraj)+esc(kr(a.kraj))+'</span></td><td class="'+(akol[a.status]||'')+'">'+esc(a.status)+'</td><td class="n">'+ar(a.najstarszy)+'</td><td class="n">'+(a.gleboko_do||'-')+'</td><td class="n">'+(a.ofert_razem||0)+'</td><td class="n">'+(a.jadrowych_razem||0)+'</td><td>'+lataSpark(L)+'</td></tr>'}).join('');
var C=D.kandydaci||[],st={};C.forEach(function(k){st[k.stan]=(st[k.stan]||0)+1});
$('kpo').textContent=C.length+' firm i instytucji w '+new Set(C.map(function(k){return k.kraj})).size+' krajach: '+Object.keys(st).map(function(k){return k+' '+st[k]}).join(' · ');
var kol={'podłączony':'ok','strona kariery':'','strona dostępna':'mut','brak dostępu z runnera':'bad'};
$('tC').innerHTML=C.map(function(k){var u=k.kariera||k.www;return '<tr><td><span class="fl">'+fl(k.kraj)+esc(kr(k.kraj))+'</span></td><td><a href="'+esc(k.www)+'" target="_blank" rel="noopener"><b>'+esc(k.nazwa)+'</b></a></td><td class="mut">'+esc(KAT[k.kategoria]||k.kategoria)+'</td><td class="'+(kol[k.stan]||'')+'">'+esc(k.stan)+'</td><td><a href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(u.replace(/^https?:\/\/(www\.)?/,'').slice(0,45))+'</a>'+(k.platforma.length?' <span class="mut">'+esc(k.platforma.join(', '))+'</span>':'')+'</td></tr>'}).join('');
function rysuj(){if(!window.Chart){setTimeout(rysuj,300);return}
 Chart.defaults.font.family='Manrope';
 var ks=K.slice().sort(function(a,b){var s=function(k){var t=0;Object.keys(P[k]).forEach(function(e){t+=P[k][e].n});return t};return s(b)-s(a)});
 new Chart($('cK'),{type:'bar',data:{labels:ks.map(kr),datasets:[{data:ks.map(function(k){var t=0;Object.keys(P[k]).forEach(function(e){t+=P[k][e].n});return t}),backgroundColor:'#1A6C7A',borderRadius:6}]},options:{indexAxis:'y',maintainAspectRatio:false,plugins:{legend:{display:false}}}});
 var dni=Object.keys(D.nowe||{}).concat(Object.keys(D.zamkniete||{})).filter(function(x){return x.length===10});dni=dni.filter(function(x,i){return dni.indexOf(x)===i}).sort();
 new Chart($('cT'),{type:'bar',data:{labels:dni.map(dd),datasets:[{label:'nowe',data:dni.map(function(d){return (D.nowe||{})[d]||0}),backgroundColor:'#1A6C7A'},{label:'zamknięte',data:dni.map(function(d){return -((D.zamkniete||{})[d]||0)}),backgroundColor:'#c9d3da'}]},options:{maintainAspectRatio:false,scales:{x:{stacked:true},y:{stacked:true}}}});
}
rysuj();
})();
