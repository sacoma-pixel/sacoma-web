#!/usr/bin/env python3
"""Anade resenas de Google (la MAS NUEVA PRIMERA) en las 6 paginas de testimonios y reparte las tarjetas de portada en paginas de 6.
Regla del propietario: la mas nueva primero (por fecha, no por estrellas); el numero de resenas se cambia aparte (ES/EN/DE identico).
Uso: python3 tools/add_resena_google.py   (idempotente: salta las que ya estan por nombre). Para anadir una nueva: ponerla ARRIBA en REVIEWS.
Texto ES = el de Google (original o su traduccion al espanol); EN/DE traducidos; aleman con ä/ö/ü y nunca la Eszett (doble s)."""
import re, base64, pathlib
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
REVIEWS = [  # de la mas nueva a la mas antigua
 {"nombre": "Marisa Reyes Duran", "letra": "M", "color": "#2e7d6f", "foto": "https://www.sacoma.es/avatar-marisa-reyes.webp",   # foto recortada de la captura del propietario (30/12/2026); site/avatar-marisa-reyes.webp   # Google: 5 estrellas, "hace 5 dias" el 30/12/2026; original en catalan, texto ES = traduccion de Google
  "texto": {
   "es": "Cinco estrellas quedan cortas para valorar a este gran equipo de profesionales. Me he sentido escuchada, asesorada y acompañada en todo momento. Su profesionalidad es indiscutible, pero su calidad humana es lo que realmente marca la diferencia. ¡Gracias a todo el equipo por hacer tan fácil lo que no siempre lo es!",
   "en": "Five stars fall short of rating this great team of professionals. I felt listened to, advised and supported every step of the way. Their professionalism is beyond question, but their human quality is what truly makes the difference. Thank you to the whole team for making so easy what is not always easy!",
   "de": "Fünf Sterne reichen nicht aus, um dieses grossartige Team von Profis zu bewerten. Ich habe mich jederzeit gehört, beraten und begleitet gefühlt. Ihre Professionalität steht ausser Frage, aber ihre menschliche Qualität macht wirklich den Unterschied. Vielen Dank an das gesamte Team, dass es so einfach gemacht hat, was nicht immer einfach ist!"}},
 {"nombre": "Xisca Martin", "letra": "X", "color": "#6b4a3a",       # Local Guide, 5 estrellas, "hace 5 dias" el 21/12/2026
  "texto": {
   "es": "No podemos estar más contentas con el trato recibido por parte de Sebastián y Rainer. Desde el primer momento nos atendió con cercanía, profesionalidad y mucha paciencia y acompañándonos durante todo el proceso. Siempre estuvo pendiente de nosotras, resolvió todas nuestras dudas y nos transmitió mucha confianza y tranquilidad. Gracias a su trabajo hoy tenemos nuestra casa, el lugar que elegimos para quedarnos. Lo recomendamos sin ninguna duda a cualquiera que esté buscando casa y quiera sentirse bien acompañado de principio a fin.",
   "en": "We couldn't be happier with the service we received from Sebastián and Rainer. From the very first moment, they treated us with warmth, professionalism, and great patience, guiding us through the entire process. They were always attentive, answered all our questions, and instilled a great deal of confidence and peace of mind. Thanks to their work, we now have our home, the place we chose to call home. We wholeheartedly recommend them to anyone looking for a house and wanting to feel supported from beginning to end.",
   "de": "Wir könnten nicht zufriedener sein mit der Betreuung durch Sebastián und Rainer. Vom ersten Moment an haben sie uns mit Herzlichkeit, Professionalität und viel Geduld empfangen und uns durch den gesamten Prozess begleitet. Sie hatten immer ein offenes Ohr für uns, haben alle unsere Fragen beantwortet und uns viel Vertrauen und Ruhe vermittelt. Dank ihrer Arbeit haben wir heute unser Zuhause, den Ort, an dem wir bleiben wollten. Wir empfehlen sie ohne Zweifel allen weiter, die ein Haus suchen und sich von Anfang bis Ende gut begleitet fühlen möchten."}},
]
for r in REVIEWS: assert "ß" not in r["texto"]["de"], r["nombre"]
def avatar(letra, color):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 56 56'><circle cx='28' cy='28' r='28' fill='%s'/>"
           "<text x='28' y='37' font-family='Arial,Helvetica,sans-serif' font-size='26' font-weight='600' fill='#fff' text-anchor='middle'>%s</text></svg>") % (color, letra)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
FILES = {"inicio-sacoma": ("es", True), "home-sacoma": ("en", True), "startseite-sacoma": ("de", True),
         "testimonios-sacoma": ("es", False), "testimonials-sacoma": ("en", False), "kundenstimmen-sacoma": ("de", False)}
CARD_RE = re.compile(r'<figure class="tcard">.*?</figure>', re.S)
def chunk(cards): return "".join('<div class="tpage">' + "".join(cards[i:i+6]) + '</div>' for i in range(0, len(cards), 6))
for n, (lang, home) in FILES.items():
    p = SITE / (n + ".html"); s = p.read_text(encoding="utf-8"); cambios = 0
    for rv in reversed(REVIEWS):                       # la mas antigua primero, para que la mas nueva acabe arriba
        s0 = p.read_text(encoding="utf-8") if cambios else s
        s = s0
        if rv["nombre"] in s:
            # ya esta: si ahora tiene foto y la tarjeta aun lleva la inicial (svg), se cambia solo la imagen
            if rv.get("foto"):
                m = re.search(r'(<figure class="tcard"><header><img src=")(data:image/svg\+xml[^"]*)(" alt="' + re.escape(rv["nombre"]) + '")', s)
                if m:
                    s = s[:m.start(2)] + rv["foto"] + s[m.end(2):]; p.write_text(s, encoding="utf-8"); cambios += 1
                    print(n, "foto puesta a:", rv["nombre"])
            continue
        if home:
            a = s.index('<div class="ttrack" id="ttrack">') + len('<div class="ttrack" id="ttrack">')
            b = s.index('</figure></div>', [m.end() for m in CARD_RE.finditer(s, a)][-1] - len('</figure>')) + len('</figure></div>')
            cards = CARD_RE.findall(s[a:b]); assert chunk(cards) == s[a:b], (n, "la region no se reconstruye igual: no toco nada")
        else:
            a = s.index('<div class="rgrid" id="rgrid">') + len('<div class="rgrid" id="rgrid">'); cards = None
        first = CARD_RE.search(s, a).group(0)
        new = re.sub(r'src="[^"]*"', 'src="' + (rv.get("foto") or avatar(rv["letra"], rv["color"])) + '"', first, count=1)
        new = re.sub(r'alt="[^"]*"', 'alt="' + rv["nombre"] + '"', new, count=1)
        new = re.sub(r'<b>[^<]*</b>', '<b>' + rv["nombre"] + '</b>', new, count=1)
        new = re.sub(r'<p>.*?</p>', lambda m: '<p>“' + rv["texto"][lang] + '”</p>', new, count=1, flags=re.S)
        assert new != first and rv["nombre"] in new
        s = (s[:a] + chunk([new] + cards) + s[b:]) if home else (s[:a] + new + s[a:])
        p.write_text(s, encoding="utf-8"); cambios += 1
        print(n, "anadida:", rv["nombre"], "-> tarjetas", (len(cards) + 1) if home else "(grid)")
    if not cambios: print(n, "ya estaban todas")
