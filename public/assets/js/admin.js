/* OFF. Lab admin objednávok */
(function(){
  var $=function(s,r){return (r||document).querySelector(s);};
  var app=$('#adm');
  var ST={nova:'Nová',potvrdena:'Potvrdená',odoslana:'Odoslaná',dorucena:'Doručená',zrusena:'Zrušená',vratena:'Vrátená'};
  var ST_SHIP={install:{odoslana:'Termín inštalácie',dorucena:'Nainštalovaná'},pickup:{odoslana:'Pripravená na odber',dorucena:'Prevzatá'}};
  var PAY={zaplatena:'Zaplatená',caka_na_prevod:'Čaká na prevod',vratena:'Vrátená',ciastocne_vratena:'Čiastočne vrátená',nedokoncena:'Nedokončená'};
  var FLOW=['nova','potvrdena','odoslana','dorucena'];
  var state={data:null,tab:'objednavka',filter:'aktivne',q:'',days:30,open:null};

  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function eur(c){var n=(c||0)/100;return n.toLocaleString('sk-SK',{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' €';}
  function d(ts){var x=new Date(ts*1000);return x.getDate()+'. '+(x.getMonth()+1)+'. '+x.getFullYear();}
  function dt(ts){var x=new Date(ts*1000);return d(ts)+' '+String(x.getHours()).padStart(2,'0')+':'+String(x.getMinutes()).padStart(2,'0');}
  function stLabel(o,s){var m=ST_SHIP[o.ship];return (m&&m[s])||ST[s];}
  function api(path,opt){
    return fetch('/api/admin/'+path,Object.assign({credentials:'same-origin',headers:{'content-type':'application/json'}},opt||{}))
      .then(function(r){return r.json().catch(function(){return {};}).then(function(j){ if(r.status===401&&path!=='login'){ showLogin(); throw new Error('login'); } if(!r.ok) throw new Error(j.error||('Chyba '+r.status)); return j;});});
  }

  // ---------- prihlásenie
  function showLogin(msg){
    app.innerHTML='<div class="login"><form data-login><img src="assets/img/logo-offlab.png" alt="OFF. Lab"><b style="font-size:18px">Objednávky</b><label class="muted" for="pw">Heslo</label><input id="pw" type="password" autocomplete="current-password" required autofocus><p class="err" data-err '+(msg?'':'hidden')+'>'+esc(msg||'')+'</p><button class="adm-btn primary" type="submit">Prihlásiť sa</button></form></div>';
    $('[data-login]').addEventListener('submit',function(e){
      e.preventDefault(); var b=e.target.querySelector('button'); b.disabled=true;
      api('login',{method:'POST',body:JSON.stringify({password:$('#pw').value})}).then(load).catch(function(x){ if(x.message!=='login'){ var er=$('[data-err]'); er.textContent=x.message; er.hidden=false; b.disabled=false; } });
    });
  }

  // ---------- dáta
  function load(){
    if(!state.data) app.innerHTML='<div class="login"><p class="muted">Načítavam objednávky…</p></div>';
    return api('data?dni='+state.days).then(function(j){state.data=j;render();}).catch(function(x){ if(x.message!=='login') app.innerHTML='<div class="login"><div class="adm-msg">'+esc(x.message)+'</div></div>'; });
  }

  function stats(){
    var o=state.data.orders, orders=o.filter(function(x){return x.type==='objednavka';}), v=o.filter(function(x){return x.type==='poukaz';});
    var paid=orders.filter(function(x){return x.pay==='zaplatena'&&x.state!=='zrusena';});
    var rev=paid.reduce(function(a,x){return a+x.total;},0);
    var vrev=v.filter(function(x){return x.pay==='zaplatena';}).reduce(function(a,x){return a+x.total;},0);
    var todo=orders.filter(function(x){return x.state==='nova'||x.state==='potvrdena';});
    var wait=orders.filter(function(x){return x.pay==='caka_na_prevod'&&x.state!=='zrusena';});
    return {orders:orders,vouchers:v,rev:rev,vrev:vrev,paidN:paid.length,todo:todo,wait:wait};
  }

  function match(o){
    if(state.q){var q=state.q.toLowerCase();var hay=[o.order,o.customer.name,o.customer.email,o.customer.phone,o.itemsText,o.voucher&&o.voucher.code].join(' ').toLowerCase();if(hay.indexOf(q)<0) return false;}
    var f=state.filter;
    if(state.tab==='poukaz'){ if(f==='nepouzite') return o.voucher&&!o.voucher.used&&o.pay==='zaplatena'; if(f==='pouzite') return o.voucher&&o.voucher.used; return true; }
    if(f==='aktivne') return o.state==='nova'||o.state==='potvrdena';
    if(f==='prevod') return o.pay==='caka_na_prevod'&&o.state!=='zrusena';
    if(f==='vsetky') return true;
    if(f==='zrusene') return o.state==='zrusena'||o.state==='vratena';
    return o.state===f;
  }

  function render(){
    if(state.tab==='web') return renderWeb();
    var s=stats(), D=state.data;
    var list=(state.tab==='poukaz'?s.vouchers:s.orders);
    var shown=list.filter(match);
    var cnt=function(fn){return list.filter(fn).length;};
    var chips=state.tab==='poukaz'
      ? [['vsetky','Všetky',list.length],['nepouzite','Neuplatnené',cnt(function(o){return o.voucher&&!o.voucher.used&&o.pay==='zaplatena';})],['pouzite','Uplatnené',cnt(function(o){return o.voucher&&o.voucher.used;})]]
      : [['aktivne','Na vybavenie',cnt(function(o){return o.state==='nova'||o.state==='potvrdena';})],['nova','Nové',cnt(function(o){return o.state==='nova';})],['potvrdena','Potvrdené',cnt(function(o){return o.state==='potvrdena';})],['odoslana','Odoslané',cnt(function(o){return o.state==='odoslana';})],['dorucena','Doručené',cnt(function(o){return o.state==='dorucena';})],['prevod','Čaká na prevod',s.wait.length],['zrusene','Zrušené',cnt(function(o){return o.state==='zrusena'||o.state==='vratena';})],['vsetky','Všetky',list.length]];
    var used=s.vouchers.filter(function(o){return o.voucher&&o.voucher.used;}).length;
    var html='<header class="adm-top"><img src="assets/img/logo-offlab.png" alt="OFF. Lab"><span class="t">Objednávky</span>'+(D.live===false?'<span class="adm-badge test">Testovací režim Stripe</span>':'')+'<span class="sp"></span>'
      +'<select data-days aria-label="Obdobie">'+[7,30,90,365].map(function(n){return '<option value="'+n+'"'+(n===state.days?' selected':'')+'>Posledných '+n+' dní</option>';}).join('')+'</select>'
      +'<button class="adm-btn" data-reload>Obnoviť</button><a class="adm-btn" href="index.html">Web</a><button class="adm-btn" data-logout>Odhlásiť</button></header>'
      +'<main class="adm-main">'
      +'<section class="kpis">'
      +'<div class="kpi"><span class="l">Tržby z objednávok</span><span class="v num">'+eur(s.rev)+'</span><span class="s">'+s.paidN+' zaplatených · posledných '+D.days+' dní</span></div>'
      +'<button class="kpi accent" data-go="aktivne"><span class="l">Na vybavenie</span><span class="v num">'+s.todo.length+'</span><span class="s">nové a potvrdené objednávky</span></button>'
      +'<button class="kpi" data-go="prevod"><span class="l">Čaká na platbu prevodom</span><span class="v num">'+s.wait.length+'</span><span class="s">'+eur(s.wait.reduce(function(a,x){return a+x.total;},0))+'</span></button>'
      +'<button class="kpi" data-tab-go="poukaz"><span class="l">Predané poukazy</span><span class="v num">'+eur(s.vrev)+'</span><span class="s">'+s.vouchers.length+' ks · uplatnené '+used+'</span></button>'
      +'</section>'
      +'<div class="adm-bar"><div class="tabs" role="tablist"><button role="tab" data-tab="objednavka" aria-selected="'+(state.tab==='objednavka')+'">Objednávky '+s.orders.length+'</button><button role="tab" data-tab="poukaz" aria-selected="'+(state.tab==='poukaz')+'">Poukazy '+s.vouchers.length+'</button><button role="tab" data-tab="web" aria-selected="false">Návštevnosť</button></div>'
      +'<div class="chips">'+chips.map(function(c){return '<button data-f="'+c[0]+'" aria-pressed="'+(state.filter===c[0])+'">'+c[1]+' <span class="num">'+c[2]+'</span></button>';}).join('')+'</div>'
      +'<input class="adm-search" type="search" placeholder="Hľadať meno, číslo, e-mail, produkt" value="'+esc(state.q)+'" data-q></div>';
    if(!shown.length){
      html+='<div class="empty">'+(list.length?'Nič nezodpovedá filtru.':(state.tab==='poukaz'?'Zatiaľ žiadne poukazy za toto obdobie.':'Zatiaľ žiadne objednávky za toto obdobie.'))+'</div>';
    } else if(state.tab==='poukaz'){
      html+='<table class="tbl"><thead><tr><th>Číslo</th><th>Kupujúci</th><th>Pre</th><th>Kód</th><th>Platí do</th><th class="r">Hodnota</th><th>Stav</th></tr></thead><tbody>'
        +shown.map(function(o){var v=o.voucher||{};return '<tr class="row" tabindex="0" data-id="'+o.id+'"><td><div class="no">'+esc(o.order)+'</div><div class="muted">'+d(o.created)+'</div></td><td>'+esc(o.customer.name)+'<div class="muted">'+esc(o.customer.email)+'</div></td><td>'+esc(v.recipient||'—')+'</td><td class="num">'+esc(v.code||(o.pay==='zaplatena'?'nevydaný':'—'))+'</td><td>'+(v.until?esc(v.until.split('-').reverse().map(Number).join('. ')):'—')+'</td><td class="r num">'+eur(o.total)+'</td><td>'+(o.pay!=='zaplatena'?'<span class="pay pay-'+o.pay+'">'+PAY[o.pay]+'</span>':(v.used?'<span class="pill st-dorucena">Uplatnený</span>':'<span class="pill st-nova">Neuplatnený</span>'))+'</td></tr>';}).join('')+'</tbody></table>';
    } else {
      html+='<table class="tbl"><thead><tr><th>Objednávka</th><th>Zákazník</th><th>Položky</th><th>Doprava</th><th class="r">Suma</th><th>Stav</th></tr></thead><tbody>'
        +shown.map(function(o){return '<tr class="row" tabindex="0" data-id="'+o.id+'"><td><div class="no">'+esc(o.order)+'</div><div class="muted">'+dt(o.created)+'</div></td><td>'+esc(o.customer.name)+(o.customer.company?'<div class="muted">'+esc(o.customer.company.split(',')[0])+'</div>':'')+'<div class="muted">'+esc(o.customer.phone)+'</div></td><td class="items">'+esc(o.itemsText||o.items.map(function(i){return i.qty+'× '+i.name;}).join('; '))+'</td><td>'+esc(o.shipLabel)+(o.packeta?'<div class="muted">'+esc(o.packeta.slice(0,40))+'</div>':'')+'</td><td class="r"><div class="num">'+eur(o.total)+'</div><div class="pay pay-'+o.pay+'">'+PAY[o.pay]+(o.method==='prevod'&&o.pay==='zaplatena'?' · prevod':'')+'</div></td><td><span class="pill st-'+o.state+'">'+esc(stLabel(o,o.state))+'</span></td></tr>';}).join('')+'</tbody></table>';
    }
    if(D.abandoned&&state.tab==='objednavka') html+='<p class="muted" style="margin:0">Nedokončené platby za obdobie: '+D.abandoned+' (zákazník odišiel z platobnej stránky).</p>';
    html+='</main>';
    app.innerHTML=html;
    bind();
    if(state.open) openDetail(state.open,true);
  }

  function bind(){
    app.querySelectorAll('[data-f]').forEach(function(b){b.onclick=function(){state.filter=b.dataset.f;render();};});
    app.querySelectorAll('[data-tab]').forEach(function(b){b.onclick=function(){state.tab=b.dataset.tab;state.filter=state.tab==='poukaz'?'vsetky':'aktivne';if(state.tab==='web'){loadWeb();}else render();};});
    app.querySelectorAll('[data-go]').forEach(function(b){b.onclick=function(){state.tab='objednavka';state.filter=b.dataset.go;render();};});
    app.querySelectorAll('[data-tab-go]').forEach(function(b){b.onclick=function(){state.tab='poukaz';state.filter='vsetky';render();};});
    var q=$('[data-q]',app); q.oninput=function(){state.q=q.value;var p=q.selectionStart;render();var n=$('[data-q]',app);n.focus();n.setSelectionRange(p,p);};
    $('[data-days]',app).onchange=function(e){state.days=parseInt(e.target.value,10);load();};
    $('[data-reload]',app).onclick=load;
    $('[data-logout]',app).onclick=function(){api('logout',{method:'POST'}).finally(function(){state.data=null;showLogin();});};
    app.querySelectorAll('tr.row').forEach(function(r){r.onclick=function(){openDetail(r.dataset.id);};r.onkeydown=function(e){if(e.key==='Enter')openDetail(r.dataset.id);};});
  }


  // ---------- návštevnosť (PostHog)
  var PAGE_NAMES={'/':'Úvod','/frostbox':'frostbox.','/ruby':'ruby.','/tempo':'tempo.','/produkty':'Produkty','/kosik':'Košík','/pokladna':'Pokladňa','/realizacie':'Realizácie','/blog':'Blog','/o-nas':'O nás','/poukazy':'Poukazy','/objednavka':'Dopyt'};
  function num(n){return Number(n||0).toLocaleString('sk-SK');}
  function pct(a,b){return b?Math.round(a/b*100)+' %':'—';}
  function loadWeb(){
    state.web=null; renderWeb();
    api('traffic?dni='+state.days).then(function(j){state.web=j;renderWeb();}).catch(function(x){ if(x.message!=='login'){ state.web={error:x.message}; renderWeb(); } });
  }
  function bars(rows,label,val){
    var max=Math.max.apply(null,rows.map(val).concat([1]));
    return '<div class="wbars">'+rows.map(function(r){return '<div class="wbar"><span class="wl">'+esc(label(r))+'</span><span class="wt"><i style="width:'+Math.max(2,Math.round(val(r)/max*100))+'%"></i></span><span class="wv num">'+num(val(r))+'</span></div>';}).join('')+'</div>';
  }
  function renderWeb(){
    var W=state.web, D=state.data||{};
    var html='<header class="adm-top"><img src="assets/img/logo-offlab.png" alt="OFF. Lab"><span class="t">Návštevnosť</span><span class="sp"></span>'
      +'<select data-days aria-label="Obdobie">'+[7,30,90,365].map(function(n){return '<option value="'+n+'"'+(n===state.days?' selected':'')+'>Posledných '+n+' dní</option>';}).join('')+'</select>'
      +'<button class="adm-btn" data-reload>Obnoviť</button><a class="adm-btn" href="index.html">Web</a><button class="adm-btn" data-logout>Odhlásiť</button></header><main class="adm-main">'
      +'<div class="adm-bar"><div class="tabs" role="tablist"><button role="tab" data-tab="objednavka" aria-selected="false">Objednávky</button><button role="tab" data-tab="poukaz" aria-selected="false">Poukazy</button><button role="tab" data-tab="web" aria-selected="true">Návštevnosť</button></div></div>';
    if(!W){ html+='<div class="empty">Načítavam návštevnosť…</div>'; }
    else if(W.error){ html+='<div class="adm-msg">'+esc(W.error)+'</div>'; }
    else {
      var e=W.events||{}, g=function(k){return (e[k]||{}).n||0;}, gs=function(k){return (e[k]||{}).sessions||0;};
      html+='<section class="kpis">'
        +'<div class="kpi"><span class="l">Návštevníci</span><span class="v num">'+num(W.visitors)+'</span><span class="s">'+num(W.sessions)+' návštev · '+num(W.pageviews)+' zobrazení stránok</span></div>'
        +'<div class="kpi"><span class="l">Pridané do košíka</span><span class="v num">'+num(g('add_to_cart'))+'</span><span class="s">'+pct(gs('add_to_cart'),W.sessions)+' návštev</span></div>'
        +'<div class="kpi"><span class="l">Začaté platby</span><span class="v num">'+num(g('checkout_started'))+'</span><span class="s">zaplatené: '+num(g('order_completed'))+'</span></div>'
        +'<div class="kpi accent"><span class="l">Dopyty na vane</span><span class="v num">'+num(g('inquiry_sent'))+'</span><span class="s">poukazy v pokladni: '+num(g('voucher_checkout_started'))+'</span></div>'
        +'</section>';
      html+='<section class="wgrid">'
        +'<div class="wcard wide"><h3>Návštevníci za deň</h3>'+(W.daily.length?'<div class="wdays">'+(function(){var m=Math.max.apply(null,W.daily.map(function(x){return x.n;}).concat([1]));return W.daily.map(function(x){var p=x.d.split('-');return '<span title="'+(+p[2])+'. '+(+p[1])+'.: '+x.n+'"><i style="height:'+Math.max(3,Math.round(x.n/m*100))+'%"></i></span>';}).join('');})()+'</div>':'<p class="muted">Zatiaľ žiadne dáta.</p>')+'</div>'
        +'<div class="wcard"><h3>Odkiaľ prišli</h3>'+(W.channels.length?bars(W.channels,function(r){return r.c;},function(r){return r.n;}):'<p class="muted">Zatiaľ žiadne dáta.</p>')+'</div>'
        +'<div class="wcard"><h3>Nákupný lievik</h3>'+bars([{l:'Návštevy',n:W.sessions},{l:'Do košíka',n:gs('add_to_cart')},{l:'Pokladňa',n:gs('checkout_started')},{l:'Zaplatené',n:gs('order_completed')}],function(r){return r.l;},function(r){return r.n;})+'<p class="muted" style="font-size:12px;margin:8px 0 0">Počty návštev, v ktorých sa krok stal.</p></div>'
        +'<div class="wcard wide"><h3>Najnavštevovanejšie stránky</h3>'+(W.pages.length?'<table class="tbl"><thead><tr><th>Stránka</th><th class="r">Zobrazenia</th><th class="r">Návštevníci</th></tr></thead><tbody>'+W.pages.map(function(r){var k=r.p.replace(/\.html$/,'').replace(/\/$/,'')||'/';return '<tr><td>'+esc(PAGE_NAMES[k]||k)+' <span class="muted">'+esc(k)+'</span></td><td class="r num">'+num(r.n)+'</td><td class="r num">'+num(r.u)+'</td></tr>';}).join('')+'</tbody></table>':'<p class="muted">Zatiaľ žiadne dáta.</p>')+'</div>'
        +'</section><p class="muted" style="margin:0;font-size:12px">Dáta z PostHogu, iba offlab.sk. Meranie bez cookies, ten istý človek sa každý deň počíta znova. Ľudia s blokovačom reklám sa nezapočítajú.</p>';
    }
    html+='</main>';
    app.innerHTML=html;
    app.querySelectorAll('[data-tab]').forEach(function(b){b.onclick=function(){state.tab=b.dataset.tab;state.filter=state.tab==='poukaz'?'vsetky':'aktivne';if(state.tab==='web'){loadWeb();}else if(state.data){render();}else{load();}};});
    $('[data-days]',app).onchange=function(e){state.days=parseInt(e.target.value,10);loadWeb();};
    $('[data-reload]',app).onclick=loadWeb;
    $('[data-logout]',app).onclick=function(){api('logout',{method:'POST'}).finally(function(){state.data=null;state.tab='objednavka';showLogin();});};
  }

  // ---------- detail
  function mailInfo(o){
    var m=o.mailed||{}, out=[];
    if(m.prevod) out.push('pokyny na prevod '+d(Date.parse(m.prevod)/1000));
    if(m.potvrdenie) out.push('potvrdenie '+d(Date.parse(m.potvrdenie)/1000));
    ['potvrdena','odoslana','dorucena','zrusena','vratena'].forEach(function(k){ if(m[k]) out.push(stLabel(o,k).toLowerCase()+' '+d(Date.parse(m[k])/1000)); });
    return (out.length?esc(out.join(' · ')):'zatiaľ žiadne')+' · <button class="linkbtn" data-resend>Poslať potvrdenie znova</button>';
  }
  function closeDetail(){state.open=null;var a=$('.drawer-bg');if(a)a.remove();var b=$('.drawer');if(b)b.remove();}
  function openDetail(id,keep){
    var o=state.data.orders.find(function(x){return x.id===id;}); if(!o){closeDetail();return;}
    state.open=id; closeDetail(); state.open=id;
    var stripeUrl=o.pi?('https://dashboard.stripe.com/'+(o.live?'':'test/')+'payments/'+o.pi):'';
    var c=o.customer, v=o.voucher;
    var h='<div class="drawer-bg" data-close></div><aside class="drawer" role="dialog" aria-modal="true" aria-label="Objednávka '+esc(o.order)+'">'
      +'<div class="drawer-h"><div><div class="muted">'+(o.type==='poukaz'?'Darčekový poukaz':'Objednávka')+' · '+dt(o.created)+'</div><h2>'+esc(o.order)+'</h2></div><button class="adm-btn" data-close aria-label="Zavrieť">Zavrieť</button></div><div class="drawer-b">';
    if(o.type==='objednavka'){
      h+='<section class="sec"><h3>Stav vybavenia</h3><div class="steps-st">'+FLOW.map(function(s){return '<button data-st="'+s+'" aria-pressed="'+(o.state===s)+'">'+esc(stLabel(o,s))+'</button>';}).join('')+'<span class="sep"></span><button data-st="zrusena" aria-pressed="'+(o.state==='zrusena')+'">Zrušená</button><button data-st="vratena" aria-pressed="'+(o.state==='vratena')+'">Vrátená</button></div>'
        +'<label class="muted" style="display:flex;gap:8px;align-items:center"><input type="checkbox" data-mail checked style="height:auto"> Pri zmene stavu poslať zákazníkovi e-mail</label>'
        +'<span class="muted" data-mail-msg>'+(o.stateChanged?'Naposledy zmenené '+dt(Date.parse(o.stateChanged)/1000):'')+'</span>'
        +'<div class="muted" style="font-size:12px">E-maily: '+mailInfo(o)+'</div></section>';
    }
    h+='<section class="sec"><h3>Platba</h3><dl class="kv"><dt>Suma</dt><dd class="num">'+eur(o.total)+(o.discount?' <span class="muted">(zľava/poukaz −'+eur(o.discount)+')</span>':'')+'</dd><dt>Stav</dt><dd class="pay pay-'+o.pay+'">'+PAY[o.pay]+'</dd><dt>Spôsob</dt><dd>'+(o.method==='prevod'?'Bankový prevod':'Karta / Apple Pay / Google Pay')+'</dd>'
      +(o.invoicePdf?'<dt>Faktúra</dt><dd><a href="'+esc(o.invoicePdf)+'" target="_blank" rel="noopener">Stiahnuť PDF</a></dd>':'')
      +(stripeUrl?'<dt>Stripe</dt><dd><a href="'+stripeUrl+'" target="_blank" rel="noopener">Otvoriť platbu</a></dd>':'')+'</dl></section>';
    h+='<section class="sec"><h3>Zákazník</h3><dl class="kv"><dt>Meno</dt><dd>'+esc(c.name)+'</dd>'+(c.company?'<dt>Firma</dt><dd>'+esc(c.company)+'</dd>':'')+'<dt>E-mail</dt><dd><a href="mailto:'+esc(c.email)+'">'+esc(c.email)+'</a></dd><dt>Telefón</dt><dd><a href="tel:'+esc(c.phone.replace(/\s/g,''))+'">'+esc(c.phone)+'</a></dd>'+(c.address?'<dt>Adresa</dt><dd>'+esc(c.address)+'</dd>':'')+'</dl></section>';
    if(o.type==='objednavka'){
      h+='<section class="sec"><h3>Položky</h3><div class="lines">'+(o.itemsText?o.itemsText.split('; ').map(function(t){return '<div><span>'+esc(t)+'</span></div>';}).join(''):'')
        +(!o.itemsText?o.items.map(function(i){return '<div><span>'+i.qty+'× '+esc(i.name)+'</span><span class="num">'+eur(i.total)+'</span></div>';}).join(''):'')
        +'<div class="tot"><span>Spolu</span><span class="num">'+eur(o.total)+'</span></div></div></section>';
      h+='<section class="sec"><h3>Doprava</h3><dl class="kv"><dt>Spôsob</dt><dd>'+esc(o.shipLabel)+'</dd>'+(o.packeta?'<dt>Výdajné miesto</dt><dd>'+esc(o.packeta)+(o.packetaId?' <span class="muted">(ID '+esc(o.packetaId)+')</span>':'')+'</dd>':'')+(o.customerNote?'<dt>Poznámka</dt><dd>'+esc(o.customerNote)+'</dd>':'')+'</dl></section>';
    } else if(v){
      h+='<section class="sec"><h3>Poukaz</h3><dl class="kv"><dt>Kód</dt><dd class="code">'+esc(v.code||'nevydaný')+'</dd><dt>Hodnota</dt><dd>'+v.amount+' €</dd><dt>Platí do</dt><dd>'+esc(v.until?v.until.split('-').reverse().map(Number).join('. '):'—')+'</dd><dt>Pre</dt><dd>'+esc(v.recipient||'—')+'</dd><dt>Stav</dt><dd>'+(v.used?'Uplatnený':'Neuplatnený')+'</dd><dt>E-mail</dt><dd>'+(v.mailed?'Odoslaný':'Neodoslaný (skontroluj Brevo)')+'</dd></dl></section>';
    }
    if(o.pi){
      h+='<section class="sec"><h3>Interné</h3>'+(o.type==='objednavka'?'<label class="muted" for="trk">Sledovanie zásielky alebo termín inštalácie</label><input id="trk" data-trk value="'+esc(o.tracking)+'" placeholder="napr. Z 123 4567 890 alebo 12. 12. o 10:00">':'')
        +'<label class="muted" for="nt">Interná poznámka (zákazník ju nevidí)</label><textarea id="nt" rows="3" data-nt>'+esc(o.note)+'</textarea><div class="save-row"><button class="adm-btn primary" data-save>Uložiť</button><span class="ok" data-saved hidden>Uložené</span></div></section>';
    }
    h+='</div></aside>';
    document.body.insertAdjacentHTML('beforeend',h);
    var dr=$('.drawer');
    document.querySelectorAll('[data-close]').forEach(function(b){b.onclick=closeDetail;});
    if(!keep) ($('[data-close]',dr)||dr).focus();
    function save(extra){
      var body=Object.assign({pi:o.pi},extra||{});
      var t=$('[data-trk]',dr), n=$('[data-nt]',dr);
      if(!extra){ if(t) body.sledovanie=t.value; if(n) body.poznamka=n.value; }
      return api('order',{method:'POST',body:JSON.stringify(body)}).then(function(r){
        o.state=r.stav; o.stateChanged=r.stav_zmena; o.tracking=r.sledovanie; o.note=r.poznamka;
        var s=$('[data-saved]',dr); if(s){s.hidden=false;setTimeout(function(){s.hidden=true;},1800);}
        return r;
      });
    }
    dr.querySelectorAll('[data-st]').forEach(function(b){b.onclick=function(){
      var s=b.dataset.st; if(s==='zrusena'&&!confirm('Označiť objednávku ako zrušenú? Peniaze sa tým nevracajú, refundáciu urobíš v Stripe.')) return;
      var mb=$('[data-mail]',dr), wantMail=mb&&mb.checked&&s!=='nova';
      if(wantMail&&s==='odoslana'&&o.ship!=='pickup'){ var t=$('[data-trk]',dr); if(t&&!t.value.trim()&&!confirm(o.ship==='install'?'Do e-mailu nepôjde termín, pole „Sledovanie / termín“ je prázdne. Pokračovať?':'Do e-mailu nepôjde číslo zásielky, pole je prázdne. Pokračovať?')) return; }
      dr.querySelectorAll('[data-st]').forEach(function(x){x.disabled=true;});
      var t2=$('[data-trk]',dr), extra={stav:s,mail:wantMail}; if(t2) extra.sledovanie=t2.value;
      save(extra).then(function(r){ if(r&&r.mail){ o.mailed=o.mailed||{}; if(r.mail.ok) o.mailed[s]=new Date().toISOString(); } render(); if(r&&r.mail&&!r.mail.ok) alert('Stav je uložený, ale e-mail sa neodoslal: '+r.mail.error); }).catch(function(x){alert(x.message);dr.querySelectorAll('[data-st]').forEach(function(y){y.disabled=false;});});
    };});
    var rs=$('[data-resend]',dr); if(rs) rs.onclick=function(){ if(!confirm('Poslať zákazníkovi potvrdenie objednávky znova?')) return; rs.disabled=true;
      api('confirm',{method:'POST',body:JSON.stringify({id:o.id,force:true})}).then(function(r){ alert(r.status==='sent'?'Potvrdenie odoslané.':(r.status==='failed'?'Neodoslané: '+(r.error||'chyba'):'Nič na odoslanie.')); if(r.status==='sent'){o.mailed=o.mailed||{};o.mailed.potvrdenie=new Date().toISOString();render();} }).catch(function(x){alert(x.message);}).finally(function(){rs.disabled=false;}); };
    var sv=$('[data-save]',dr); if(sv) sv.onclick=function(){sv.disabled=true;save().then(function(){sv.disabled=false;}).catch(function(x){sv.disabled=false;alert(x.message);});};
  }

  document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&state.open) closeDetail(); });
  load();
})();
