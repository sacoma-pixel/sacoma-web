#!/usr/bin/env python3
"""Anade una resena de Google la PRIMERA (la mas nueva) en las 6 paginas de testimonios y reparte las tarjetas de portada en paginas de 6.
Regla del propietario: la mas nueva primero; el numero de resenas lo cambia aparte quien toque las resenas (ES/EN/DE identico).
Uso: python3 tools/add_resena_google.py   (idempotente: no repite si el nombre ya esta). Texto ES = original de Google; EN/DE traducidos; aleman sin la Eszett."""
import re, base64, pathlib
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
NOMBRE = "Xisca Martin"          # Local Guide, 5 estrellas, "hace 5 dias" segun Google el 21/12/2026
TEXTO = {
 "es": "No podemos estar más contentas con el trato recibido por parte de Sebastián y Rainer. Desde el primer momento nos atendió con cercanía, profesionalidad y mucha paciencia y acompañándonos durante todo el proceso. Siempre estuvo pendiente de nosotras, resolvió todas nuestras dudas y nos transmitió mucha confianza y tranquilidad. Gracias a su trabajo hoy tenemos nuestra casa, el lugar que elegimos para quedarnos. Lo recomendamos sin ninguna duda a cualquiera que esté buscando casa y quiera sentirse bien acompañado de principio a fin.",
 "en": "We couldn't be happier with the service we received from Sebastián and Rainer. From the very first moment, they treated us with warmth, professionalism, and great patience, guiding us through the entire process. They were always attentive, answered all our questions, and instilled a great deal of confidence and peace of mind. Thanks to their work, we now have our home, the place we chose to call home. We wholeheartedly recommend them to anyone looking for a house and wanting to feel supported from beginning to end.",
 "de": "Wir könnten nicht zufriedener sein mit der Betreuung durch Sebastián und Rainer. Vom ersten Moment an haben sie uns mit Herzlichkeit, Professionalität und viel Geduld empfangen und uns durch den gesamten Prozess begleitet. Sie hatten immer ein offenes Ohr für uns, haben alle unsere Fragen beantwortet und uns viel Vertrauen und Ruhe vermittelt. Dank ihrer Arbeit haben wir heute unser Zuhause, den Ort, an dem wir bleiben wollten. Wir empfehlen sie ohne Zweifel allen weiter, die ein Haus suchen und sich von Anfang bis Ende gut begleitet fühlen möchten.",
}
assert "ß" not in TEXTO["de"]
SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 56 56'><circle cx='28' cy='28' r='28' fill='#6b4a3a'/>"
       "<text x='28' y='37' font-family='Arial,Helvetica,sans-serif' font-size='26' font-weight='600' fill='#fff' text-anchor='middle'>X</text></svg>")
AVATAR = "data:image/svg+xml;base64," + base64.b64encode(SVG.encode()).decode()
FILES = {"inicio-sacoma": ("es", True), "home-sacoma": ("en", True), "startseite-sacoma": ("de", True),
         "testimonios-sacoma": ("es", False), "testimonials-sacoma": ("en", False), "kundenstimmen-sacoma": ("de", False)}
CARD_RE = re.compile(r'<figure class="tcard">.*?</figure>', re.S)
for n, (lang, home) in FILES.items():
    p = SITE / (n + ".html"); s = p.read_text(encoding="utf-8")
    if NOMBRE in s: print(n, "ya estaba"); continue
    if home:
        a = s.index('<div class="ttrack" id="ttrack">') + len('<div class="ttrack" id="ttrack">')
        b = s.index('</figure></div>', [m.end() for m in CARD_RE.finditer(s, a)][-1] - len('</figure>')) + len('</figure></div>')
        region = s[a:b]
        cards = CARD_RE.findall(region)
        rebuilt = "".join('<div class="tpage">' + "".join(cards[i:i+6]) + '</div>' for i in range(0, len(cards), 6))
        assert rebuilt == region, (n, "la region no se reconstruye igual: no toco nada")
    else:
        a = s.index('<div class="rgrid" id="rgrid">') + len('<div class="rgrid" id="rgrid">')
        cards = None
    first = CARD_RE.search(s, a).group(0)
    new = re.sub(r'src="[^"]*"', 'src="' + AVATAR + '"', first, count=1)
    new = re.sub(r'alt="[^"]*"', 'alt="' + NOMBRE + '"', new, count=1)
    new = re.sub(r'<b>[^<]*</b>', '<b>' + NOMBRE + '</b>', new, count=1)
    new = re.sub(r'<p>.*?</p>', lambda m: '<p>“' + TEXTO[lang] + '”</p>', new, count=1, flags=re.S)
    assert new != first and NOMBRE in new
    if home:
        allc = [new] + cards
        out = "".join('<div class="tpage">' + "".join(allc[i:i+6]) + '</div>' for i in range(0, len(allc), 6))
        s = s[:a] + out + s[b:]
        print(n, "tarjetas", len(cards), "->", len(allc), "paginas", -(-len(allc)//6))
    else:
        s = s[:a] + new + s[a:]
        print(n, "tarjeta anadida la primera")
    p.write_text(s, encoding="utf-8")
