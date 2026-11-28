#!/usr/bin/env python3
"""Genera las 3 paginas Luxury de sacoma.es (ES/EN/DE) en subir-todo/.
Plantilla de cabecera/pie/menu: las paginas guias-y-gastos (misma estructura que el resto del sitio).
Listado en vivo: API publica de fichas (v1/Properties), solo Venta y precio >= MIN_PRICE,
con la regla de promociones (3+ unidades -> solo la mas barata y la mas cara con flecha '+N ...').
Uso: python3 build_luxury.py   (luego: python3 patch_luxury_links.py y python3 ../stamp_versions.py)"""
import os,re,json
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','subir-todo')
MIN_PRICE=1200000
LANG={
 'es':dict(tpl='guias-y-gastos-sacoma.html',out='luxury-sacoma.html',lng='es-es',loc='es-ES',
   title='Luxury: villas y propiedades exclusivas en Mallorca desde 1.200.000 € | Sa Coma',
   desc='Selección de villas, áticos y propiedades singulares en Mallorca desde 1.200.000 €. Inmobiliaria Sa Coma, expertos desde 1988.',
   eyebrow='Colección privada · Mallorca',h1='Luxury',
   lead='Villas frente al mar, áticos y propiedades singulares en Mallorca. Una selección de inmuebles desde 1.200.000 €, elegida con el criterio de más de tres décadas en la isla.',
   from_='Desde',stat_n='propiedades',stat_from='desde',stat_to='hasta',
   all='Todas',sort='Ordenar',s_desc='Precio: de mayor a menor',s_asc='Precio: de menor a mayor',s_new='Novedades',
   bed='hab.',bath='baños',built='m² construidos',plot='m² parcela',ref='Ref.',more1='vivienda más en esta promoción',moreN='viviendas más en esta promoción',view='Ver promoción',
   excl='Exclusiva',newb='Obra nueva',sea='Vistas al mar',
   loading='Cargando la selección…',err='No hemos podido cargar el listado en este momento.',retry='Reintentar',allp='Ver todos los inmuebles',
   empty='No hay propiedades en esta categoría.',
   cta_h='¿Busca algo verdaderamente especial?',cta_p='Cuéntennos qué imaginan y les acompañamos en persona: visitas, información y negociación con total discreción.',
   wa='Contactar por WhatsApp',mail='Enviar email',note='Los precios no incluyen impuestos ni gastos de la compraventa.',
   dev='/detalles-de-la-promocion/',prop='/inmueble/',aria='Colección Luxury',
   wa_url='https://wa.me/34672312089?text=Hola%2C%20me%20gustar%C3%ADa%20recibir%20informaci%C3%B3n%20sobre%20propiedades%20Luxury.'),
 'en':dict(tpl='guides-and-costs-sacoma.html',out='luxury-properties-sacoma.html',lng='en-gb',loc='en-GB',
   title='Luxury: exclusive villas and properties in Mallorca from €1,200,000 | Sa Coma',
   desc='A selection of villas, penthouses and distinctive properties in Mallorca from €1,200,000. Inmobiliaria Sa Coma, experts since 1988.',
   eyebrow='Private collection · Mallorca',h1='Luxury',
   lead='Seafront villas, penthouses and distinctive properties in Mallorca. A selection of homes from €1,200,000, chosen with more than three decades of experience on the island.',
   from_='From',stat_n='properties',stat_from='from',stat_to='up to',
   all='All',sort='Sort',s_desc='Price: high to low',s_asc='Price: low to high',s_new='Newest',
   bed='bed',bath='bath',built='m² built',plot='m² plot',ref='Ref.',more1='more home in this development',moreN='more homes in this development',view='View development',
   excl='Exclusive',newb='New build',sea='Sea views',
   loading='Loading the selection…',err='We could not load the listing right now.',retry='Try again',allp='View all properties',
   empty='There are no properties in this category.',
   cta_h='Looking for something truly special?',cta_p='Tell us what you have in mind and we will accompany you in person: viewings, information and negotiation, with complete discretion.',
   wa='Contact via WhatsApp',mail='Send email',note='Prices do not include taxes or purchase costs.',
   dev='/en-gb/development-details/',prop='/en-gb/property/',aria='Luxury collection',
   wa_url='https://wa.me/34672312089?text=Hello%2C%20I%20would%20like%20information%20about%20Luxury%20properties.'),
 'de':dict(tpl='ratgeber-und-kosten-sacoma.html',out='luxus-immobilien-sacoma.html',lng='de-de',loc='de-DE',
   title='Luxury: exklusive Villen und Immobilien auf Mallorca ab 1.200.000 € | Sa Coma',
   desc='Eine Auswahl an Villen, Penthouses und besonderen Immobilien auf Mallorca ab 1.200.000 €. Inmobiliaria Sa Coma, Experten seit 1988.',
   eyebrow='Private Kollektion · Mallorca',h1='Luxury',
   lead='Villen in erster Meereslinie, Penthouses und besondere Immobilien auf Mallorca. Eine Auswahl ab 1.200.000 €, getroffen mit der Erfahrung von mehr als drei Jahrzehnten auf der Insel.',
   from_='Ab',stat_n='Immobilien',stat_from='ab',stat_to='bis',
   all='Alle',sort='Sortieren',s_desc='Preis: absteigend',s_asc='Preis: aufsteigend',s_new='Neueste',
   bed='Schlafz.',bath='Bäder',built='m² Wohnfläche',plot='m² Grundstück',ref='Ref.',more1='weitere Wohnung in diesem Projekt',moreN='weitere Wohnungen in diesem Projekt',view='Projekt ansehen',
   excl='Exklusiv',newb='Neubau',sea='Meerblick',
   loading='Die Auswahl wird geladen…',err='Die Liste konnte im Moment nicht geladen werden.',retry='Erneut versuchen',allp='Alle Immobilien ansehen',
   empty='In dieser Kategorie gibt es keine Immobilien.',
   cta_h='Sie suchen etwas ganz Besonderes?',cta_p='Erzählen Sie uns, was Ihnen vorschwebt, und wir begleiten Sie persönlich: Besichtigungen, Informationen und Verhandlung mit vollständiger Diskretion.',
   wa='Per WhatsApp kontaktieren',mail='E-Mail senden',note='Die Preise verstehen sich ohne Steuern und Kaufnebenkosten.',
   dev='/de-de/details-des-immobilienkomplexes/',prop='/de-de/immobilie/',aria='Luxury-Kollektion',
   wa_url='https://wa.me/34672312089?text=Hallo%2C%20ich%20h%C3%A4tte%20gern%20Informationen%20zu%20Luxury-Immobilien.'),
}
LUX_URL={k:'https://www.sacoma.es/'+v['out'] for k,v in LANG.items()}

CSS=r'''
:root{--lx-bg:#0a0a0b;--lx-bg2:#101012;--lx-card:#141416;--lx-gold:#c9a96e;--lx-gold2:#ead9b0;--lx-ivory:#f4efe6;--lx-mute:#a69f92;--lx-line:rgba(201,169,110,.26);--lx-serif:'Cormorant Garamond','Playfair Display',Georgia,'Times New Roman',serif}
body.lx{background:var(--lx-bg);color:var(--lx-ivory)}
body.lx .top{background:rgba(10,10,11,.92);border-bottom:1px solid var(--lx-line)}
body.lx .menu>li>a,body.lx .menu>li>button{color:var(--lx-ivory)}
body.lx .menu>li>a:hover,body.lx .menu>li>button:hover,body.lx .menu>li>a[aria-current]{color:var(--lx-gold)}
body.lx .sub{background:#111113;border-color:var(--lx-line);box-shadow:0 24px 50px -24px rgba(0,0,0,.8)}
body.lx .sub a,body.lx .drawer a,body.lx .drawer .dhome{color:var(--lx-ivory)}
body.lx .sub a:hover,body.lx .drawer a:hover{background:rgba(201,169,110,.1);color:var(--lx-gold)}
body.lx .sub a[aria-current],body.lx .drawer a[aria-current],body.lx .sub a.lux,body.lx .drawer a.lux{color:var(--lx-gold)}
body.lx .drawer{background:#0c0c0e;border-color:var(--lx-line)}
body.lx .drawer h4{color:var(--lx-gold)}
body.lx .burger{background:transparent;color:var(--lx-ivory);border-color:var(--lx-gold)}
body.lx .langs{border-color:var(--lx-line)}
body.lx .langs a{color:var(--lx-mute)}
body.lx .langs a[aria-current]{color:var(--lx-gold)}
body.lx footer{background:#070708;color:var(--lx-mute);border-top:1px solid var(--lx-line)}
body.lx footer .ftop{border-color:var(--lx-line)}
body.lx footer a:hover{color:var(--lx-gold)}
body.lx .bar{background:#0c0c0e!important;border-top:1px solid var(--lx-line)!important}
body.lx .bar a{color:var(--lx-ivory)!important}
.lx-wrap{width:min(1240px,100%);margin:0 auto;padding:0 var(--gutter)}
.lx-hero{position:relative;min-height:min(80vh,760px);display:grid;align-items:end;overflow:hidden;background:#050506}
.lx-hero .bgimg{position:absolute;inset:0;background:var(--himg,none) center/cover no-repeat;opacity:0;transform:scale(1.06);transition:opacity 1.6s ease,transform 9s ease;filter:saturate(.8) contrast(1.05)}
.lx-hero .bgimg.on{opacity:.5;transform:scale(1)}
.lx-hero::before{content:"";position:absolute;inset:0;z-index:1;background:radial-gradient(120% 90% at 20% 100%,rgba(201,169,110,.16),transparent 55%),linear-gradient(180deg,rgba(10,10,11,.7),rgba(10,10,11,.25) 38%,rgba(10,10,11,.88) 88%,var(--lx-bg))}
.lx-hero .in{position:relative;z-index:2;padding:130px var(--gutter) 70px}
.lx-eyebrow{display:flex;align-items:center;gap:16px;font-size:11.5px;font-weight:500;letter-spacing:.42em;text-transform:uppercase;color:var(--lx-gold)}
.lx-eyebrow::before{content:"";width:46px;height:1px;background:var(--lx-gold)}
.lx-h1{font-family:var(--lx-serif);font-weight:500;font-size:clamp(70px,12vw,168px);line-height:.9;letter-spacing:.05em;margin:22px 0 4px;background:linear-gradient(180deg,#fff4d6 0%,#d9bd85 48%,#9c7d44 100%);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;text-transform:uppercase}
.lx-lead{max-width:660px;margin:26px 0 0;font-size:clamp(16px,1.5vw,19px);font-weight:300;line-height:1.75;color:#d8d1c3}
.lx-from{display:inline-flex;align-items:baseline;gap:16px;margin-top:34px;padding:14px 26px;border:1px solid var(--lx-line);background:rgba(10,10,11,.55);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font-size:11.5px;letter-spacing:.3em;text-transform:uppercase;color:var(--lx-gold2)}
.lx-from b{font:500 clamp(24px,3vw,32px)/1 var(--lx-serif);letter-spacing:.04em;color:var(--lx-ivory);text-transform:none}
.lx-stats{border-top:1px solid var(--lx-line);border-bottom:1px solid var(--lx-line);background:var(--lx-bg2)}
.lx-stats .lx-wrap{display:grid;grid-template-columns:repeat(3,1fr)}
.lx-stat{padding:26px 10px;text-align:center;border-left:1px solid var(--lx-line)}
.lx-stat:first-child{border-left:0}
.lx-stat b{display:block;font:500 clamp(26px,3.2vw,40px)/1.1 var(--lx-serif);color:var(--lx-gold2);letter-spacing:.03em}
.lx-stat span{display:block;margin-top:6px;font-size:10.5px;letter-spacing:.3em;text-transform:uppercase;color:var(--lx-mute)}
.lx-sec{padding:64px 0 24px}
.lx-bar{display:flex;flex-wrap:wrap;gap:14px 22px;align-items:center;justify-content:space-between;margin-bottom:38px}
.lx-chips{display:flex;flex-wrap:wrap;gap:10px}
.lx-chip{appearance:none;background:transparent;color:var(--lx-ivory);border:1px solid var(--lx-line);padding:11px 20px;font:500 11.5px/1 var(--font);letter-spacing:.22em;text-transform:uppercase;cursor:pointer;transition:all .3s}
.lx-chip:hover{border-color:var(--lx-gold);color:var(--lx-gold2)}
.lx-chip[aria-pressed=true]{background:var(--lx-gold);border-color:var(--lx-gold);color:#0a0a0b}
.lx-chip i{font-style:normal;opacity:.6;margin-left:8px}
.lx-sort{display:flex;align-items:center;gap:12px;font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:var(--lx-mute)}
.lx-sort select{appearance:none;background:#111113 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23c9a96e' stroke-width='1.5'/%3E%3C/svg%3E") no-repeat right 14px center;color:var(--lx-ivory);border:1px solid var(--lx-line);padding:11px 38px 11px 16px;font:400 13px var(--font);letter-spacing:.04em;text-transform:none;cursor:pointer}
.lx-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:30px}
.lx-card{position:relative;display:flex;flex-direction:column;background:var(--lx-card);border:1px solid rgba(255,255,255,.06);overflow:hidden;transition:transform .5s cubic-bezier(.2,.7,.2,1),border-color .5s,box-shadow .5s}
.lx-card:hover{transform:translateY(-6px);border-color:var(--lx-gold);box-shadow:0 34px 60px -34px rgba(201,169,110,.45)}
.lx-link{display:flex;flex-direction:column;flex:1;color:inherit;text-decoration:none}
.lx-ph{position:relative;aspect-ratio:4/3;overflow:hidden;background:#1a1a1d}
.lx-ph img{width:100%;height:100%;object-fit:cover;transition:transform 1.4s cubic-bezier(.2,.7,.2,1);filter:saturate(.95)}
.lx-card:hover .lx-ph img{transform:scale(1.07)}
.lx-ph::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.18),transparent 30%,transparent 62%,rgba(10,10,11,.75))}
.lx-tag{position:absolute;top:0;left:0;z-index:2;background:var(--lx-gold);color:#0a0a0b;padding:8px 14px;font:600 10px/1 var(--font);letter-spacing:.24em;text-transform:uppercase}
.lx-ref{position:absolute;right:14px;top:14px;z-index:2;font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.7)}
.lx-bd{display:flex;flex-direction:column;gap:9px;padding:24px 26px 26px;flex:1}
.lx-loc{font-size:10.5px;font-weight:500;letter-spacing:.3em;text-transform:uppercase;color:var(--lx-gold)}
.lx-t{margin:0;font:500 clamp(22px,2vw,27px)/1.18 var(--lx-serif);color:var(--lx-ivory);letter-spacing:.01em}
.lx-sp{display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:auto;padding-top:14px;border-top:1px solid rgba(255,255,255,.08);font-size:12.5px;color:var(--lx-mute)}
.lx-sp span b{font-weight:500;color:var(--lx-ivory)}
.lx-pr{margin-top:6px;font:500 clamp(28px,2.6vw,34px)/1 var(--lx-serif);letter-spacing:.02em;color:var(--lx-gold2)}
.lx-more{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:15px 26px;border-top:1px solid var(--lx-line);background:rgba(201,169,110,.07);color:var(--lx-gold2);font-size:12.5px;text-decoration:none;transition:background .3s}
.lx-more:hover{background:rgba(201,169,110,.17)}
.lx-more b{font-weight:600;letter-spacing:.18em;text-transform:uppercase;font-size:10.5px;color:var(--lx-gold);white-space:nowrap}
.lx-sk{pointer-events:none}
.lx-sk .lx-ph,.lx-sk .lx-bd i{background:linear-gradient(100deg,#17171a 30%,#232327 50%,#17171a 70%);background-size:220% 100%;animation:lxsh 1.4s linear infinite}
.lx-sk .lx-bd i{display:block;height:14px;border-radius:2px}
@keyframes lxsh{to{background-position:-120% 0}}
.lx-msg{grid-column:1/-1;text-align:center;padding:60px 20px;color:var(--lx-mute);font-size:16px}
.lx-msg a,.lx-msg button{color:var(--lx-gold);margin:0 8px;background:none;border:0;font:inherit;text-decoration:underline;cursor:pointer}
.lx-cta{margin-top:72px;padding:84px 0;text-align:center;background:radial-gradient(70% 120% at 50% 0%,rgba(201,169,110,.14),transparent 60%),var(--lx-bg2);border-top:1px solid var(--lx-line)}
.lx-cta h2{font:500 clamp(32px,4.6vw,56px)/1.1 var(--lx-serif);margin:0 auto;max-width:760px;color:var(--lx-ivory);letter-spacing:.01em}
.lx-cta p{max-width:620px;margin:20px auto 0;color:#cfc8ba;font-size:16.5px;font-weight:300;line-height:1.75}
.lx-ctas{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin-top:38px}
.lx-btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;padding:0 34px;border:1px solid var(--lx-gold);color:var(--lx-gold2);text-decoration:none;font:500 12px/1 var(--font);letter-spacing:.24em;text-transform:uppercase;transition:all .3s}
.lx-btn:hover{background:var(--lx-gold);color:#0a0a0b}
.lx-btn.pri{background:var(--lx-gold);color:#0a0a0b}
.lx-btn.pri:hover{background:var(--lx-gold2)}
.lx-btn svg{width:18px;height:18px}
.lx-note{margin:30px auto 0;max-width:640px;font-size:12px;color:var(--lx-mute);letter-spacing:.04em}
@media (max-width:1000px){.lx-grid{grid-template-columns:repeat(2,1fr);gap:22px}}
@media (max-width:640px){.lx-grid{grid-template-columns:1fr}.lx-hero .in{padding:96px var(--gutter) 52px}.lx-stat{padding:20px 4px}.lx-stat span{letter-spacing:.16em;font-size:9.5px}.lx-bd{padding:20px}.lx-more{padding:14px 20px}.lx-sort{width:100%;justify-content:space-between}.lx-sort select{flex:1}.lx-from{padding:12px 16px;letter-spacing:.2em}}
'''

JS=r'''(function(){
var C=__CFG__;var G=document.getElementById("lx-grid"),CH=document.getElementById("lx-chips"),SO=document.getElementById("lx-sort");
var ALL=[],cat="*",fmt=new Intl.NumberFormat(C.loc,{style:"currency",currency:"EUR",maximumFractionDigits:0});
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function slug(s){return(s||"x").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"")||"x"}
function price(o){try{return o.PropertyBusiness[0].Prices[0].PriceValue||0}catch(e){return 0}}
function sale(o){try{return o.PropertyBusiness[0].BusinessID===1}catch(e){return false}}
function img(o,w){var u=(o.Images&&o.Images[0]&&(o.Images[0].Thumbnail||o.Images[0].Original))||o.Thumbnail||"";return u.replace(/\/Z\d+x\d+\//,"/Z"+(w||"1024x768")+"/OAYES/")}
function tagOf(o){var n=((o.Tags||[]).map(function(t){return String(t.Name||"").toUpperCase()}));var s=n.join("|");if(/EXCLUSIV/.test(s))return C.excl;if(/OBRA NUEVA|NEUBAU|NEW BUILD/.test(s))return C.newb;if(/VISTAS AL MAR|SEA VIEW|MEERBLICK/.test(s))return C.sea;return""}
function frame(){return new Promise(function(res,rej){var f=document.createElement("iframe");f.src=C.src;f.setAttribute("aria-hidden","true");f.tabIndex=-1;f.title="";f.style.cssText="position:absolute;width:1200px;height:800px;left:-9999px;top:0;border:0;visibility:hidden";document.body.appendChild(f);var n=0,t=setInterval(function(){try{var w=f.contentWindow;if(w&&w.__slP&&w.__slP.Properties){clearInterval(t);var p=w.__slP.Properties;setTimeout(function(){if(f.parentNode)f.parentNode.removeChild(f)},400);res(p);return}}catch(e){}if(++n>300){clearInterval(t);if(f.parentNode)f.parentNode.removeChild(f);rej(new Error("timeout"))}},150)})}
function load(){G.innerHTML=skel();return frame().then(function(p){ALL=p.filter(function(o){return sale(o)&&price(o)>=C.min});build()}).catch(function(){G.innerHTML='<p class="lx-msg">'+esc(C.err)+'<br><br><button type="button" id="lx-retry">'+esc(C.retry)+'</button><a href="'+C.allurl+'">'+esc(C.allp)+'</a></p>';var b=document.getElementById("lx-retry");if(b)b.onclick=load})}
function skel(){var s="";for(var i=0;i<6;i++)s+='<div class="lx-card lx-sk"><div class="lx-ph"></div><div class="lx-bd"><i style="width:40%"></i><i style="width:85%;height:22px"></i><i style="width:60%"></i></div></div>';return s}
function group(list){var by={},out=[];list.forEach(function(o){if(o.DevelopmentID){(by[o.DevelopmentID]=by[o.DevelopmentID]||[]).push(o)}});var drop={},more={};Object.keys(by).forEach(function(k){var g=by[k];if(g.length<3)return;var lo=g[0],hi=g[0];g.forEach(function(x){if(price(x)<price(lo))lo=x;if(price(x)>price(hi))hi=x});if(lo===hi)hi=g.filter(function(x){return x!==lo})[0];g.forEach(function(x){if(x!==lo&&x!==hi)drop[x.ID]=1});more[lo.ID]=more[hi.ID]={n:g.length-2,k:k,name:g[0].DevelopmentName}});
 return {items:list.filter(function(o){return!drop[o.ID]}),more:more}}
function cats(items){var m={};items.forEach(function(o){var t=o.Type||"";if(t)m[t]=(m[t]||0)+1});return Object.keys(m).sort(function(a,b){return m[b]-m[a]}).map(function(t){return[t,m[t]]})}
function card(o,more){var p=price(o),loc=[o.Parish,o.Municipality].filter(Boolean);if(loc.length===2&&loc[0]===loc[1])loc.pop();var sp=[];if(o.Rooms)sp.push("<span><b>"+o.Rooms+"</b> "+C.bed+"</span>");if(o.Bathrooms)sp.push("<span><b>"+o.Bathrooms+"</b> "+C.bath+"</span>");var ar=o.GrossArea||o.NetArea;if(ar)sp.push("<span><b>"+Math.round(ar).toLocaleString(C.loc)+"</b> "+C.built+"</span>");if(o.LandArea&&o.LandArea>0)sp.push("<span><b>"+Math.round(o.LandArea).toLocaleString(C.loc)+"</b> "+C.plot+"</span>");
 var tg=tagOf(o),href=C.prop+o.ID,m=more[o.ID];
 return '<article class="lx-card"><a class="lx-link" href="'+href+'">'+'<div class="lx-ph"><img loading="lazy" decoding="async" alt="'+esc(o.Title)+'" src="'+esc(img(o))+'">'+(tg?'<span class="lx-tag">'+esc(tg)+'</span>':'')+'<span class="lx-ref">'+C.ref+" "+esc(o.Reference)+'</span></div><div class="lx-bd"><span class="lx-loc">'+esc(loc.join(" · "))+'</span><h3 class="lx-t">'+esc(o.Title)+'</h3><div class="lx-sp">'+sp.join("")+'</div><div class="lx-pr">'+fmt.format(p)+'</div></div></a>'+(m?'<a class="lx-more" href="'+C.dev+slug(m.name)+"/"+m.k+'"><span>+'+m.n+" "+(m.n===1?C.more1:C.moreN)+'</span><b>'+C.view+' →</b></a>':'')+'</article>'}
function build(){var g=group(ALL),items=g.items,cs=cats(items);CH.innerHTML='<button type="button" class="lx-chip" data-c="*" aria-pressed="'+(cat==="*")+'">'+C.all+'<i>'+items.length+'</i></button>'+cs.map(function(c){return '<button type="button" class="lx-chip" data-c="'+esc(c[0])+'" aria-pressed="'+(cat===c[0])+'">'+esc(c[0])+'<i>'+c[1]+'</i></button>'}).join("");
 var pr=ALL.map(price).sort(function(a,b){return a-b});var set=function(i,v){var e=document.getElementById(i);if(e)e.textContent=v};set("lx-n",ALL.length);if(pr.length){set("lx-min",fmt.format(pr[0]));set("lx-max",fmt.format(pr[pr.length-1]))}
 draw(g)}
function draw(g){g=g||group(ALL);var items=g.items.filter(function(o){return cat==="*"||o.Type===cat});var s=SO.value;items.sort(function(a,b){return s==="asc"?price(a)-price(b):s==="new"?(Date.parse(b.CreatedDate)||0)-(Date.parse(a.CreatedDate)||0):price(b)-price(a)});
 G.innerHTML=items.length?items.map(function(o){return card(o,g.more)}).join(""):'<p class="lx-msg">'+esc(C.empty)+'</p>'}
CH.addEventListener("click",function(e){var b=e.target.closest(".lx-chip");if(!b)return;cat=b.getAttribute("data-c");[].forEach.call(CH.children,function(x){x.setAttribute("aria-pressed",x===b)});draw()});
SO.addEventListener("change",function(){draw()});
function hero(){var bg=document.querySelector(".lx-hero .bgimg");if(!bg||!ALL.length)return;var top=ALL.slice().sort(function(a,b){return price(b)-price(a)}).slice(0,6).filter(function(o){return img(o)});if(!top.length)return;var o=top[Math.floor(Math.random()*top.length)],u=img(o,"1600x900"),im=new Image();im.onload=function(){bg.style.setProperty("--himg","url("+u+")");bg.classList.add("on")};im.src=u}
var _b=build;build=function(){_b();hero()};
load();
(function(){var b=document.getElementById("burger"),d=document.getElementById("drawer");if(!b||!d)return;
 b.addEventListener("click",function(){var o=d.hasAttribute("hidden");document.documentElement.style.setProperty("--hh",document.querySelector(".top").getBoundingClientRect().bottom+"px");if(o){d.removeAttribute("hidden");document.body.style.overflow="hidden"}else{d.setAttribute("hidden","");document.body.style.overflow=""}b.setAttribute("aria-expanded",o)});
 document.querySelectorAll(".menu>li>button").forEach(function(x){x.addEventListener("click",function(){var li=x.parentNode,o=!li.classList.contains("open");document.querySelectorAll(".menu>li.open").forEach(function(y){y.classList.remove("open")});if(o)li.classList.add("open");x.setAttribute("aria-expanded",o)})});
 document.addEventListener("click",function(e){if(!e.target.closest(".menu"))document.querySelectorAll(".menu>li.open").forEach(function(y){y.classList.remove("open")})})})();
})();'''

def add_lux_link(html,lang):
    """Inserta 'Luxury' tras Golf en la lista Comprar del menu y del drawer (idempotente)."""
    if 'class="lux"' in html: return html
    a='<li><a class="lux" href="%s">Luxury</a></li>'%LUX_URL[lang]
    return re.sub(r'(<li><a href="https://www\.sacoma\.es/[^"]*golf/\?lbl=35032847">[^<]*</a></li>)',lambda m:m.group(1)+a,html)

def build(lang):
    L=LANG[lang]; s=open(os.path.join(D,L['tpl']),encoding='utf-8').read()
    # CSS de plantilla (menu, pie, redes)
    styles=[]
    for m in re.finditer(r'<style([^>]*)>(.*?)</style>',s[:s.find('<body')],re.S):
        idm=re.search(r'id="([^"]+)"',m.group(1)); i=idm.group(1) if idm else ''
        if (i=='' and len(m.group(2))>20000) or i in ('bar-off','gg-btn','sp-fix','soc-coins'):
            styles.append('<style%s>%s</style>'%(m.group(1),m.group(2)))
    ld=re.search(r'<script type="application/ld\+json">.*?</script>',s,re.S).group(0)
    fav=re.search(r'<link rel="icon"[^>]*>',s).group(0)
    svgdefs=s[s.find('<svg width="0"'):s.find('</svg>',s.find('<svg width="0"'))+6]
    hdr=s[s.find('<header'):s.find('<main')]
    hdr=hdr.replace(' aria-current="page"','')
    hdr=add_lux_link(hdr,lang)
    # marcar Luxury como pagina actual y el selector de idioma
    hdr=hdr.replace('<a class="lux" href="%s">'%LUX_URL[lang],'<a class="lux" href="%s" aria-current="page">'%LUX_URL[lang])
    langs='<div class="langs" aria-label="%s">%s</div>'%({'es':'Idioma','en':'Language','de':'Sprache'}[lang],''.join('<a href="%s" hreflang="%s"%s>%s</a>'%(LUX_URL[k],k,' aria-current="page"' if k==lang else '',k.upper()) for k in ('es','en','de')))
    hdr=re.sub(r'<div class="langs"[^>]*>.*?</div>',langs,hdr,count=1,flags=re.S)
    foot=s[s.find('<footer'):s.find('</footer>')+9]
    bar=re.search(r'<nav class="bar".*?</nav>',s,re.S).group(0)
    cfg=dict(loc=L['loc'],src={'es':'/inmuebles','en':'/en-gb/properties','de':'/de-de/immobilien'}[lang],min=MIN_PRICE,excl=L['excl'],newb=L['newb'],sea=L['sea'],bed=L['bed'],bath=L['bath'],built=L['built'],plot=L['plot'],ref=L['ref'],more1=L['more1'],moreN=L['moreN'],view=L['view'],dev=L['dev'],prop=L['prop'],all=L['all'],allurl={'es':'/inmuebles','en':'/en-gb/properties','de':'/de-de/immobilien'}[lang],allp=L['allp'],err=L['err'],retry=L['retry'],empty=L['empty'])
    js=JS.replace('__CFG__',json.dumps(cfg,ensure_ascii=False))
    alts=''.join('<link rel="alternate" hreflang="%s" href="%s">'%(k,LUX_URL[k]) for k in ('es','en','de'))+'<link rel="alternate" hreflang="x-default" href="%s">'%LUX_URL['es']
    wa_svg='<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-wa"/></svg>'
    page=f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{L['title']}</title>
<meta name="description" content="{L['desc']}">
{alts}
<link rel="canonical" href="{LUX_URL[lang]}">
<meta property="og:title" content="{L['title']}">
<meta property="og:description" content="{L['desc']}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0a0a0b">
{fav}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Montserrat:wght@300;400;500;600&display=swap" rel="stylesheet">
{ld}
{''.join(styles)}
<style id="lux">{CSS}</style>
</head>
<body class="lx">
{svgdefs}
{hdr}
<main>
<section class="lx-hero" aria-label="{L['aria']}"><div class="bgimg"></div><div class="lx-wrap in">
<div class="lx-eyebrow">{L['eyebrow']}</div>
<h1 class="lx-h1">{L['h1']}</h1>
<p class="lx-lead">{L['lead']}</p>
<div class="lx-from"><span>{L['from_']}</span><b>1.200.000 €</b></div>
</div></section>
<section class="lx-stats"><div class="lx-wrap"><div class="lx-stat"><b id="lx-n">–</b><span>{L['stat_n']}</span></div><div class="lx-stat"><b id="lx-min">–</b><span>{L['stat_from']}</span></div><div class="lx-stat"><b id="lx-max">–</b><span>{L['stat_to']}</span></div></div></section>
<section class="lx-sec"><div class="lx-wrap">
<div class="lx-bar"><div class="lx-chips" id="lx-chips" role="group"></div><label class="lx-sort"><span>{L['sort']}</span><select id="lx-sort"><option value="desc">{L['s_desc']}</option><option value="asc">{L['s_asc']}</option><option value="new">{L['s_new']}</option></select></label></div>
<div class="lx-grid" id="lx-grid" aria-live="polite"></div>
<noscript><p class="lx-msg"><a href="{cfg['allurl']}">{L['allp']}</a></p></noscript>
</div></section>
<section class="lx-cta"><div class="lx-wrap"><h2>{L['cta_h']}</h2><p>{L['cta_p']}</p>
<div class="lx-ctas"><a class="lx-btn pri" href="{L['wa_url']}" target="_blank" rel="noopener">{wa_svg}{L['wa']}</a><a class="lx-btn" href="tel:+34971811758">+34 971 811 758</a><a class="lx-btn" href="mailto:ofi@sacoma.es">{L['mail']}</a></div>
<p class="lx-note">{L['note']}</p></div></section>
</main>
{foot}
{bar}
<script>{js}</script>
</body>
</html>
'''
    open(os.path.join(D,L['out']),'w',encoding='utf-8').write(page)
    return L['out'],len(page)

if __name__=='__main__':
    for k in LANG: print(build(k))
