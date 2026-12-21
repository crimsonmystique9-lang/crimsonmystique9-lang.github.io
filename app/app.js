/* FortFlix.io Web App */
(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}

/* ---------------- tabs ---------------- */
var TABS=['home','updates','codes','vidme','downloads'];
function show(tab,scroll){
  if(TABS.indexOf(tab)<0) tab='home';
  $$('.view').forEach(function(v){v.classList.toggle('on',v.getAttribute('data-view')===tab)});
  $$('[data-tab]').forEach(function(a){var on=a.getAttribute('data-tab')===tab;a.classList.toggle('on',on);if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  if(scroll!==false) window.scrollTo(0,0);
}
function fromHash(){show((location.hash||'#home').slice(1))}
window.addEventListener('hashchange',fromHash);
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var t=a.getAttribute('href').slice(1);if(TABS.indexOf(t)<0)return;if(location.hash==='#'+t){e.preventDefault();show(t)}});
fromHash();

/* ---------------- toast + copy ---------------- */
var toastT; function toast(m){var t=$('#toast');t.textContent=m;t.classList.add('show');clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove('show')},1600)}
function copyText(text,btn){
  var done=function(){if(btn){var o=btn.getAttribute('data-label')||btn.textContent;btn.setAttribute('data-label',o);btn.textContent='Copied!';btn.classList.add('ok');setTimeout(function(){btn.textContent=o;btn.classList.remove('ok')},1600)}toast('Copied '+text)};
  var fb=function(){var ta=document.createElement('textarea');ta.value=text;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();ta.setSelectionRange(0,text.length);try{document.execCommand('copy')}catch(x){}ta.remove();done()};
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(done,fb)}else fb();
}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.copy');if(b)copyText(b.getAttribute('data-code'),b)});

/* ---------------- install ---------------- */
var deferred=null, installed=false;
function isStandalone(){return (window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true}
function helpHTML(){
  var ua=navigator.userAgent||'';
  var android=/android/i.test(ua)||(/linux/i.test(navigator.platform||'')&&navigator.maxTouchPoints>1&&!/windows/i.test(ua));
  if(/iphone|ipad|ipod/i.test(ua)) return '<b>Install on iPhone / iPad</b><ol><li>Open this page in <b>Safari</b>.</li><li>Tap the <b>Share</b> button.</li><li>Tap <b>Add to Home Screen</b>, then <b>Add</b>.</li></ol>';
  if(android) return '<b>Install on Android (Chrome)</b><ol><li>Tap the <b>⋮</b> menu in the top-right corner of Chrome.</li><li>Tap <b>Add to Home screen</b> (or <b>Install app</b>).</li><li>Tap <b>Install</b>. FortFlix shows up with your apps.</li></ol>';
  return '<b>Install on computer</b><ol><li>In Chrome or Edge, click the <b>install</b> icon at the right side of the address bar.</li><li>Or open the browser menu and choose <b>Install FortFlix.io Web App</b> / <b>Save and share › Install</b>.</li></ol>';
}
function refreshInstall(){
  var mini=$('#installMini');
  if(installed||isStandalone()){mini.hidden=true;$$('#installBtn,#installBtn2').forEach(function(b){b.textContent='✓ Installed';b.disabled=true});return}
  mini.hidden=false;
}
function doInstall(){
  if(deferred){var p=deferred;deferred=null;p.prompt();p.userChoice.then(function(c){if(c&&c.outcome==='accepted'){installed=true}refreshInstall()}).catch(function(){});return}
  var h=$('#installHelp');
  if(!$('#view-home').classList.contains('on')){location.hash='#home'}
  h.innerHTML=helpHTML();h.hidden=false;$('#installCard').scrollIntoView({block:'center'});
}
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;refreshInstall()});
window.addEventListener('appinstalled',function(){installed=true;deferred=null;refreshInstall();toast('FortFlix Web App installed')});
['#installBtn','#installBtn2','#installMini'].forEach(function(s){var b=$(s);if(b)b.addEventListener('click',doInstall)});
refreshInstall();

/* ---------------- dates (New York) ---------------- */
function nyDate(t){return new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(t||new Date())}
function dec(x,live){var k='FFIO'+(live||''),b=atob(x),o='';for(var i=0;i<b.length;i++)o+=String.fromCharCode(b.charCodeAt(i)^k.charCodeAt(i%k.length));return o}
function fmtDay(d){var p=d.split('-');return new Date(Date.UTC(+p[0],p[1]-1,+p[2],12)).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'})}

/* ---------------- codes ---------------- */
/* Season 3 codes: src/js/70a_s3_core.js S3_CODES (always active) */
var S3_CODES=[
  ['SEASON3','500 Battle Bucks (Season 3 Welcome!)'],
  ['ALIENSUMMER','5 Vouchers (Alien Summer!)'],
  ['CRIMSONFLAME','Crimson Flame Outfit'],
  ['SILENTONE','Alien Summer Wave Wrap'],
  ['CRASHSITE','350 Battle Bucks (Crash Site!)'],
  ['SUMMERBEACH','3 Vouchers (Sunshore Beach!)'],
  ['SUNNY','250 Battle Bucks (Sunny Secret!)'],
  ['HARKUM','4 Vouchers (Harkum Heights!)']
];
/* Always-active promo codes unlocked on or before today: src/js/32a_codes.js + 38c_miccodes.js */
var EVERGREEN=[
  ['FROSTFALL','1,000 Battle Bucks + Frost Cheer'],['ICEBREAKER','1,500 Battle Bucks'],['ROBOSPACE','1,000 Battle Bucks'],
  ['FROSTLANE','750 Battle Bucks'],['SNOWDAY','500 Battle Bucks'],['POWDERPASS','750 Battle Bucks'],['MAPDROP','800 Battle Bucks'],
  ['TYCOONCASH','1,200 Battle Bucks'],['RIMEWRAITH','500 Battle Bucks + 1,000 XP'],['SKYREACH','2,000 XP'],['GLINTDEEP','1,500 XP'],
  ['PINEPUNCH','1,000 XP'],['PILLARHOP','1,000 XP'],['ADVENTUREON','1,500 XP'],['GIFTSTACK','3 Vouchers'],
  ['LIVEFLIP','1,000 Battle Bucks (stream drop)'],['GONEXT','2,500 XP (stream drop)'],['WATCHDROP','+5% XP Boost (stream drop)'],
  ['MICMINUTES','1,000 Battle Bucks'],['HANGTIME','2,000 XP'],['SKYSTACK','750 Battle Bucks + 1,000 XP'],['NEVERDOWN','2,500 XP'],['TOYBOX','2 Vouchers'],
  ['RIMERESCUE','2,500 Battle Bucks + 1,500 XP (Winterbell Ch.4)']
];
function codeCard(code,reward,st,label){
  return '<div class="code"><div class="t">'+(st?'<span class="st '+st+'">'+esc(label)+'</span><br>':'')+'<code>'+esc(code)+'</code><small>'+esc(reward)+'</small></div><button class="copy" type="button" data-code="'+esc(code)+'" aria-label="Copy code '+esc(code)+'">Copy</button></div>';
}
$('#codesS3').innerHTML=S3_CODES.map(function(c){return codeCard(c[0],c[1],'on','SEASON 3')}).join('');
$('#codesEvergreen').innerHTML=EVERGREEN.map(function(c){return codeCard(c[0],c[1],'on','ACTIVE')}).join('');

var codesData=null;
function renderCodes(){
  if(!codesData)return;
  var t=nyDate(), live=[], last=[];
  (codesData.codes||[]).forEach(function(c){
    var L=c.live,U=c.until||L;
    if(!L) live.push({code:c.code||dec(c.x,L),r:c.r});
    else if(t===L) live.push({code:dec(c.x,L),r:c.r});
    else if(t>L&&t<=U) last.push({code:dec(c.x,L),r:c.r});
  });
  $('#codesDate').textContent='· '+fmtDay(t);
  $('#codesLive').innerHTML=live.length?live.map(function(c){return codeCard(c.code,c.r,'live','LIVE TODAY')}).join(''):'<p class="muted">No daily codes are live right now. Season 3 codes below still work.</p>';
  $('#codesReclaimWrap').hidden=!last.length;
  $('#codesReclaim').innerHTML=last.map(function(c){return codeCard(c.code,c.r,'last','RECLAIM DAY · last chance')}).join('');
  var home=live.slice(0,4);
  $('#homeCodes').innerHTML=home.length?home.map(function(c){return codeCard(c.code,c.r,'live','LIVE TODAY')}).join(''):S3_CODES.slice(0,2).map(function(c){return codeCard(c[0],c[1],'on','SEASON 3')}).join('');
}
fetch('/codes.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(d){codesData=d;renderCodes();setInterval(renderCodes,60000)}).catch(function(){
  $('#codesLive').innerHTML='<p class="muted">Codes could not load. Season 3 codes below still work.</p>';
  $('#homeCodes').innerHTML=S3_CODES.slice(0,2).map(function(c){return codeCard(c[0],c[1],'on','SEASON 3')}).join('');
});

/* ---------------- releases / downloads / patch notes ---------------- */
var BAN=/\b(dev(eloper)?|co-?owner|stashx|roblox|password|anti-?cheat|ban(ned|s)?|admin|tuxxy|cheat)\b/i;
function relLinks(r){
  var A=r.assets||{}, names=Object.keys(A);
  var pick=function(rx,skip){for(var i=0;i<names.length;i++){if(rx.test(names[i])&&!(skip&&skip.test(names[i])))return A[names[i]]}return null};
  var tag=r.tag||('v'+r.version), base='https://github.com/crimsonmystique9-lang/crimsonmystique9-lang.github.io/releases/download/'+tag+'/';
  return {
    apk: r.apk||pick(/\.apk$/i,/test/i)||(tag?base+'FortFlix-io-'+tag+'.apk':null),
    win: r.windows||pick(/windows.*\.zip$/i)||(tag?base+'FortFlix-io-Windows-'+tag+'.zip':null),
    ios: r.ios_web||pick(/ios.*\.zip$/i)||(tag?base+'FortFlix-io-iOS-Web-'+tag+'.zip':null),
    test: r.test_apk||pick(/test.*\.apk$/i)||null
  };
}
function relNotes(r){
  var src=r.body||r.notes||'';
  src=src.split(/\n\s*(how to install|downloads?:)/i)[0];
  var lines=src.split('\n').map(function(s){return s.replace(/^[\s\-*•#]+/,'').trim()}).filter(function(s){return s&&!/^(season:|fortflix\.io v[\d.]+\s*[—–-]?\s*$)/i.test(s)&&!BAN.test(s)});
  if(lines.length===1&&lines[0].length>160){lines=lines[0].split(/;\s+|\),\s+(?=[a-z])/i).map(function(s,i,a){s=s.trim();if(/\($/.test(s))s=s;return s.charAt(0).toUpperCase()+s.slice(1)})}
  if(!lines.length&&r.title) lines=[r.title];
  return lines.slice(0,8);
}
function relDate(r){try{return new Date(r.date.length===10?r.date+'T12:00:00-05:00':r.date).toLocaleDateString('en-US',{timeZone:'America/New_York',month:'short',day:'numeric',year:'numeric'})}catch(e){return r.date||''}}
fetch('/data/releases.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(rs){
  if(!rs||!rs.length)return;
  var L=rs[0], m=relLinks(L);
  $$('.ver').forEach(function(e){e.textContent=L.tag});
  if(m.apk)$('#dlApk').href=m.apk; if(m.win)$('#dlWin').href=m.win; if(m.ios)$('#dlIos').href=m.ios;
  if(m.test)$('#dlTest').href=m.test; else $('#dlTest').hidden=true;
  var h='';
  rs.slice(0,8).forEach(function(r,i){
    var title=(r.title||r.name||'').replace(/^FortFlix\.io\s*/,'');
    var notes=relNotes(r);
    h+='<article class="rel'+(i===0?' latest':'')+'"><h3>'+esc(r.tag)+(title&&title!==r.tag?': '+esc(title.replace(/^v[\d.]+\s*[—–:-]?\s*/,'')):'')+'</h3><time>'+esc(relDate(r))+'</time>'+(notes.length?'<ul>'+notes.map(function(n){return '<li>'+esc(n)+'</li>'}).join('')+'</ul>':'')+'</article>';
  });
  $('#patchList').innerHTML=h;
}).catch(function(){$('#patchList').innerHTML='<p class="muted">Patch notes could not load. <a href="/patch-notes/">Open patch notes</a>.</p>'});

/* ---------------- Vid.me collab (from vidme-collab-config.js) ---------------- */
(function(){
  var C=window.VIDME_COLLAB; if(!C)return;
  var root=document.documentElement, col=C.colors||{};
  if(col.primary)root.style.setProperty('--vid-a',col.primary);
  if(col.secondary)root.style.setProperty('--vid-b',col.secondary);
  if(col.bannerFrom)root.style.setProperty('--vid-bg1',col.bannerFrom);
  if(col.bannerTo)root.style.setProperty('--vid-bg2',col.bannerTo);
  if(col.slate)root.style.setProperty('--vid-slate',col.slate);
  if(col.sky)root.style.setProperty('--vid-sky',col.sky);
  if(col.gold)root.style.setProperty('--vid-gold',col.gold);
  if(col.live)root.style.setProperty('--vid-live',col.live);
  if(C.brand&&C.brand.partnerShort)$('#vmShort').textContent=C.brand.partnerShort;
  $('#collabTitle').textContent=C.title||'';
  $('#collabTagline').textContent=C.tagline||'';
  var live=C.status==='live';
  $('#collabStatus').textContent=live?'LIVE NOW':'COMING SOON';
  $('#collabStatus').classList.toggle('is-live',live);
  $('#collabNotice').textContent=(C.statusText&&C.statusText[C.status])||'';
  function codeBox(code,label,small){
    return '<div class="code"><div class="t"><span class="st '+(live?'live':'soon')+'">'+esc(label)+'</span><br><code>'+esc(code)+'</code>'+(small?'<small>'+esc(small)+'</small>':'')+'</div><button class="copy" type="button" data-code="'+esc(code)+'" aria-label="Copy code '+esc(code)+'">Copy</button></div>';
  }
  var codes=C.codes||[];
  $('#collabRewards').innerHTML=(C.rewards||[]).map(function(r){
    return '<div class="reward"><div class="preview" aria-hidden="true">'+esc(r.icon||'🎁')+'</div><div class="kind">Exclusive '+esc(r.kind||'Reward')+'</div><div class="rname">'+esc(r.reward||'')+'</div>'+(r.blurb?'<p class="small muted">'+esc(r.blurb)+'</p>':'')+
      (codes.length?'<p class="unlockby">Unlocked by <b>'+codes.map(function(c){return esc(c.code)}).join('</b> or <b>')+'</b></p>':(r.code?codeBox(r.code,live?'LIVE':'PROMO CODE'):''))+'</div>';
  }).join('');
  var cw=$('#collabCodes');
  if(cw){ if(codes.length){cw.innerHTML='<h2>Vid.me collab codes</h2><p class="small muted">Either code unlocks both rewards.</p><div class="codes">'+codes.map(function(c){return codeBox(c.code,(live?'LIVE · ':'')+(c.label||'Promo code').toUpperCase(),c.unlocks)}).join('')+'</div>'} else cw.innerHTML='' }
  $('#collabSteps').innerHTML=(C.howTo||[]).map(function(s){return '<li>'+esc(s)+'</li>'}).join('');
  if(C.partnerUrl){var l=$('#collabLink');l.hidden=false;l.querySelector('a').href=C.partnerUrl}
})();

/* ---------------- service worker ---------------- */
if('serviceWorker' in navigator){
  window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
}
function net(){var o=$('#offlineState');if(o)o.textContent=navigator.onLine?'':'Offline mode · showing saved pages'}
window.addEventListener('online',net);window.addEventListener('offline',net);net();
})();
