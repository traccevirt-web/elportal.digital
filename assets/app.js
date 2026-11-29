const CFG=window.PORTAL_CONFIG||{};
const BASE=document.body.dataset.base??'../';
const CITIES={
 ixtapa:{n:'Ixtapa',tag:'Ixtapa-Zihuatanejo, Gro.',lat:17.67,lon:-101.65,sub:'DE·IXTAPA'},
 acapulco:{n:'Acapulco',tag:'Acapulco, Gro.',lat:16.85,lon:-99.88,sub:'DE·ACAPULCO'},
 lzc:{n:'Lázaro Cárdenas',tag:'Lázaro Cárdenas, Mich.',lat:17.96,lon:-102.2,sub:'LZC'}};
const CATS=[['local','Noticias locales'],['nacional','Noticias nacionales'],['internacional','Noticias internacionales'],['ia','Inteligencia Artificial'],['tecnologia','Avances tecnológicos'],['ciberseguridad','Ciberseguridad'],['sabias','¿Sabías que?'],['tips','Consejos y tips'],['turismo','Turismo']];
const $=(s,r=document)=>r.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const sb=(CFG.url&&window.supabase)?supabase.createClient(CFG.url,CFG.key):null;
async function get(t,city,fn){
 if(!sb)return (window.DEMO?.[t]||[]).filter(r=>!city||!r.city_id||r.city_id===city);
 let q=sb.from(t).select('*');if(city)q=q.or(`city_id.eq.${city},city_id.is.null`);if(fn)q=fn(q);
 const {data,error}=await q;if(error)console.warn(t,error.message);return data||[];}
// REGLA: manual primero, luego prioridad, luego fecha
const sortNews=a=>[...a].sort((x,y)=>(+!!y.is_manual-+!!x.is_manual)||((y.priority||0)-(x.priority||0))||(new Date(y.published_at)-new Date(x.published_at)));
const logo=c=>`<a class="lg" href="${BASE}${c}/"><b>P<u></u>rtal</b><i>${CITIES[c].sub}</i></a>`;
const bizUrl=(c,b)=>`${BASE}negocio.html?c=${c}&b=${encodeURIComponent(b.slug)}`;
const artUrl=(c,a)=>a.is_manual?`${BASE}nota.html?c=${c}&id=${a.id}`:(a.source_url||'#');
function slot(name,ads,cls){
 const a=ads.find(x=>x.slot===name&&x.active!==false);
 const inner=a?`<a href="${esc(a.link)}" target="_blank" rel="sponsored noopener"><img src="${esc(a.image)}" alt="${esc(a.title)}"></a>`
  :CFG.adsense?`<ins class="adsbygoogle" style="display:block;width:100%" data-ad-client="${CFG.adsense}" data-ad-slot="${CFG.adslots?.[name]||''}" data-ad-format="auto"></ins>`
  :`<span>Espacio publicitario · ${name}</span>`;
 return `<div class="ad ${cls}">${inner}</div>`;}
function itemHTML(c,a){return `<a class="it" href="${esc(artUrl(c,a))}" ${a.is_manual?'':'target="_blank" rel="noopener"'}><img loading="lazy" src="${esc(a.image)}" alt=""><span><b>${esc(a.title)}</b><small>${a.is_manual?'<span class="tag man">Redacción</span> ':''}${esc(a.source_name||'')} · ${new Date(a.published_at).toLocaleDateString('es-MX')}</small></span></a>`;}
function bizCard(c,b){return `<a class="bz" href="${bizUrl(c,b)}"><div class="ph" style="background-image:url('${esc(b.cover)}')"><div class="lgo" style="background-image:url('${esc(b.logo)}')"></div></div><div class="in"><h4>${esc(b.name)}</h4><small>📍 ${esc(b.address)}</small><small>🕒 ${esc(b.hours)}</small><small>📞 ${esc(b.phone)}</small></div></a>`;}
async function weather(c){
 const k=CITIES[c];try{
  const r=await (await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${k.lat}&longitude=${k.lon}&current=temperature_2m,relative_humidity_2m&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=4`)).json();
  const d=r.daily;return `<div class="wx">☀️ ${Math.round(r.current.temperature_2m)}°C</div><small>${k.tag} · Humedad ${r.current.relative_humidity_2m}%</small><div class="days">${d.time.map((t,i)=>`<div>${new Date(t+'T12:00').toLocaleDateString('es-MX',{weekday:'short'})}<br><b>${Math.round(d.temperature_2m_max[i])}°</b> ${Math.round(d.temperature_2m_min[i])}°</div>`).join('')}</div>`;
 }catch(e){return '<small>Clima no disponible</small>';}}
async function home(c){
 const [arts,biz,promos,ads,events,imgs]=await Promise.all([get('articles',c),get('businesses',c),get('promotions',c),get('ads',c),get('events',c),get('business_images',null)]);
 const A=sortNews(arts.filter(a=>a.status!=='draft'));const by=k=>A.filter(a=>a.category===k);
 const locales=by('local'),hero=locales[0]||A[0],side=locales.slice(1,4);
 const bars=biz.filter(b=>b.category==='bar'&&b.active!==false).sort((a,b)=>(+!!b.featured)-(+!!a.featured));
 const other=biz.filter(b=>b.category!=='bar'&&b.active!==false);
 const ids=new Set(biz.map(b=>b.id));const gal=imgs.filter(i=>ids.has(i.business_id)).slice(0,8);
 const k=CITIES[c];const box=(key,n)=>`<section class="box" id="${key}"><h3>${CATS.find(x=>x[0]===key)[1]}</h3>${by(key).slice(0,n).map(a=>itemHTML(c,a)).join('')||'<small>Sin notas</small>'}</section>`;
 document.title=`Portal ${k.n}`;
 $('#app').innerHTML=`${sb?'':'<div class="demo">MODO DEMO · conecta Supabase en assets/config.js</div>'}
 <header class="top"><div class="wrap bar">${logo(c)}<div class="slogan">El portal de <em>${k.n}</em><br>Conectamos <em>personas, negocios e información</em></div>
 <div class="sw">${Object.keys(CITIES).map(x=>`<a class="${x===c?'on':''}" href="${BASE}${x}/">${x==='lzc'?'LZC':CITIES[x].n}</a>`).join('')}</div></div></header>
 <nav class="m"><div class="wrap"><a href="#top">Inicio</a><a href="#local">Noticias</a><a href="#sociales">Sociales</a><a href="#directorio">Directorio</a><a href="#eventos">Eventos</a><a href="#promos">Promociones</a><a href="#turismo">Turismo</a><a href="#clima">Clima</a><a href="#galerias">Galerías</a><a href="#ia">IA y Tecnología</a><a href="#ciberseguridad">Ciberseguridad</a></div></nav>
 <div class="wrap" id="top">${slot('top',ads,'lb')}
 <div class="grid g-hero">
  <a class="hero" style="background-image:url('${esc(hero?.image)}')" href="${esc(hero?artUrl(c,hero):'#')}"><div><span class="tag">${hero?.is_manual?'Destacada':'Local'}</span><h2>${esc(hero?.title)}</h2><small>${esc(hero?.subtitle)}</small></div></a>
  <div class="box">${side.map(a=>itemHTML(c,a)).join('')}</div>
  <div class="box" id="clima"><h3>Clima</h3><div id="wx">…</div></div>
  <div class="box promo" id="promos"><h3>Promociones</h3>${promos.slice(0,3).map(p=>`<p><b>${esc(p.title)}</b><br><small>${esc(p.body)}</small></p>`).join('')||'<small>Pronto</small>'}</div>
 </div>
 <div class="grid g-3">${['local','nacional','internacional'].map(x=>box(x,4)).join('')}</div>
 ${slot('mid',ads,'lb')}
 <section id="sociales"><div class="grid g-5">${bars.slice(0,10).map(b=>bizCard(c,b)).join('')}</div>
 <div class="box cta"><h3>Tu bar en Portal ${k.n}</h3><ul><li>Plan GRATIS: logo, 5 fotos, mapa, horarios, teléfono</li><li>Extras: promociones, reservaciones, WhatsApp, sitio web/redes, eventos, banners, popup</li></ul><a class="btn" href="mailto:contacto@tudominio.com?subject=Registro negocio ${k.n}">Registra tu negocio</a></div></section>
 <div class="grid g-3">${['ia','tecnologia','ciberseguridad'].map(x=>box(x,4)).join('')}</div>
 <div class="grid g-3">${['sabias','tips','turismo'].map(x=>box(x,3)).join('')}</div>
 <div class="grid g-3"><section class="box" id="eventos"><h3>Eventos</h3>${events.slice(0,5).map(e=>`<p><b>${esc(e.title)}</b><br><small>${new Date(e.starts_at).toLocaleString('es-MX',{dateStyle:'medium',timeStyle:'short'})}</small></p>`).join('')||'<small>Sin eventos</small>'}</section>
  <section class="box" id="directorio"><h3>Directorio comercial</h3>${other.slice(0,6).map(b=>`<p><a href="${bizUrl(c,b)}"><b>${esc(b.name)}</b></a><br><small>${esc(b.address)}</small></p>`).join('')||'<small>Registra tu negocio</small>'}</section>
  <div>${slot('side',ads,'rect')}</div></div>
 <section class="box" id="galerias"><h3>Galerías</h3><div class="gal">${gal.map(i=>`<img loading="lazy" src="${esc(i.url)}" alt="">`).join('')}</div></section>
 ${slot('bottom',ads,'lb')}</div>
 <footer><div class="wrap">Portales de México · Las notas automáticas muestran su fuente y enlazan al original. TRACCE VIRTUALE.</div></footer>`;
 $('#wx').innerHTML=await weather(c);
 if(CFG.adsense){const s=document.createElement('script');s.async=1;s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='+CFG.adsense;document.head.appendChild(s);document.querySelectorAll('.adsbygoogle').forEach(()=>{try{(window.adsbygoogle=window.adsbygoogle||[]).push({})}catch(e){}});}
}
if(document.body.dataset.city)home(document.body.dataset.city);
