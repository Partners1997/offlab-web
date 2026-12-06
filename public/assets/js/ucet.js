/* OFF. Lab – klientska zóna */
(function(){
  var app=document.getElementById('ucet'); if(!app) return;
  var ST={nova:'Prijatá',potvrdena:'Potvrdená',odoslana:'Odoslaná',dorucena:'Doručená',zrusena:'Zrušená',vratena:'Vrátená'};
  var ST_SHIP={install:{odoslana:'Termín inštalácie',dorucena:'Nainštalovaná'},pickup:{odoslana:'Pripravená na odber',dorucena:'Prevzatá'}};
  var S={me:null,tab:'objednavky'};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function eur(c){var n=(c||0)/100;return n.toLocaleString('sk-SK',{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' €';}
  function d(ts){var x=new Date(ts*1000);return x.getDate()+'. '+(x.getMonth()+1)+'. '+x.getFullYear();}
  function iso(s){var p=String(s).slice(0,10).split('-');return p.length===3?(+p[2])+'. '+(+p[1])+'. '+p[0]:'';}
  function track(n,p){try{if(window.posthog&&posthog.capture)posthog.capture(n,p||{});}catch(e){}}
  function api(path,body){
    return fetch('/api/ucet/'+path,{method:body?'POST':'GET',credentials:'same-origin',headers:{'content-type':'application/json'},body:body?JSON.stringify(body):undefined})
      .then(function(r){return r.json().catch(function(){return {};}).then(function(j){if(!r.ok){var e=new Error(j.error||('Chyba '+r.status));e.status=r.status;throw e;}return j;});});
  }
  function cartCount(){try{var v=JSON.parse(localStorage.getItem('offlab_cart_v1')||'[]');return Array.isArray(v)?v.length:0;}catch(e){return 0;}}

  // ---------- prihlásenie / registrácia
  function showLogin(msg){
    var reg=/registracia/.test(location.search)||!/prihlasenie/.test(location.search);
    app.innerHTML='<div class="uc-login"><div class="uc-login-txt"><span class="label">Klientska zóna</span><h1 class="h2-xl">Tvoj účet<span class="dot">.</span></h1>'
      +'<p class="muted">Objednávky, faktúry, sledovanie zásielky a záruka na jednom mieste. Bez hesla: pošleme ti odkaz na e-mail.</p>'
      +'<ul class="uc-perks"><li><b>5 % na prvú objednávku</b>, keď si zapneš novinky e-mailom</li><li>História objednávok a faktúry na stiahnutie</li><li>Údaje do pokladne vyplnené za teba</li></ul></div>'
      +'<form class="form uc-form" data-link novalidate>'
      +'<label class="field"><span class="label">E-mail</span><input type="email" name="email" autocomplete="email" required></label>'
      +'<label class="field"><span class="label">Meno a priezvisko <span class="opt">nepovinné</span></span><input name="name" autocomplete="name"></label>'
      +'<input name="web" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">'
      +'<label class="consent"><input type="checkbox" name="consent"'+(reg?' checked':'')+'><span>Chcem <b style="color:#fff">5 % zľavu na prvú objednávku</b> a súhlasím so zasielaním noviniek a ponúk OFF. Lab e-mailom. Súhlas viem kedykoľvek zrušiť v účte. <a href="ochrana-sukromia.html">Ochrana súkromia</a></span></label>'
      +'<p class="form-error" role="alert" data-err'+(msg?'':' hidden')+'>'+esc(msg||'')+'</p>'
      +'<button class="btn btn-white btn-lg" type="submit" style="align-self:flex-start">Poslať prihlasovací odkaz</button>'
      +'<p class="muted" style="font-size:13px;margin:0">Už máš účet? Stačí zadať e-mail, prihlásime ťa tým istým odkazom.</p></form></div>';
    var f=app.querySelector('[data-link]');
    f.addEventListener('submit',function(e){
      e.preventDefault(); var er=f.querySelector('[data-err]'), b=f.querySelector('button'); er.hidden=true;
      var email=f.email.value.trim(); if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)){er.textContent='Vyplň platný e-mail.';er.hidden=false;return;}
      b.disabled=true;b.textContent='Posielam…';
      api('odkaz',{email:email,name:f.name.value.trim(),consent:f.consent.checked,web:f.web.value}).then(function(){
        track('offlab_signup_requested',{consent:f.consent.checked,from:'ucet'});
        app.innerHTML='<div class="uc-sent"><span class="label">Skontroluj e-mail</span><h1 class="h2-xl">Odkaz je na ceste<span class="dot">.</span></h1><p class="muted">Poslali sme ho na <b style="color:#fff">'+esc(email)+'</b>. Klikni naň do 30 minút. Ak ho nevidíš, pozri spam.</p><a class="btn btn-outline" href="ucet.html">Zadať iný e-mail</a></div>';
      }).catch(function(x){er.textContent=x.message;er.hidden=false;b.disabled=false;b.textContent='Poslať prihlasovací odkaz';});
    });
  }

  // ---------- účet
  function stLabel(o){var m=ST_SHIP[o.ship];return (m&&m[o.state])||ST[o.state]||o.state;}
  function orderCard(o){
    var pay=o.pay==='caka_na_prevod'?'<span class="uc-pill warn">Čaká na platbu prevodom</span>':(o.pay==='vratena'?'':'');
    var h='<article class="uc-order"><div class="uc-order-h"><div><b>'+esc(o.order)+'</b><span class="muted">'+d(o.created)+'</span></div><div class="uc-order-r"><span class="uc-pill st-'+o.state+'">'+esc(stLabel(o))+'</span>'+pay+'<b class="num">'+eur(o.total)+'</b></div></div>'
      +'<p class="uc-items">'+esc(o.items).replace(/; /g,'<br>')+'</p><dl class="uc-kv">';
    if(o.shipLabel) h+='<div><dt>Doručenie</dt><dd>'+esc(o.shipLabel)+(o.packeta?', '+esc(o.packeta):'')+'</dd></div>';
    if(o.tracking) h+='<div><dt>'+(o.ship==='install'?'Termín':'Sledovanie')+'</dt><dd>'+esc(o.tracking)+'</dd></div>';
    if(o.discount) h+='<div><dt>Zľava</dt><dd>−'+eur(o.discount)+'</dd></div>';
    if(o.warranty) h+='<div><dt>Záruka do</dt><dd>'+iso(o.warranty)+(o.warrantyFromDelivery?'':' <span class="muted">(presný dátum sa počíta od prevzatia)</span>')+'</dd></div>';
    h+='</dl><div class="uc-actions">'+(o.invoicePdf?'<a class="btn btn-outline btn-sm" href="'+esc(o.invoicePdf)+'" target="_blank" rel="noopener">Faktúra PDF</a>':'')
      +'<a class="btn btn-outline btn-sm" href="reklamacny-poriadok.html">Reklamácia</a><a class="btn btn-outline btn-sm" href="odstupenie-od-zmluvy.html">Vrátenie do 14 dní</a></div></article>';
    return h;
  }
  function voucherCard(o){
    var v=o.voucher||{};
    return '<article class="uc-order"><div class="uc-order-h"><div><b>Poukaz '+v.amount+' €</b><span class="muted">kúpený '+d(o.created)+'</span></div><div class="uc-order-r">'+(o.pay==='zaplatena'?'<span class="uc-pill st-dorucena">Zaplatený</span>':'<span class="uc-pill warn">Čaká na platbu</span>')+'</div></div>'
      +'<dl class="uc-kv"><div><dt>Kód</dt><dd class="uc-code">'+esc(v.code||'príde e-mailom po zaplatení')+'</dd></div>'+(v.until?'<div><dt>Platí do</dt><dd>'+iso(v.until)+'</dd></div>':'')+(v.recipient?'<div><dt>Pre</dt><dd>'+esc(v.recipient)+'</dd></div>':'')+'</dl>'
      +(o.invoicePdf?'<div class="uc-actions"><a class="btn btn-outline btn-sm" href="'+esc(o.invoicePdf)+'" target="_blank" rel="noopener">Faktúra PDF</a></div>':'')+'</article>';
  }
  function field(l,n,v,ac,extra){return '<label class="field"><span class="label">'+l+'</span><input name="'+n+'" value="'+esc(v)+'"'+(ac?' autocomplete="'+ac+'"':'')+(extra||'')+'></label>';}

  function render(){
    var M=S.me, orders=M.orders.filter(function(o){return o.type==='objednavka';}), vouchers=M.orders.filter(function(o){return o.type==='poukaz';});
    var first=(M.profile.name||'').split(' ')[0];
    var h='<div class="uc-top"><div><span class="label">Klientska zóna</span><h1 class="h2-xl">'+(first?'Ahoj, '+esc(first):'Tvoj účet')+'<span class="dot">.</span></h1><p class="muted" style="margin:0">'+esc(M.email)+'</p></div><button class="btn btn-outline btn-sm" data-logout>Odhlásiť sa</button></div>';
    if(M.welcome) h+='<div class="uc-banner"><div><b>Máš 5 % zľavu na prvú objednávku.</b><span>Odpočíta sa automaticky v pokladni, keď si prihlásený. Platí aj na vane a panely, okrem darčekových poukazov.</span></div><a class="btn btn-white" href="'+(cartCount()?'pokladna.html':'produkty.html')+'">'+(cartCount()?'Pokračovať do pokladne':'Vybrať produkt')+'</a></div>';
    else if(!M.hadOrder&&!M.marketing) h+='<div class="uc-banner off"><div><b>Chceš 5 % na prvú objednávku?</b><span>Zapni si novinky e-mailom a zľava sa ti pripíše hneď.</span></div><button class="btn btn-white" data-news-on>Zapnúť novinky a získať 5 %</button></div>';
    var tabs=[['objednavky','Objednávky',orders.length],['poukazy','Poukazy',vouchers.length],['udaje','Moje údaje',''],['emaily','E-maily a súkromie','']];
    h+='<div class="uc-tabs" role="tablist">'+tabs.map(function(t){return '<button role="tab" data-tab="'+t[0]+'" aria-selected="'+(S.tab===t[0])+'">'+t[1]+(t[2]!==''?' <span class="num">'+t[2]+'</span>':'')+'</button>';}).join('')+'</div><div class="uc-body">';
    if(S.tab==='objednavky') h+=orders.length?orders.map(orderCard).join(''):'<div class="uc-empty"><p>Zatiaľ tu nemáš žiadnu objednávku.</p><a class="btn btn-outline" href="produkty.html">Pozrieť produkty</a></div>';
    if(S.tab==='poukazy') h+=vouchers.length?vouchers.map(voucherCard).join(''):'<div class="uc-empty"><p>Zatiaľ tu nemáš žiadny darčekový poukaz.</p><a class="btn btn-outline" href="poukazy.html">Darčekové poukazy</a></div>';
    if(S.tab==='udaje'){
      var p=M.profile;
      h+='<form class="form uc-form wide" data-profile novalidate><p class="muted" style="margin:0">Tieto údaje ti predvyplníme v pokladni. Upraviť ich môžeš kedykoľvek.</p><div class="grid">'
        +field('Meno a priezvisko','name',p.name,'name')+field('Telefón','phone',p.phone,'tel',' type="tel"')+field('Ulica a číslo','street',p.street,'street-address')+field('Mesto','city',p.city,'address-level2')+field('PSČ','zip',p.zip,'postal-code',' inputmode="numeric"')
        +'</div><span class="label" style="margin-top:8px">Firma <span class="opt">nepovinné</span></span><div class="grid">'+field('Názov firmy','company',p.company,'organization')+field('IČO','ico',p.ico,'',' inputmode="numeric"')+field('DIČ','dic',p.dic)+field('IČ DPH','icdph',p.icdph)
        +'</div><p class="form-error" role="alert" data-err hidden></p><div style="display:flex;gap:16px;align-items:center"><button class="btn btn-white" type="submit">Uložiť údaje</button><span class="muted" data-saved hidden>Uložené</span></div></form>';
    }
    if(S.tab==='emaily'){
      h+='<section class="uc-card"><div class="uc-switch"><div><b>Novinky a ponuky e-mailom</b><p class="muted">'+(M.marketing?'Posielame ti ich na '+esc(M.email)+'. Odhlásiť sa môžeš jedným klikom.':'Momentálne ti neposielame žiadne marketingové e-maily.')+'</p></div>'
        +'<button class="btn '+(M.marketing?'btn-outline':'btn-white')+'" data-news="'+(M.marketing?'off':'on')+'">'+(M.marketing?'Zrušiť súhlas':'Zapnúť novinky')+'</button></div>'
        +'<p class="muted" style="font-size:13px;margin:0">E-maily k objednávke (potvrdenie, odoslanie, faktúra) ti chodia vždy, tie nie sú marketing.'+(M.welcome?' Ak súhlas zrušíš pred prvou objednávkou, uvítacia zľava 5 % prestane platiť.':'')+'</p><p class="form-error" role="alert" data-nerr hidden></p></section>'
        +'<section class="uc-card"><b>Tvoje údaje</b><p class="muted" style="margin:0">Účet si môžeš kedykoľvek zmazať. Zmažeme prihlásenie, uložené údaje aj súhlas s e-mailami. Objednávky a faktúry musíme zo zákona uchovať 10 rokov. Viac v <a href="ochrana-sukromia.html" style="color:#fff">ochrane súkromia</a>.</p><div><button class="btn btn-outline btn-sm" data-delete>Zmazať účet</button></div></section>';
    }
    h+='</div>';
    app.innerHTML=h; bind();
  }
  function setNews(on,errSel){
    return api('novinky',{on:on}).then(function(){track('offlab_newsletter_'+(on?'on':'off'));return load(true);}).catch(function(x){var e=app.querySelector(errSel||'[data-nerr]');if(e){e.textContent=x.message;e.hidden=false;}else alert(x.message);});
  }
  function bind(){
    app.querySelectorAll('[data-tab]').forEach(function(b){b.onclick=function(){S.tab=b.dataset.tab;render();};});
    app.querySelector('[data-logout]').onclick=function(){api('odhlasit',{}).finally(function(){S.me=null;showLogin();});};
    var on=app.querySelector('[data-news-on]'); if(on) on.onclick=function(){on.disabled=true;setNews(true);};
    var nb=app.querySelector('[data-news]'); if(nb) nb.onclick=function(){var turnOn=nb.dataset.news==='on';if(!turnOn&&!confirm('Naozaj zrušiť súhlas s e-mailami?'+(S.me.welcome?' Prídeš tým o 5 % zľavu na prvú objednávku.':'')))return;nb.disabled=true;setNews(turnOn);};
    var del=app.querySelector('[data-delete]'); if(del) del.onclick=function(){if(!confirm('Naozaj zmazať účet? Objednávky a faktúry ostávajú uchované podľa zákona, prihlásenie a uložené údaje zmažeme.'))return;del.disabled=true;api('zmazat',{}).then(function(){S.me=null;showLogin();}).catch(function(x){del.disabled=false;alert(x.message);});};
    var pf=app.querySelector('[data-profile]'); if(pf) pf.addEventListener('submit',function(e){
      e.preventDefault(); var b=pf.querySelector('button[type=submit]'), er=pf.querySelector('[data-err]'), ok=pf.querySelector('[data-saved]'); er.hidden=true; b.disabled=true;
      var data={}; ['name','phone','street','city','zip','company','ico','dic','icdph'].forEach(function(k){data[k]=pf[k].value.trim();});
      api('udaje',data).then(function(r){S.me.profile=r.profile;ok.hidden=false;setTimeout(function(){ok.hidden=true;},2000);}).catch(function(x){er.textContent=x.message;er.hidden=false;}).finally(function(){b.disabled=false;});
    });
  }
  function load(keep){
    if(!keep) app.innerHTML='<p class="muted">Načítavam účet…</p>';
    return api('ja').then(function(j){S.me=j;render();}).catch(function(x){if(x.status===401)showLogin();else app.innerHTML='<p class="form-error">'+esc(x.message)+'</p><a class="btn btn-outline" href="ucet.html">Skúsiť znova</a>';});
  }

  // ---------- štart: odkaz z e-mailu alebo existujúce prihlásenie
  var t=window.__olt||new URLSearchParams(location.search).get('t');
  if(t){
    app.innerHTML='<p class="muted">Prihlasujem…</p>';
    api('overit',{t:t}).then(function(r){history.replaceState(null,'','ucet.html');track(r.isNew?'offlab_signup_completed':'offlab_login');return load();})
      .catch(function(x){history.replaceState(null,'','ucet.html');showLogin(x.message);});
  } else load();
})();
