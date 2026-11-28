#!/usr/bin/env python3
"""Genera las paginas de zonas (ES/EN/DE): 7 poblaciones + 3 hubs.
Entrada: copias de las paginas publicadas (SITE) -> salida en subir-todo (OUT).
Datos de cifras: noviembre 2026 (listado de sacoma.es). Fotos de tarjetas: img-urls.json (opcional)."""
import re, os, json, html

SITE = '/private/tmp/claude-501/-Users-theboss-Library-Mobile-Documents-com-apple-CloudDocs-CLAUDE/7f22ff7f-9de8-45cc-870c-a2c0495260a3/scratchpad/site/'
OUT = '/Users/theboss/CLAUDE RAINER/subir-ego/subir-todo/'
IMGJSON = '/Users/theboss/CLAUDE RAINER/zonas-build/img-urls.json'
CARD_IMG = json.load(open(IMGJSON)) if os.path.exists(IMGJSON) else {}
LANGS = ['es', 'en', 'de']
BASE = 'https://www.sacoma.es/'
LIST = {'es': BASE + 'inmuebles?', 'en': BASE + 'en-gb/properties?', 'de': BASE + 'de-de/immobilien?'}
PFX = {'es': 'zona', 'en': 'area', 'de': 'region'}
HUB = {'es': 'zonas-sacoma.html', 'en': 'areas-sacoma.html', 'de': 'regionen-sacoma.html'}
HOME = {'es': 'inicio-sacoma.html', 'en': 'home-sacoma.html', 'de': 'startseite-sacoma.html'}
PH = '<span class="zph" aria-hidden="true"></span>'  # foto en blanco

ORDER = ['sacoma', 'cmillor', 'servera', 'ratjada', 'porto', 'manacor', 'palma']
SLUG = {'sacoma': 'sa-coma', 'cmillor': 'cala-millor', 'servera': 'cala-millor-son-servera',
        'ratjada': 'cala-ratjada-capdepera', 'porto': 'manacor-portocolom', 'manacor': 'manacor', 'palma': 'palma'}
EXISTING = {'sacoma', 'servera', 'ratjada', 'porto', 'palma'}
NAME = {
    'sacoma': {'es': 'Sa Coma', 'en': 'Sa Coma', 'de': 'Sa Coma'},
    'cmillor': {'es': 'Cala Millor', 'en': 'Cala Millor', 'de': 'Cala Millor'},
    'servera': {'es': 'Son Servera', 'en': 'Son Servera', 'de': 'Son Servera'},
    'ratjada': {'es': 'Cala Ratjada y Capdepera', 'en': 'Cala Ratjada and Capdepera', 'de': 'Cala Ratjada und Capdepera'},
    'porto': {'es': 'Portocolom', 'en': 'Portocolom', 'de': 'Portocolom'},
    'manacor': {'es': 'Manacor', 'en': 'Manacor', 'de': 'Manacor'},
    'palma': {'es': 'Palma', 'en': 'Palma', 'de': 'Palma'},
}
OLDNAME = {  # nombre en la plantilla de partida
    'servera': {'es': 'Cala Millor y Son Servera', 'en': 'Cala Millor and Son Servera', 'de': 'Cala Millor und Son Servera'},
    'porto': {'es': 'Manacor y Portocolom', 'en': 'Manacor and Portocolom', 'de': 'Manacor und Portocolom'},
}
# cifras (listado de noviembre de 2026): n, minimo, maximo, mediana EUR/m2 (solo apartamentos y casas)
STATS = {
    'servera': {'total': 6, 'from': 200000, 'rows': [('apt', 3, 200000, 350000, 6270), ('finca', 1, 1780000, None, None), ('land', 2, 150000, 474000, None)]},
    'porto': {'total': 25, 'from': 295000, 'rows': [('apt', 24, 295000, 382500, 6300), ('house', 1, 1750000, None, None)]},
    'manacor': {'total': 23, 'from': 362000, 'rows': [('apt', 1, 474000, None, 4600), ('house', 17, 362000, 1160000, 5000), ('finca', 2, 1900000, 2950000, None), ('land', 1, 760000, None, None), ('office', 2, 151000, 189000, None)]},
}
HUBSTAT = {'sacoma': (10, 375000), 'ratjada': (13, 436000), 'palma': (10, 353000)}  # tal como estan publicados
for k, v in STATS.items():
    HUBSTAT[k] = (v['total'], v['from'])

IMG = 'https://images.egorealestate.com/'
CARDPHOTO = {  # foto actual de cada tarjeta (se sustituye por img-urls.json cuando haya fotos nuevas)
    'sacoma': IMG + 'Z1600x900/S5/C2757/P30129353/Tphoto/IDc9bccb01-0000-0500-0000-0000198b7aa2.jpg',
    'servera': IMG + 'Z1600x900/S5/C2757/P9528073/Tphoto/ID09639100-0000-0500-0000-00001393a4f1.JPG',
    'ratjada': IMG + 'Z1600x900/S5/C2757/P25576028/Tphoto/ID5c428601-0000-0500-0000-0000143593d1.jpg',
    'porto': IMG + 'Z1600x900/S5/C2757/P31141773/Tphoto/ID8d2fdb01-0000-0500-0000-00001a86f89c.jpg',
    'palma': None,  # se toma del hub publicado
    'cmillor': None, 'manacor': None,
}
GAL = {  # galeria de 3 fotos de inmuebles de la zona
    'porto': ['P29126161/Tphoto/ID116ebc01-0000-0500-0000-0000182b15d9.jpg', 'P31142111/Tphoto/IDdf30db01-0000-0500-0000-00001a8710e4.jpg', 'P29621498/Tphoto/IDfafcc301-0000-0500-0000-000018b26e94.jpg'],
    'manacor': ['P30281726/Tphoto/IDfe0fce01-0000-0500-0000-0000198f8d35.JPG', 'P30868956/Tphoto/IDdc05d701-0000-0500-0000-00001a8df2d5.jpg', 'P29249372/Tphoto/ID5c4fbe01-0000-0500-0000-0000184f280b.jpg'],
}
HERO = {'porto': 'P31141773/Tphoto/ID8d2fdb01-0000-0500-0000-00001a86f89c.jpg'}

# ---------- textos ----------
T = {
 'es': dict(
  home='Inicio', hubname='Zonas', eyebrow='Zonas', buying='Comprar en', see='Ver los inmuebles en venta', prices='Precios orientativos',
  thearea='La zona', cost='Qué cuesta comprar en {n}', costlead='Rangos de precio de los inmuebles que tenemos en venta en {n} (noviembre de 2026). Son orientativos: no sustituyen a una valoración.',
  th=['Tipo de inmueble', 'En cartera', 'Desde', 'Hasta', '€/m² (mediana)'],
  cat={'apt': 'Apartamentos y pisos', 'house': 'Casas y chalets', 'finca': 'Fincas', 'land': 'Terrenos', 'office': 'Locales y oficinas'},
  pdisc='Precios calculados con los inmuebles publicados en sacoma.es en noviembre de 2026. El listado enlazado se actualiza a diario.',
  seeprop='Ver inmuebles: {n}', where='Dónde buscar', bytown='Inmuebles por población', bytownlead='Abra el listado filtrado y siempre actualizado de cada población.',
  eur=lambda v: '{:,.0f} €'.format(v).replace(',', '.'),
  faq_q='¿Cuánto cuesta un inmueble en {n}?', faq_a='Según los inmuebles que tenemos en venta (noviembre de 2026): {seg}. Los precios exactos y actualizados están en el listado.',
  faq_link='Ver inmuebles →', seg_one='{c}, {p}', seg_many='{c}, desde {p}', seg_up='{c}, de {p} a {q}', segjoin='; ',
  catl={'apt': 'apartamentos y pisos', 'house': 'casas y chalets', 'finca': 'fincas', 'land': 'terrenos', 'office': 'locales y oficinas'},
  small='{n} inmuebles en cartera · desde {p} €', mini_small='desde {p} €', ask='Cuéntenos qué busca', other='Otras zonas',
  valb_old='una valoración gratuita', valb_new='una valoración profesional',
  wa='Hola, busco un inmueble en {n}.'),
 'en': dict(
  home='Home', hubname='Areas', eyebrow='Areas', buying='Buying in', see='See properties for sale', prices='Guide prices',
  thearea='The area', cost='What it costs to buy in {n}', costlead='Price ranges of the properties we have for sale in {n} (November 2026). For guidance only, not a valuation.',
  th=['Property type', 'Listed', 'From', 'To', '€/m² (median)'],
  cat={'apt': 'Apartments', 'house': 'Houses and villas', 'finca': 'Country estates', 'land': 'Plots', 'office': 'Offices'},
  pdisc='Prices based on the properties published on sacoma.es in November 2026. The linked listings are updated daily.',
  seeprop='See properties: {n}', where='Where to look', bytown='Properties by town', bytownlead='Open the filtered, always up-to-date listing for each town.',
  eur=lambda v: '€{:,.0f}'.format(v),
  faq_q='How much does a property in {n} cost?', faq_a='Based on the properties we have for sale (November 2026): {seg}. Exact, up-to-date prices are in the listing.',
  faq_link='See properties →', seg_one='{c}, {p}', seg_many='{c}, from {p}', seg_up='{c}, {p} to {q}', segjoin='; ',
  catl={'apt': 'apartments', 'house': 'houses and villas', 'finca': 'country estates', 'land': 'plots', 'office': 'offices'},
  small='{n} properties listed · from €{p}', mini_small='from €{p}', ask='Tell us what you are looking for', other='Other areas',
  valb_old='a free valuation', valb_new='a professional valuation',
  wa='Hello, I am looking for a property in {n}.'),
 'de': dict(
  home='Startseite', hubname='Regionen', eyebrow='Regionen', buying='Kaufen in', see='Immobilien zum Verkauf ansehen', prices='Richtpreise',
  thearea='Die Region', cost='Was ein Kauf in {n} kostet', costlead='Preisspannen der Immobilien, die wir in {n} zum Verkauf haben (November 2026). Nur zur Orientierung, keine Bewertung.',
  th=['Immobilienart', 'Im Angebot', 'Ab', 'Bis', '€/m² (Median)'],
  cat={'apt': 'Wohnungen', 'house': 'Häuser und Villen', 'finca': 'Fincas', 'land': 'Grundstücke', 'office': 'Büros und Gewerbe'},
  pdisc='Preise auf Basis der im November 2026 auf sacoma.es veröffentlichten Immobilien. Die verlinkten Listen werden täglich aktualisiert.',
  seeprop='Immobilien ansehen: {n}', where='Wo suchen', bytown='Immobilien nach Ort', bytownlead='Öffnen Sie die gefilterte, stets aktuelle Liste für jeden Ort.',
  eur=lambda v: '{:,.0f} €'.format(v).replace(',', '.'),
  faq_q='Was kostet eine Immobilie in {n}?', faq_a='Auf Grundlage der Immobilien, die wir zum Verkauf haben (November 2026): {seg}. Die genauen, aktuellen Preise finden Sie in der Liste.',
  faq_link='Immobilien ansehen →', seg_one='{c} {p}', seg_many='{c} ab {p}', seg_up='{c} von {p} bis {q}', segjoin='; ',
  catl={'apt': 'Wohnungen', 'house': 'Häuser und Villen', 'finca': 'Fincas', 'land': 'Grundstücke', 'office': 'Büros und Gewerbe'},
  small='{n} Immobilien im Angebot · ab {p} €', mini_small='ab {p} €', ask='Sagen Sie uns, was Sie suchen', other='Weitere Regionen',
  valb_old=None, valb_new=None,
  wa='Hallo, ich suche eine Immobilie in {n}.'),
}

# contenido propio de las 4 poblaciones: lead, hero/hub, prose(3 parrafos), bullets(4), meta, chips, ctas
C = {}
C['servera'] = {
 'es': dict(lead='Un pueblo mallorquín con vida propia, a pocos minutos de la costa, con fincas en las colinas de la Serra de Llevant y zonas residenciales entre pinos y golf.',
  prose=['Son Servera es el pueblo del interior, a unos minutos de la costa, con comercios y servicios abiertos todo el año. Su término municipal llega al mar en Cala Millor y Cala Bona, y entre el pueblo y la costa se extiende la Costa dels Pins, una zona residencial entre pinos junto al campo de golf de Son Servera, uno de los más antiguos de Mallorca.',
         'Aquí encuentra una oferta tranquila y auténtica, lejos del bullicio del paseo marítimo, pero a un paso de las playas del Levante.',
         'La zona combina apartamentos, casas en el pueblo, fincas rústicas en las colinas de la Serra de Llevant y solares para construir.'],
  bul=[('Pueblo', 'Son Servera: vida local, comercio y servicios todo el año.'), ('Golf', 'Campo de golf de Son Servera, junto a la Costa dels Pins.'), ('Campo', 'Fincas rústicas en las colinas de la Serra de Llevant.'), ('Cerca de nosotros', 'A pocos minutos de nuestra oficina de Sa Coma.')],
  meta='Son Servera y la Costa dels Pins: cómo es la zona y precios orientativos de apartamentos, fincas y terrenos en venta.', chips=[('Son Servera', 'parish=500441')], mun='mun=22840'),
 'en': dict(lead='A Mallorcan village with a life of its own, a few minutes from the coast, with country estates in the Serra de Llevant hills and residential areas among pines and golf.',
  prose=['Son Servera is the inland village, a few minutes from the coast, with shops and services open all year. Its municipality reaches the sea at Cala Millor and Cala Bona, and between the village and the coast lies the Costa dels Pins, a residential area among pine trees next to the Son Servera golf course, one of the oldest in Mallorca.',
         'Here you find a quiet, authentic choice, away from the bustle of the seafront promenade yet a short drive from the beaches of the east coast.',
         'The area combines apartments, village houses, country estates in the Serra de Llevant hills and plots to build on.'],
  bul=[('Village', 'Son Servera: local life, shops and services all year.'), ('Golf', 'Son Servera golf course, next to the Costa dels Pins.'), ('Countryside', 'Country estates in the Serra de Llevant hills.'), ('Close to us', 'A few minutes from our office in Sa Coma.')],
  meta='Son Servera and the Costa dels Pins: what the area is like and guide prices of apartments, country estates and plots for sale.', chips=[('Son Servera', 'parish=500441')], mun='mun=22840'),
 'de': dict(lead='Ein mallorquinisches Dorf mit eigenem Leben, wenige Minuten von der Küste, mit Fincas in den Hügeln der Serra de Llevant und Wohngebieten zwischen Pinien und Golf.',
  prose=['Son Servera ist das Dorf im Hinterland, wenige Minuten von der Küste, mit Geschäften und Dienstleistungen das ganze Jahr. Das Gemeindegebiet reicht bei Cala Millor und Cala Bona ans Meer, und zwischen Dorf und Küste liegt die Costa dels Pins, ein Wohngebiet zwischen Pinien neben dem Golfplatz von Son Servera, einem der ältesten Mallorcas.',
         'Hier finden Sie ein ruhiges, authentisches Angebot, abseits des Trubels der Strandpromenade und doch nah an den Stränden der Ostküste.',
         'Die Region verbindet Wohnungen, Dorfhäuser, Fincas in den Hügeln der Serra de Llevant und Baugrundstücke.'],
  bul=[('Dorf', 'Son Servera: Dorfleben, Geschäfte und Dienstleistungen das ganze Jahr.'), ('Golf', 'Golfplatz von Son Servera, neben der Costa dels Pins.'), ('Land', 'Fincas in den Hügeln der Serra de Llevant.'), ('Nah bei uns', 'Wenige Minuten von unserem Büro in Sa Coma.')],
  meta='Son Servera und die Costa dels Pins: wie die Region ist und Richtpreise für Wohnungen, Fincas und Grundstücke zum Verkauf.', chips=[('Son Servera', 'parish=500441')], mun='mun=22840'),
}
C['porto'] = {
 'es': dict(lead='Uno de los puertos naturales más bonitos de Mallorca, con ambiente de pueblo marinero, barcas tradicionales y mucha vida junto al mar.',
  prose=['Portocolom, en el municipio de Felanitx, se abre a una gran bahía natural con puerto pesquero, barcas tradicionales (llaüts) y faro. Es un lugar muy apreciado para vivir junto al mar con ambiente de pueblo.',
         'Su paseo junto al puerto reúne restaurantes y terrazas, y la costa cercana ofrece calas tranquilas para bañarse.',
         'La oferta se concentra sobre todo en apartamentos, con algún chalet.'],
  bul=[('Puerto', 'Bahía natural, llaüts y faro.'), ('Ambiente', 'Pueblo marinero con restaurantes junto al puerto.'), ('Costa', 'Calas tranquilas a pocos minutos.')],
  meta='Portocolom: cómo es la zona y precios orientativos de apartamentos y chalets en venta junto a una de las bahías naturales más bonitas de Mallorca.', chips=[('Portocolom', 'parish=500323')], mun='parish=500323'),
 'en': dict(lead='One of the most beautiful natural harbours in Mallorca, with a fishing-village atmosphere, traditional boats and plenty of life by the sea.',
  prose=['Portocolom, in the municipality of Felanitx, opens onto a large natural bay with a fishing harbour, traditional boats (llaüts) and a lighthouse. It is a much-loved place to live by the sea with a village atmosphere.',
         'The promenade along the harbour has restaurants and terraces, and the nearby coast offers quiet coves for swimming.',
         'The choice is mostly apartments, with the occasional villa.'],
  bul=[('Harbour', 'Natural bay, llaüts and lighthouse.'), ('Atmosphere', 'Fishing village with restaurants by the harbour.'), ('Coast', 'Quiet coves a few minutes away.')],
  meta='Portocolom: what the area is like and guide prices of apartments and villas for sale by one of the most beautiful natural bays in Mallorca.', chips=[('Portocolom', 'parish=500323')], mun='parish=500323'),
 'de': dict(lead='Einer der schönsten Naturhäfen Mallorcas, mit Fischerdorf-Flair, traditionellen Booten und viel Leben am Meer.',
  prose=['Portocolom in der Gemeinde Felanitx öffnet sich zu einer grossen Naturbucht mit Fischerhafen, traditionellen Booten (Llaüts) und Leuchtturm. Ein sehr beliebter Ort, um mit Dorfcharakter am Meer zu leben.',
         'An der Hafenpromenade reihen sich Restaurants und Terrassen, und die nahe Küste bietet ruhige Buchten zum Baden.',
         'Das Angebot besteht vor allem aus Wohnungen, dazu gelegentlich eine Villa.'],
  bul=[('Hafen', 'Naturbucht, Llaüts und Leuchtturm.'), ('Atmosphäre', 'Fischerdorf mit Restaurants am Hafen.'), ('Küste', 'Ruhige Buchten wenige Minuten entfernt.')],
  meta='Portocolom: wie die Region ist und Richtpreise für Wohnungen und Villen zum Verkauf an einer der schönsten Naturbuchten Mallorcas.', chips=[('Portocolom', 'parish=500323')], mun='parish=500323'),
}
C['manacor'] = {
 'es': dict(lead='La ciudad del Levante con todos los servicios todo el año y una costa de calas tranquilas, de Porto Cristo a Cala Murada.',
  prose=['Manacor es la capital de la comarca del Llevant y una de las ciudades más grandes de Mallorca, con comercio, colegios y hospital comarcal. Su término municipal llega al mar con Porto Cristo, Cala Mendia, Cala Anguila, Cala Magrana, Cales de Mallorca y Cala Murada.',
         'Es una zona para quien busca vida local todo el año, con buenas comunicaciones hacia el resto de la isla, sin renunciar a la costa.',
         'La oferta es variada: obra nueva cerca de las calas, chalets, apartamentos, fincas rústicas en el interior y locales en la ciudad.'],
  bul=[('Servicios', 'Comercio, colegios y hospital comarcal todo el año.'), ('Calas', 'Cala Mendia, Cala Anguila, Cala Magrana, Cala Murada.'), ('Obra nueva', 'Promociones recientes cerca del mar.'), ('Campo', 'Fincas rústicas en el interior.')],
  meta='Manacor y su costa, de Porto Cristo a Cala Murada: cómo es la zona y precios orientativos de chalets, fincas, apartamentos y locales en venta.',
  chips=[('Manacor', 'parish=1057920'), ('Cala Mendia · Cala Anguila · Cala Magrana', 'parish=1057919'), ('Cales de Mallorca', 'parish=500350'), ('Cala Murada', 'parish=500349')], mun='mun=22818'),
 'en': dict(lead='The main town of eastern Mallorca with every service all year and a coastline of quiet coves, from Porto Cristo to Cala Murada.',
  prose=['Manacor is the main town of the Llevant region and one of the largest towns in Mallorca, with shops, schools and a district hospital. Its municipality reaches the sea at Porto Cristo, Cala Mendia, Cala Anguila, Cala Magrana, Cales de Mallorca and Cala Murada.',
         'It suits those who want local life all year round, with good connections to the rest of the island, without giving up the coast.',
         'The choice is varied: new builds near the coves, villas, apartments, country estates inland and commercial premises in town.'],
  bul=[('Services', 'Shops, schools and a district hospital all year.'), ('Coves', 'Cala Mendia, Cala Anguila, Cala Magrana, Cala Murada.'), ('New builds', 'Recent developments close to the sea.'), ('Countryside', 'Country estates inland.')],
  meta='Manacor and its coast, from Porto Cristo to Cala Murada: what the area is like and guide prices of villas, country estates, apartments and commercial premises for sale.',
  chips=[('Manacor', 'parish=1057920'), ('Cala Mendia · Cala Anguila · Cala Magrana', 'parish=1057919'), ('Cales de Mallorca', 'parish=500350'), ('Cala Murada', 'parish=500349')], mun='mun=22818'),
 'de': dict(lead='Die Stadt im Osten Mallorcas mit allen Dienstleistungen das ganze Jahr und einer Küste mit ruhigen Buchten, von Porto Cristo bis Cala Murada.',
  prose=['Manacor ist der Hauptort der Region Llevant und eine der grössten Städte Mallorcas, mit Geschäften, Schulen und einem Bezirkskrankenhaus. Das Gemeindegebiet reicht bis ans Meer: Porto Cristo, Cala Mendia, Cala Anguila, Cala Magrana, Cales de Mallorca und Cala Murada.',
         'Ein Ort für alle, die das ganze Jahr über lokales Leben suchen, mit guten Verbindungen zum Rest der Insel und ohne auf die Küste zu verzichten.',
         'Das Angebot ist vielfältig: Neubauten nahe den Buchten, Villen, Wohnungen, Fincas im Hinterland und Gewerbeflächen in der Stadt.'],
  bul=[('Infrastruktur', 'Geschäfte, Schulen und Krankenhaus das ganze Jahr.'), ('Buchten', 'Cala Mendia, Cala Anguila, Cala Magrana, Cala Murada.'), ('Neubau', 'Neue Wohnanlagen in Meeresnähe.'), ('Land', 'Fincas im Hinterland.')],
  meta='Manacor und seine Küste, von Porto Cristo bis Cala Murada: wie die Region ist und Richtpreise für Villen, Fincas, Wohnungen und Gewerbe zum Verkauf.',
  chips=[('Manacor', 'parish=1057920'), ('Cala Mendia · Cala Anguila · Cala Magrana', 'parish=1057919'), ('Cales de Mallorca', 'parish=500350'), ('Cala Murada', 'parish=500349')], mun='mun=22818'),
}
C['cmillor'] = {
 'es': dict(lead='La gran playa de arena del Levante mallorquín, con paseo marítimo, restaurantes y comercios a pie de playa, pegada a Sa Coma.',
  prose=['Cala Millor es uno de los principales núcleos de la costa este, con una playa de arena fina de casi dos kilómetros compartida entre los municipios de Son Servera y Sant Llorenç des Cardassar. A su lado está Cala Bona, con su pequeño puerto.',
         'Hacia el sur, el paseo marítimo continúa hasta Sa Coma, donde abrimos nuestra oficina en 1988. Conocemos la zona calle a calle.',
         'La zona combina apartamentos cerca del mar y viviendas residenciales, y es una de las más buscadas de la costa del Llevant.'],
  bul=[('Playa', 'Casi dos kilómetros de arena fina y paseo marítimo.'), ('Cala Bona', 'Pequeño puerto y calas a pocos minutos.'), ('Vecinos', 'Pegada a Sa Coma, donde abrimos la oficina en 1988.'), ('Servicios', 'Restaurantes y comercios junto al paseo marítimo.')],
  meta='Cala Millor y Cala Bona: cómo es la zona y cómo le ayudamos a encontrar un inmueble en la costa del Levante.',
  buscar_h='¿Busca en Cala Millor?', buscar_lead='Cuéntenos qué necesita (tipo de inmueble, presupuesto, zona) y le avisamos en cuanto aparezca algo que encaje. Mientras tanto, puede ver lo que tenemos en las zonas vecinas.',
  buscar_eyebrow='Cómo buscamos', ctas=[('Ver inmuebles en Sa Coma', 'sacoma'), ('Ver inmuebles en Son Servera', 'servera')], hero2='Cómo buscamos',
  faq_q='¿Tienen inmuebles en Cala Millor?', faq_a='Cada día cambia lo que tenemos publicado. Cuéntenos qué busca y le avisamos en cuanto aparezca un inmueble en Cala Millor; mientras tanto, puede ver los inmuebles de Sa Coma y de Son Servera, a pocos minutos.'),
 'en': dict(lead='The great sandy beach of eastern Mallorca, with a seafront promenade, restaurants and shops right on the beach, next to Sa Coma.',
  prose=['Cala Millor is one of the main resorts of the east coast, with a fine-sand beach of almost two kilometres shared between the municipalities of Son Servera and Sant Llorenç des Cardassar. Next to it is Cala Bona, with its small harbour.',
         'Towards the south, the promenade continues to Sa Coma, where we opened our office in 1988. We know the area street by street.',
         'The area combines apartments near the sea and residential homes, and is one of the most sought-after on the Llevant coast.'],
  bul=[('Beach', 'Almost two kilometres of fine sand and a seafront promenade.'), ('Cala Bona', 'Small harbour and coves a few minutes away.'), ('Neighbours', 'Right next to Sa Coma, where we opened our office in 1988.'), ('Services', 'Restaurants and shops along the promenade.')],
  meta='Cala Millor and Cala Bona: what the area is like and how we help you find a property on the east coast of Mallorca.',
  buscar_h='Looking in Cala Millor?', buscar_lead='Tell us what you need (type of property, budget, area) and we will let you know as soon as something suitable comes up. In the meantime, see what we have in the neighbouring areas.',
  buscar_eyebrow='How we search', ctas=[('See properties in Sa Coma', 'sacoma'), ('See properties in Son Servera', 'servera')], hero2='How we search',
  faq_q='Do you have properties in Cala Millor?', faq_a='What we have listed changes every day. Tell us what you are looking for and we will let you know as soon as a property comes up in Cala Millor; in the meantime, you can see the properties in Sa Coma and Son Servera, a few minutes away.'),
 'de': dict(lead='Der grosse Sandstrand im Osten Mallorcas, mit Strandpromenade, Restaurants und Geschäften direkt am Strand, neben Sa Coma.',
  prose=['Cala Millor ist einer der wichtigsten Orte der Ostküste, mit einem feinsandigen Strand von fast zwei Kilometern, der sich die Gemeinden Son Servera und Sant Llorenç des Cardassar teilen. Daneben liegt Cala Bona mit seinem kleinen Hafen.',
         'Nach Süden führt die Promenade bis Sa Coma, wo wir 1988 unser Büro eröffnet haben. Wir kennen die Gegend Strasse für Strasse.',
         'Die Region verbindet Wohnungen in Meeresnähe und Wohnimmobilien und gehört zu den gefragtesten Lagen der Küste des Llevant.'],
  bul=[('Strand', 'Fast zwei Kilometer feiner Sand und Strandpromenade.'), ('Cala Bona', 'Kleiner Hafen und Buchten wenige Minuten entfernt.'), ('Nachbarn', 'Direkt neben Sa Coma, wo wir 1988 unser Büro eröffnet haben.'), ('Infrastruktur', 'Restaurants und Geschäfte an der Promenade.')],
  meta='Cala Millor und Cala Bona: wie die Region ist und wie wir Ihnen helfen, eine Immobilie an der Ostküste Mallorcas zu finden.',
  buscar_h='Suchen Sie in Cala Millor?', buscar_lead='Sagen Sie uns, was Sie brauchen (Immobilienart, Budget, Lage), und wir melden uns, sobald etwas Passendes auftaucht. In der Zwischenzeit sehen Sie, was wir in den Nachbarregionen haben.',
  buscar_eyebrow='So suchen wir', ctas=[('Immobilien in Sa Coma ansehen', 'sacoma'), ('Immobilien in Son Servera ansehen', 'servera')], hero2='So suchen wir',
  faq_q='Haben Sie Immobilien in Cala Millor?', faq_a='Unser Angebot ändert sich täglich. Sagen Sie uns, was Sie suchen, und wir melden uns, sobald eine Immobilie in Cala Millor auftaucht; in der Zwischenzeit können Sie die Immobilien in Sa Coma und Son Servera ansehen, wenige Minuten entfernt.'),
}
HUBDESC = {
 'cmillor': {'es': 'La gran playa de arena del Levante mallorquín, con paseo marítimo, restaurantes y comercios, pegada a Sa Coma.',
             'en': 'The great sandy beach of eastern Mallorca, with a seafront promenade, restaurants and shops, right next to Sa Coma.',
             'de': 'Der grosse Sandstrand im Osten Mallorcas, mit Strandpromenade, Restaurants und Geschäften, direkt neben Sa Coma.'},
 'servera': {'es': 'Un pueblo con vida propia, a pocos minutos de la costa, con fincas en la Serra de Llevant y zonas residenciales entre pinos y golf.',
             'en': 'A village with a life of its own, a few minutes from the coast, with country estates in the Serra de Llevant and residential areas among pines and golf.',
             'de': 'Ein Dorf mit eigenem Leben, wenige Minuten von der Küste, mit Fincas in der Serra de Llevant und Wohngebieten zwischen Pinien und Golf.'},
 'porto': {'es': 'Uno de los puertos naturales más bonitos de Mallorca, con ambiente de pueblo marinero, llaüts y un faro.',
           'en': "One of Mallorca's most beautiful natural harbours, with a fishing-village atmosphere, traditional llaüts and a lighthouse.",
           'de': 'Einer der schönsten Naturhäfen Mallorcas, mit Fischerdorf-Flair, traditionellen Llaüts und einem Leuchtturm.'},
 'manacor': {'es': 'La ciudad del Llevant con todos los servicios y una costa de calas tranquilas, de Porto Cristo a Cala Murada.',
             'en': 'The main town of eastern Mallorca with every service and a coastline of quiet coves, from Porto Cristo to Cala Murada.',
             'de': 'Die Stadt im Osten Mallorcas mit allen Dienstleistungen und einer Küste mit ruhigen Buchten, von Porto Cristo bis Cala Murada.'},
}

def esc(s):
    return html.escape(s, quote=False).replace("'", '&#x27;')

def url(z, l):
    return BASE + '%s-%s-sacoma.html' % (PFX[l], SLUG[z])

def read(f):
    return open(SITE + f, encoding='utf8').read()

def card_photo(z, hubphotos):
    if z in CARD_IMG and CARD_IMG[z]:
        return CARD_IMG[z]
    if CARDPHOTO.get(z):
        return CARDPHOTO[z]
    return hubphotos.get(z)

def img_tag(src, alt, extra=''):
    return '<img src="%s" alt="%s" loading="lazy"%s onerror="this.onerror=null;this.src=\'https://media.egorealestate.com/ORIGINAL/05e67e60-09ac-455e-9caf-cc687ffb79e4.jpg\'">' % (src, esc(alt), extra)

ZI = {'sacoma', 'servera', 'ratjada', 'porto', 'palma', 'cmillor', 'manacor'}  # fotos nuevas alojadas en zonas-fotos.html
GIF = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=='
ZSCRIPT = ('<script id="zi-js">(function(){function L(sel,att,url){var im=document.querySelectorAll(sel);if(!im.length)return;'
           'fetch(url).then(function(r){return r.json()}).then(function(d){for(var i=0;i<im.length;i++){var u=d[im[i].getAttribute(att)];if(u)im[i].src=u}}).catch(function(){})}'
           'L("img[data-zi]","data-zi","/zonas-fotos.html");var h=document.querySelector("img[data-zh]");if(h){var k=h.getAttribute("data-zh");fetch("/zonas-hero-"+k+".html").then(function(r){return r.json()}).then(function(d){if(d[k])h.src=d[k]}).catch(function(){})}})();</script>')

def hub_card_img(z, l, hubphotos):
    if z in ZI:
        return '<img data-zi="%s" src="%s" alt="%s" width="480" height="360">' % (z, GIF, esc(NAME[z][l]))
    p = card_photo(z, hubphotos)
    return img_tag(p, NAME[z][l]) if p else PH

def mini_cards(cur, l, hubphotos, hubdesc):
    out = []
    for z in ORDER:
        if z == cur:
            continue
        n, p = HUBSTAT.get(z, (None, None))
        small = '' if z == 'cmillor' else '<small>%s</small>' % T[l]['mini_small'].format(p=T[l]['eur'](p).replace('€', '').replace(' ', '') if l != 'en' else '{:,.0f}'.format(p) if False else fmtnum(l, p))
        out.append('<a class="zcard reveal" href="%s">%s<div><h3>%s</h3>%s</div></a>' % (url(z, l), hub_card_img(z, l, hubphotos), esc(NAME[z][l]), small))
    return ''.join(out)

def fmtnum(l, v):
    s = '{:,.0f}'.format(v)
    return s if l == 'en' else s.replace(',', '.')

def price_rows(z, l):
    t = T[l]; rows = []
    for c, n, lo, hi, m in STATS[z]['rows']:
        eur = t['eur']
        mm = eur(round(m / 10) * 10) if m else None
        cells = [('<td>%s</td>' % t['cat'][c])]
        cells.append('<td class="num" data-h="%s">%d</td>' % (t['th'][1], n))
        cells.append('<td class="num" data-h="%s">%s</td>' % (t['th'][2], eur(lo)))
        cells.append('<td class="num%s" data-h="%s">%s</td>' % ('' if hi else ' na', t['th'][3], eur(hi) if hi else '—'))
        cells.append('<td class="num%s" data-h="%s">%s</td>' % ('' if mm else ' na', t['th'][4], mm or '—'))
        rows.append('<tr>%s</tr>' % ''.join(cells))
    return ''.join(rows)

def faq_texts(z, l):
    t = T[l]; segs = []
    for c, n, lo, hi, m in STATS[z]['rows']:
        e = t['eur']
        if n == 1 or not hi:
            segs.append(t['seg_one'].format(c=t['catl'][c], p=e(lo)) if n == 1 else t['seg_many'].format(c=t['catl'][c], p=e(lo)))
        else:
            segs.append(t['seg_many'].format(c=t['catl'][c], p=e(lo)))
    return t['faq_q'].format(n=NAME[z][l]), t['faq_a'].format(seg=t['segjoin'].join(segs))

def sub1(s, old, new, label):
    assert old in s, 'no encontrado: ' + label
    return s.replace(old, new, 1)

def rx(s, pattern, repl, label, flags=re.S):
    new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=flags)
    assert n == 1, 'regex sin coincidencia: ' + label
    return new

def fix_free(s, l):
    if l == 'es':
        return s.replace('una valoración gratuita', 'una valoración profesional')
    if l == 'en':
        return s.replace('a free valuation', 'a professional valuation')
    return s.replace('Wir bewerten sie kostenlos,', 'Wir bewerten sie professionell,')

def build_zone(z, l, hubphotos):
    t = T[l]; nm = NAME[z][l]
    src = {'servera': 'cmss', 'porto': 'manport', 'manacor': 'manport', 'cmillor': 'cmss'}[z]
    tmpl = {'cmss': PFX[l] + '-cala-millor-son-servera-sacoma.html', 'manport': PFX[l] + '-manacor-portocolom-sacoma.html'}[src]
    s = read(tmpl)
    old = OLDNAME['servera' if src == 'cmss' else 'porto'][l]
    cd = C[z][l]
    # --- nombre en todo el documento (titulos, h1, alt, FAQ, valb, wa) ---
    s = s.replace(old, nm)
    s = s.replace(old.replace(' ', '%20'), nm.replace(' ', '%20'))
    # --- URLs propias (si pagina nueva) ---
    oldslug = SLUG['servera' if src == 'cmss' else 'porto']
    if SLUG[z] != oldslug:
        s = s.replace('%s-%s-sacoma.html' % (PFX['es'], oldslug), '%s-%s-sacoma.html' % (PFX['es'], SLUG[z]))
        s = s.replace('%s-%s-sacoma.html' % (PFX['en'], oldslug), '%s-%s-sacoma.html' % (PFX['en'], SLUG[z]))
        s = s.replace('%s-%s-sacoma.html' % (PFX['de'], oldslug), '%s-%s-sacoma.html' % (PFX['de'], SLUG[z]))
    # --- meta ---
    desc_re = r'(<meta name="description" content=")[^"]*(">)'
    s = rx(s, desc_re, '<meta name="description" content="%s">' % esc(cd['meta']).replace('"', '&quot;'), 'desc')
    s = rx(s, r'(<meta property="og:description" content=")[^"]*(">)', '<meta property="og:description" content="%s">' % esc(cd['meta']).replace('"', '&quot;'), 'ogdesc')
    # --- hero ---
    s = rx(s, r'(<p class="lead reveal">)[^<]*(</p>)', '<p class="lead reveal">%s</p>' % esc(cd['lead']), 'lead')
    lk = LIST[l]
    if z == 'cmillor':
        s = rx(s, r'<div class="ctas reveal">.*?</div>\s*</div>\s*<div class="hero-img', '<div class="ctas reveal"><a class="btn btn-or" href="https://wa.me/34672312089?text=%s" target="_blank" rel="noopener">%s</a><a class="btn btn-ln" href="#buscar">%s</a></div>\n      </div>\n      <div class="hero-img' % (t['wa'].format(n=nm).replace(' ', '%20').replace(',', '%2C').replace('.', '.'), 'WhatsApp', cd['hero2']), 'ctas')
    else:
        s = rx(s, r'(<div class="ctas reveal"><a class="btn btn-or" href=")[^"]*(")', '<div class="ctas reveal"><a class="btn btn-or" href="%s%s"' % (lk, cd['mun']), 'ctas1')
    # hero-img: foto en blanco para poblaciones nuevas; Portocolom usa su foto
    if z in ZI:
        s = rx(s, r'(<div class="hero-img reveal">).*?(</div>\s*</div>\s*</section>)', '<div class="hero-img reveal"><img data-zh="%s" src="%s" alt="%s" width="1920" height="1080"></div>\n    </div>\n  </section>' % (z, GIF, esc(nm)), 'heroimg')
    elif z == 'porto':
        s = rx(s, r'(<div class="hero-img reveal">).*?(</div>\s*</div>\s*</section>)', '<div class="hero-img reveal">%s</div>\n    </div>\n  </section>' % img_tag(IMG + 'Z1920x1080/S5/C2757/P31141773/Tphoto/ID8d2fdb01-0000-0500-0000-00001a86f89c.jpg', nm, ' width="1920" height="1080"').replace(' loading="lazy"', ''), 'heroimg')
    # og:image
    if z in ('manacor', 'cmillor'):
        s = rx(s, r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="https://media.egorealestate.com/ORIGINAL/05e67e60-09ac-455e-9caf-cc687ffb79e4.jpg">', 'og')
    elif z == 'porto':
        s = rx(s, r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="%sZ1600x900/S5/C2757/P31141773/Tphoto/ID8d2fdb01-0000-0500-0000-00001a86f89c.jpg">' % IMG, 'og')
    # --- La zona: prosa + bullets ---
    prose = ''.join('<p>%s</p>' % esc(p) for p in cd['prose'])
    bul = ''.join('<li><b>%s</b><span>%s</span></li>' % (esc(a), esc(b)) for a, b in cd['bul'])
    s = rx(s, r'<div class="zprose reveal">.*?</div>\s*<ul class="zbul reveal">.*?</ul>', '<div class="zprose reveal">%s</div>\n        <ul class="zbul reveal">%s</ul>' % (prose, bul), 'prose')
    # --- galeria ---
    if z in GAL:
        gal = ''.join(img_tag(IMG + 'Z1600x900/S5/C2757/' + g, nm, ' width="1600" height="900"') for g in GAL[z])
        s = rx(s, r'<div class="zgal reveal">.*?</div>', '<div class="zgal reveal">%s</div>' % gal, 'gal')
    elif z == 'cmillor':
        s = rx(s, r'\s*<div class="zgal reveal">.*?</div>', '', 'gal')
    # --- precios / buscar ---
    if z == 'cmillor':
        ctas = ''.join('<a class="btn %s" href="%s">%s</a>' % ('btn-or' if i == 0 else 'btn-ln', url(k, l), esc(txt)) for i, (txt, k) in enumerate(cd['ctas']))
        # los botones enlazan al listado filtrado de la zona vecina
        ctas = '<a class="btn btn-or" href="%smun=22831">%s</a><a class="btn btn-ln" href="%smun=22840">%s</a>' % (lk, esc(cd['ctas'][0][0]), lk, esc(cd['ctas'][1][0]))
        blk = ('<section class="soft" id="buscar">\n    <div class="wrap">\n      <div class="head reveal"><span class="eyebrow">%s</span><h2>%s</h2><p class="lead" style="margin-top:12px">%s</p></div>\n'
               '      <div class="zctas reveal">%s</div>\n    </div>\n  </section>') % (esc(cd['buscar_eyebrow']), esc(cd['buscar_h']), esc(cd['buscar_lead']), ctas)
        s = rx(s, r'<section class="soft" id="precios">.*?</section>', blk, 'precios')
        s = rx(s, r'\s*<section>\s*<div class="wrap">\s*<div class="head reveal"><span class="eyebrow">%s</span>.*?</section>' % re.escape(t['where']), '', 'dondebuscar')
    else:
        cost = '<div class="head reveal"><span class="eyebrow">%s</span><h2>%s</h2><p class="lead" style="margin-top:12px">%s</p></div>' % (t['prices'], esc(t['cost'].format(n=nm)), esc(t['costlead'].format(n=nm)))
        table = '<table class="ptab reveal"><thead><tr><th>%s</th><th class="num">%s</th><th class="num">%s</th><th class="num">%s</th><th class="num">%s</th></tr></thead><tbody>%s</tbody></table>' % (tuple(t['th']) + (price_rows(z, l),))
        pdisc = '<p class="pdisc reveal">%s</p>' % t['pdisc']
        zc = '<div class="zctas reveal"><a class="btn btn-or" href="%s%s">%s</a></div>' % (lk, cd['mun'], esc(t['seeprop'].format(n=nm))) if z == 'servera' else \
             '<div class="zctas reveal"><a class="btn btn-or" href="%s%s">%s</a></div>' % (lk, cd['mun'], esc(t['seeprop'].format(n=nm)))
        sec = '<section class="soft" id="precios">\n    <div class="wrap">\n      %s\n      %s\n      %s\n      %s\n    </div>\n  </section>' % (cost, table, pdisc, zc)
        s = rx(s, r'<section class="soft" id="precios">.*?</section>', sec, 'precios')
        chips = ''.join('<a href="%s%s">%s</a>' % (lk, q, esc(a)) for a, q in cd['chips'])
        s = rx(s, r'<div class="chips2 reveal">.*?</div>', '<div class="chips2 reveal">%s</div>' % chips, 'chips')
    # --- FAQ ---
    if z == 'cmillor':
        q, a = cd['faq_q'], cd['faq_a']
        link = ''
    else:
        q, a = faq_texts(z, l); link = ' <a href="%s%s">%s</a>' % (lk, cd['mun'], t['faq_link'])
    s = rx(s, r'<div class="faq"><details class="reveal"><summary>.*?</summary><p>.*?</p></details>', '<div class="faq"><details class="reveal"><summary>%s</summary><p>%s%s</p></details>' % (esc(q), esc(a), link), 'faq1')
    # JSON-LD FAQ (primera pregunta)
    s = rx(s, r'("@type": "Question", "name": ")[^"]*(", "acceptedAnswer": \{"@type": "Answer", "text": ")[^"]*(")', '"@type": "Question", "name": "%s", "acceptedAnswer": {"@type": "Answer", "text": "%s"' % (esc(q).replace('"', '\\"'), esc(a).replace('"', '\\"')), 'ldfaq')
    # --- gratuita, otras zonas, fecha ---
    s = fix_free(s, l)
    s = rx(s, r'<div class="zcards mini">.*?</div>\s*</div>\s*</section>', '<div class="zcards mini">%s</div>\n    </div>\n  </section>' % mini_cards(z, l, hubphotos, None), 'mini')
    s = s.replace('octubre de 2026', 'noviembre de 2026').replace('October 2026', 'November 2026').replace('Oktober 2026', 'November 2026')
    return s

def patch_existing(z, l, hubphotos):
    s = read('%s-%s-sacoma.html' % (PFX[l], SLUG[z]))
    s = fix_free(s, l)
    s = rx(s, r'<div class="zcards mini">.*?</div>\s*</div>\s*</section>', '<div class="zcards mini">%s</div>\n    </div>\n  </section>' % mini_cards(z, l, hubphotos, None), 'mini')
    if z in ZI:
        s = rx(s, r'(<div class="hero-img reveal">).*?(</div>\s*</div>\s*</section>)', '<div class="hero-img reveal"><img data-zh="%s" src="%s" alt="%s" width="1920" height="1080"></div>\n    </div>\n  </section>' % (z, GIF, esc(NAME[z][l])), 'heroimg')
    return s

def build_hub(l, hubphotos, hubdescs):
    s = read(HUB[l]); t = T[l]
    cards = []
    for z in ORDER:
        n, p = HUBSTAT.get(z, (None, None))
        small = esc(t['ask']) if z == 'cmillor' else t['small'].format(n=n, p=fmtnum(l, p))
        desc = HUBDESC[z][l] if z in HUBDESC else hubdescs[z]
        cards.append('<a class="zcard reveal" href="%s">%s<div><h3>%s</h3><p>%s</p><small>%s</small></div></a>' % (url(z, l), hub_card_img(z, l, hubphotos), esc(NAME[z][l]), desc if z not in HUBDESC else esc(desc), small))
    s = rx(s, r'<div class="zcards hub">.*?</div></a></div>', '<div class="zcards hub">%s</div>' % ''.join(cards), 'hubcards')
    alt = {'es': 'Mapa de Mallorca por zonas', 'en': 'Map of Mallorca by area', 'de': 'Karte von Mallorca nach Regionen'}[l]
    s = rx(s, r'(<div class="hero-img reveal">).*?(</div>\s*</div>\s*</section>)', '<div class="hero-img reveal"><img data-zh="mapa" src="%s" alt="%s" width="1920" height="1080"></div>\n    </div>\n  </section>' % (GIF, alt), 'hubhero')
    s = s.replace('octubre de 2026', 'noviembre de 2026').replace('October 2026', 'November 2026').replace('Oktober 2026', 'November 2026')
    s = re.sub(r'<div class="ctas reveal"><a class="btn btn-or" href="([^"]*)">[^<]*</a><a class="btn btn-ln" href="#zonas">[^<]*</a></div>',
               lambda m: '<div class="ctas reveal"><a class="btn btn-or" href="%s">%s</a></div>' % (m.group(1), {'es': 'Ver todos los inmuebles', 'en': 'See all properties', 'de': 'Alle Immobilien ansehen'}[l]), s, count=1)
    items = ', '.join('{"@type": "ListItem", "position": %d, "name": "%s", "url": "%s"}' % (i + 1, NAME[z][l], url(z, l)) for i, z in enumerate(ORDER))
    s = rx(s, r'"@type": "ItemList", "itemListElement": \[.*?\]\}', '"@type": "ItemList", "itemListElement": [%s]}' % items, 'itemlist')
    names = {'es': 'Sa Coma, Cala Millor, Son Servera, Cala Ratjada, Portocolom, Manacor y Palma', 'en': 'Sa Coma, Cala Millor, Son Servera, Cala Ratjada, Portocolom, Manacor and Palma', 'de': 'Sa Coma, Cala Millor, Son Servera, Cala Ratjada, Portocolom, Manacor und Palma'}[l]
    s = re.sub(r'Sa Coma, Cala Millor, Cala Ratjada, Manacor, Portocolom (y|and|und) Palma', names, s)
    # avisos "sin compromiso"
    s = s.replace(' y sin compromiso.', '.').replace('personal, no-obligation advice', 'personal advice').replace('persönlich und unverbindlich', 'persönlich')
    return s


SERV = {'es': 'servicios-sacoma.html', 'en': 'services-sacoma.html', 'de': 'dienste-sacoma.html'}
OLDLOGO = 'https://media.egorealestate.com/ORIGINAL/b0f557b5-10e0-430b-ac8f-4cb3e2d3a6d2.png'
import base64 as _b64
NEWLOGO = 'data:image/png;base64,' + _b64.b64encode(open('/Users/theboss/CLAUDE RAINER/logo-cabecera/logo-sacoma-rojo-web.png', 'rb').read()).decode()

def sitewide(s, l):
    """Cambios globales de la web que estas paginas no habian recibido: barra fija fuera, linea separadora,
    boton de Google, logo nuevo y casita alineada. Los textos salen de las paginas ya publicadas (servicios)."""
    ref = open(OUT + SERV[l], encoding='utf8').read()
    barsp = re.search(r'<style id="bar-off">.*?</style><style id="sp-fix">.*?</style>', ref, re.S).group(0)
    gg = re.search(r'<style id="gg-btn">.*?</style>', ref, re.S).group(0)
    btn = re.search(r'<a class="btn btn-gg".*?</a>', ref, re.S).group(0)
    if 'id="bar-off"' not in s and 'nav.bar{display:none!important}' not in s:
        s = s.replace('</head>', barsp + gg + '</head>', 1)
    if 'class="btn btn-gg"' not in s and 'class="btn btn-nl"' in s:
        s = re.sub(r'(<a class="btn btn-nl".*?</a>)', lambda m: m.group(1) + btn, s, count=1, flags=re.S)
    s = re.sub(r'<img src="' + re.escape(OLDLOGO) + r'" alt="Inmobiliaria Sa Coma"( width="50" height="56")?',
               '<img src="' + NEWLOGO + '" alt="Inmobiliaria Sa Coma" width="56" height="62"', s)
    s = s.replace('.menu>li>a.home{padding:10px 10px}', '.menu>li>a.home{padding:7.25px 10px}')
    return s

# ---------- galeria: cada foto abre su inmueble ----------
PCODE = {'9528073': 8323115, '25208859': 21439533, '30169358': 25884498, '27553024': 23537019, '29228627': 25703289,
         '30850850': 26444631, '29126161': 24935874, '31142111': 26717418, '29621498': 25388407, '30281726': 25949201,
         '30868956': 26746888, '29249372': 25058059, '30707368': 26328758, '30853640': 26465204, '30076134': 25944104,
         '30872490': 26550420, '27876490': 24003479}
PRICE = {8323115: 1780000, 21439533: 474000, 23537019: 436000, 24003479: 1100000, 24935874: 1750000, 25058059: 1900000,
         25388407: 315700, 25703289: 1495000, 25944104: 495000, 25884498: 300000, 25949201: 474000, 26328758: 4900000,
         26444631: 3995000, 26465204: 790000, 26746888: 2950000, 26550420: 469000, 26717418: 367500}
PLACE = {8323115: 'Son Servera', 21439533: 'Son Servera', 23537019: 'Canyamel', 24003479: 'Sa Coma', 24935874: 'Portocolom',
         25058059: 'Cales de Mallorca', 25388407: 'Portocolom', 25703289: 'Cala Mesquida', 25944104: 'Sa Coma', 25884498: 'Son Servera',
         25949201: 'Manacor', 26328758: 'Palma', 26444631: 'Canyamel', 26465204: 'Palma', 26746888: 'Manacor', 26550420: 'Sa Coma', 26717418: 'Portocolom'}
PURL = {  # direccion de la ficha y titulo en cada idioma
 'es': {8323115: ('finca-con-piscina-con-vistas-despejadas-en-zona-exclusiva', 'Finca con piscina con vistas despejadas en zona exclusiva'),
        21439533: ('suelo-urbano-edificable-con-vistas-al-mar-y-licencia-de-obra', 'Suelo urbano edificable con vistas al mar y licencia de obra'),
        23537019: ('apartamento-en-canyamel-talaies-a0a', 'Apartamento en Canyamel - Talaies A0a'),
        24003479: ('elegante-villa-mediterranea', 'Elegante villa mediterránea'),
        24935874: ('chalet-de-nueva-construccion-con-piscina', 'Chalet de nueva construcción con piscina'),
        25058059: ('finca-rustica-con-vistas-panoramicas-al-mar', 'Finca rústica con vistas panorámicas al mar'),
        25388407: ('apartamento-en-portocolom-arosa-207', 'Apartamento en Portocolom - Arosa 207'),
        25703289: ('villa-con-impresionantes-vistas-al-mar', 'Villa con impresionantes vistas al mar'),
        25944104: ('planta-baja-con-acceso-directo-a-la-playa', 'Planta baja con acceso directo a la playa'),
        25884498: ('5-de-rentabilidad-garantizada-en-resort-de-golf', '5% de rentabilidad garantizada en resort de golf'),
        25949201: ('apartamento-con-vistas-al-mar', 'Apartamento con vistas al mar'),
        26328758: ('exclusiva-villa-de-lujo-con-torreon-de-inspiracion-ibicenca', 'Exclusiva villa de lujo con torreón de inspiración ibicenca'),
        26444631: ('chalet-de-lujo-en-primera-linea-de-mar', 'Chalet de lujo en primera línea de mar'),
        26465204: ('planta-baja-con-piscina-en-nou-llevant', 'Planta baja con piscina en Nou Llevant'),
        26746888: ('exclusiva-finca-de-nueva-construccion-con-vistas-al-mar', 'Exclusiva finca de nueva construcción con vistas al mar'),
        26550420: ('apartamento-en-residencial-green-garden', "Apartamento en Residencial 'Green Garden'"),
        26717418: ('apartamento-en-portocolom-playamonte-c102', 'Apartamento en Portocolom - Playamonte C102')},
 'en': {8323115: ('fantastic-country-house-with-pool-in-an-exclusive-location', 'Fantastic country house with pool in an exclusive location'),
        21439533: ('buildable-urban-plot-with-sea-views-and-building-license', 'Buildable urban plot with sea views and building licence'),
        23537019: ('apartment-in-canyamel-talaies-a0a', 'Apartment in Canyamel - Talaies A0a'),
        24003479: ('elegant-mediterranean-villa', 'Elegant Mediterranean villa'),
        24935874: ('new-built-villa-with-swimming-pool', 'New built villa with swimming pool'),
        25058059: ('rustic-finca-with-panoramic-sea-views', 'Rustic finca with panoramic sea views'),
        25388407: ('apartment-in-portocolom-arosa-207', 'Apartment in Portocolom - Arosa 207'),
        25703289: ('villa-with-breathtaking-sea-view', 'Villa with breathtaking sea view'),
        25944104: ('ground-floor-apartment-with-direct-access-to-the-beach', 'Ground floor apartment with direct access to the beach'),
        25884498: ('5-guaranteed-interest-returns-in-a-golf-resort', '5% guaranteed interest returns in a golf resort'),
        25949201: ('apartment-with-sea-view', 'Apartment with sea view'),
        26328758: ('exclusive-luxury-villa-with-an-ibiza-inspired-tower', 'Exclusive luxury villa with an Ibiza-inspired tower'),
        26444631: ('luxury-frontline-seafront-villa', 'Luxury frontline seafront villa'),
        26465204: ('ground-floor-apartment-with-swimming-pool-in-nou-llevant', 'Ground-floor apartment with swimming pool in Nou Llevant'),
        26746888: ('exclusive-newly-built-finca-with-sea-views', 'Exclusive newly built finca with sea views'),
        26550420: ('apartment-in-condominium-green-garden', "Apartment in condominium 'Green Garden'"),
        26717418: ('apartment-in-portocolom-playamonte-c102', 'Apartment in Portocolom - Playamonte C102')},
 'de': {8323115: ('traumhafte-finca-mit-pool-in-exklusiver-lage', 'Traumhafte Finca mit Pool in exklusiver Lage'),
        21439533: ('fabelhaftes-baugrundstuck-urbano-mit-meerblick-und-baugenehmigung', 'Fabelhaftes Baugrundstück mit Meerblick und Baugenehmigung'),
        23537019: ('wohnung-in-canyamel-talaies-a0a', 'Wohnung in Canyamel - Talaies A0a'),
        24003479: ('elegante-mediterrane-villa', 'Elegante mediterrane Villa'),
        24935874: ('neubau-einfamilienhaus-mit-pool', 'Neubau Einfamilienhaus mit Pool'),
        25058059: ('rustikale-finca-mit-panoramischem-meerblick', 'Rustikale Finca mit panoramischem Meerblick'),
        25388407: ('wohnung-in-portocolom-arosa-207', 'Wohnung in Portocolom - Arosa 207'),
        25703289: ('villa-mit-atemberaubendem-meerblick', 'Villa mit atemberaubendem Meerblick'),
        25944104: ('eg-wohnung-mit-direktem-zugang-zum-strand', 'EG-Wohnung mit direktem Zugang zum Strand'),
        25884498: ('5-garantierter-rendite-in-einem-golf-resort', '5% garantierte Rendite in einem Golf Resort'),
        25949201: ('wohnung-mit-meerblick', 'Wohnung mit Meerblick'),
        26328758: ('exklusive-luxusvilla-mit-ibizenkisch-inspiriertem-turm', 'Exklusive Luxusvilla mit ibizenkisch inspiriertem Turm'),
        26444631: ('luxuriose-villa-in-erster-meereslinie', 'Luxuriöse Villa in erster Meereslinie'),
        26465204: ('erdgeschosswohnung-mit-pool-in-nou-llevant', 'Erdgeschosswohnung mit Pool in Nou Llevant'),
        26746888: ('exklusive-neubau-finca-mit-meerblick', 'Exklusive Neubau Finca mit Meerblick'),
        26550420: ('wohnung-in-der-beliebten-anlage-green-garden', "Wohnung in der beliebten Anlage 'Green Garden'"),
        26717418: ('wohnung-in-portocolom-playamonte-c102', 'Wohnung in Portocolom - Playamonte C102')},
}
PATH = {'es': BASE + 'inmueble/%s/%d', 'en': BASE + 'en-gb/property/%s/%d', 'de': BASE + 'de-de/immobilie/%s/%d'}

def linkgal(s, l):
    m = re.search(r'<div class="zgal reveal">(.*?)</div>', s, re.S)
    if not m or 'class="zg-i"' in m.group(1):
        return s
    def wrap(mm):
        img = mm.group(0); pc = re.search(r'/P(\d+)/', img)
        pid = PCODE.get(pc.group(1)) if pc else None
        if not pid or pid not in PURL[l]:
            return img
        slug, title = PURL[l][pid]
        img = re.sub(r'\balt="[^"]*"', 'alt="%s"' % esc(title).replace('"', '&quot;'), img, count=1)
        cap = '<span class="zg-c"><b>%s</b><i>%s &middot; %s</i></span>' % (esc(title), esc(PLACE[pid]), T[l]['eur'](PRICE[pid]))
        return '<a class="zg-i" href="%s">%s%s</a>' % (PATH[l] % (slug, pid), img, cap)
    new = re.sub(r'<img [^>]*>', wrap, m.group(1))
    return s[:m.start(1)] + new + s[m.end(1):]

GALCSS = ('.zall{text-align:center;margin-top:clamp(24px,3vw,36px)}.zg-i{position:relative;display:block;text-decoration:none;color:#fff;border-radius:var(--r,18px);overflow:hidden;box-shadow:0 24px 50px -36px rgba(0,0,0,.45)}'
          '.zgal .zg-i img{display:block;box-shadow:none;border-radius:0;transition:transform .5s}.zg-i:hover img{transform:scale(1.04)}'
          '.zg-c{position:absolute;left:0;right:0;bottom:0;padding:46px 16px 14px;display:grid;gap:3px;background:linear-gradient(180deg,rgba(0,0,0,0),rgba(0,0,0,.74))}'
          '.zg-c b{font-size:15px;font-weight:600;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}'
          '.zg-c i{font-style:normal;font-size:13px;font-weight:600;color:#ffb066}'
          '@media (max-width:620px){.zgal>.zg-i:nth-child(3){display:none}.zg-c{padding:34px 12px 10px}.zg-c b{font-size:13.5px}}')


# NOTA 2026-11-13: tras generar, aplicar tambien <style id="soc-coins"> (monedas de redes) y el boton unico de los hubs (ver todos los inmuebles).
ALLTXT = {'es': 'Ver todos los inmuebles', 'en': 'See all properties', 'de': 'Alle Immobilien ansehen'}
ALLURL = {'es': BASE + 'inmuebles', 'en': BASE + 'en-gb/properties', 'de': BASE + 'de-de/immobilien'}

def allbtn(s, l):
    """Boton centrado 'Ver todos los inmuebles' debajo de los inmuebles de la zona (listado completo)."""
    if 'class="zall' in s or 'class="zgal reveal"' not in s and 'class="zbul reveal"' not in s:
        return s
    btn = '\n      <div class="zall reveal"><a class="btn btn-or" href="%s">%s</a></div>' % (ALLURL[l], ALLTXT[l])
    m = re.search(r'<div class="zgal reveal">.*?</div>', s, re.S)
    if m:
        return s[:m.end()] + btn + s[m.end():]
    m = re.search(r'<ul class="zbul reveal">.*?</ul>\s*</div>', s, re.S)  # sin galeria (Cala Millor): tras el texto de la zona
    return s[:m.end()] + btn + s[m.end():] if m else s


# NOTA: tras generar, aplicar tambien <style id="card-igual"> (galerias y tarjetas al tamaño de los botones) - ver subir-todo/vender-sacoma.html

# NOTA: aplicar tambien <style id="hero-full"> (zonas-build/hero-full.css) a las paginas generadas: cabecera con foto de fondo.
def main():
    css = ('<style id="zonas-7">.zcard img[data-zi],.hero-img img[data-zh]{background:var(--soft,#f1eee8)}.zph{display:block;width:100%;aspect-ratio:4/3;background:var(--soft,#f1eee8)}.zph-hero{width:100%;aspect-ratio:16/10;border-radius:var(--r,18px);background:var(--soft,#f1eee8)}'
           '.zcards.hub,.zcards.mini{display:flex!important;flex-wrap:wrap;justify-content:center;gap:18px!important}'
           '.zcards.hub>a,.zcards.mini>a{grid-column:auto!important;flex:0 0 calc((100% - 54px)/4)!important;max-width:calc((100% - 54px)/4);min-width:0;box-sizing:border-box}'
           '.zcards.hub .zcard h3,.zcards.mini .zcard h3{font-size:16px}.zcards.hub .zcard p{font-size:13.5px;line-height:1.5}.zcards.hub .zcard div{padding:16px 18px 18px}'
           '@media (max-width:1000px){.zcards.hub>a,.zcards.mini>a{flex-basis:calc((100% - 18px)/2)!important;max-width:calc((100% - 18px)/2)}}'
           '@media (max-width:520px){.zcards.hub,.zcards.mini{gap:10px!important}.zcards.hub>a,.zcards.mini>a{flex-basis:calc((100% - 10px)/2)!important;max-width:calc((100% - 10px)/2)}.zcards.hub .zcard p{display:none}.zcards.hub .zcard div{padding:10px 12px 12px}.zcards.hub .zcard h3,.zcards.mini .zcard h3{font-size:14px}}</style>')
    written = []
    for l in LANGS:
        # fotos de hub actuales y descripciones de las zonas que no cambian
        hub = read(HUB[l]); hubphotos = {}; hubdescs = {}
        for m in re.finditer(r'<a class="zcard reveal" href="[^"]*?%s-([a-z\-]+)-sacoma\.html">(?:<img src="([^"]+)")?.*?<h3>(.*?)</h3><p>(.*?)</p>' % PFX[l], hub, re.S):
            slug = m.group(1)
            for z, sl in SLUG.items():
                if sl == slug:
                    hubphotos[z] = m.group(2); hubdescs[z] = m.group(4)
        pages = {}
        for z in ('servera', 'porto', 'manacor', 'cmillor'):
            pages['%s-%s-sacoma.html' % (PFX[l], SLUG[z])] = build_zone(z, l, hubphotos)
        for z in ('sacoma', 'ratjada', 'palma'):
            pages['%s-%s-sacoma.html' % (PFX[l], SLUG[z])] = patch_existing(z, l, hubphotos)
        pages[HUB[l]] = build_hub(l, hubphotos, hubdescs)
        for f, s in pages.items():
            assert '</head>' in s and s.count('</head>') == 1, f
            if 'id="soc-coins"' not in s:
                s = s.replace('</head>', re.search(r'<style id="soc-coins">.*?</style>', open(OUT + 'vender-sacoma.html', encoding='utf8').read(), re.S).group(0) + '</head>', 1)
            s = linkgal(s, l)
            s = allbtn(s, l)
            s = sitewide(s, l)
            s = s.replace('</head>', css.replace('</style>', GALCSS + '</style>') + '</head>')
            if 'data-zi=' in s or 'data-zh=' in s:
                s = s.replace('</body>', ZSCRIPT + '</body>', 1)
            assert 'ß' not in s or l != 'de' or 'ß' not in re.sub(r'<[^>]+>', '', s), 'ß en ' + f
            open(OUT + f, 'w', encoding='utf8').write(s)
            written.append(f)
    print(len(written), 'paginas'); print('\n'.join(sorted(written)))

if __name__ == '__main__':
    main()
