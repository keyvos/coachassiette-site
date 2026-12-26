#!/usr/bin/env python3
"""Fabrique le site coachassiette.fr dans le dossier « site/ ».
Tout ce qui peut changer est dans CONFIG : l'adresse de l'app, le téléphone, etc.
Lancer : python3 build.py
"""
import os, re, shutil, json, html

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
OUT = os.path.join(HERE, 'site')
LATER = os.path.join(HERE, 'a-publier-plus-tard')

CONFIG = {
    'SITE': 'https://coachassiette.fr',
    # Adresse de l'app web. À changer en une seule ligne le jour où l'app passe sur app.coachassiette.fr
    'APP': 'https://keyvos.github.io/coach-assiette/',
    'EMAIL': 'coachassiette@gmail.com',
    'PHONE': '06 20 15 36 65',   # donné par Seb le 1/12/2026 (mentions légales)
    'OWNER': 'Sébastien Bassous',
    'SIREN': '794 779 595',
    'ADDRESS': '173 rue de Courcelles, 75017 Paris, France',
    # Phase de test (n° 195, 3/12/2026) : l'app est gratuite, le site le dit.
    # Mettre False au lancement pour revenir aux textes « 48 h d'essai », puis python3 build.py.
    'PHASE_TEST': True,
    'FIN_ESSAI': '1er février 2027',   # 5/12/2026 : essai gratuit pour tous jusqu'à cette date (demande de Seb)
}
C = CONFIG

# ---------- petits outils ----------
NBSP, NNBSP = ' ', ' '

def typo(s):
    """Espaces insécables à la française, hors balises HTML."""
    parts = re.split(r'(<[^>]+>)', s)
    for i, p in enumerate(parts):
        if p.startswith('<'):
            continue
        p = re.sub(r' (\?|!|;)', NNBSP + r'\1', p)
        p = re.sub(r' :(\s|$)', NBSP + r':\1', p)
        p = p.replace('« ', '«' + NBSP).replace(' »', NBSP + '»')
        p = re.sub(r'(\d) (€|h\b|g\b|kcal|min\b|jours?\b|mois\b|ans\b|clients?\b|%|séances?\b|exercices\b|langues\b|kg\b|s\b|L\b)', r'\1' + NBSP + r'\2', p)
        p = re.sub(r'(\d) (\d{3})\b', r'\1' + NBSP + r'\2', p)
        parts[i] = p
    return ''.join(parts)

LOGO = ('<svg viewBox="0 0 512 512" aria-hidden="true" focusable="false"><rect width="512" height="512" rx="104" fill="#2C7868"/>'
        '<circle cx="256" cy="256" r="110" fill="none" stroke="#F5FAF8" stroke-width="88"/><circle cx="340" cy="108" r="36" fill="#E0A43A"/></svg>')
RING = ('<svg viewBox="0 0 120 120" aria-hidden="true" focusable="false"><circle cx="58" cy="62" r="40" fill="none" stroke="#2C7868" stroke-width="22"/>'
        '<circle cx="92" cy="22" r="12" fill="#E0A43A"/></svg>')

ICONS = {
    'cuisine': '<path d="M4 10h16v6a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z"/><path d="M2 10h20"/><path d="M9 6.5c0-1.2 1-1.8 1-3M14 6.5c0-1.2 1-1.8 1-3"/>',
    'sport': '<path d="M6 7v10M3 9.5v5M18 7v10M21 9.5v5M6 12h12"/>',
    'jour': '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
    'coach': '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2c2.9.3 5 2.6 5 5.8"/>',
    'acces': '<path d="M3 18l5-12 5 12M4.8 14h6.4M14.5 18l3-7 3 7M15.6 16h3.8"/>',
    'data': '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
}

def ico(name):
    return '<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24">' + ICONS[name] + '</svg></span>'

def esc(s):
    return html.escape(s, quote=True)

# ---------- gabarit commun ----------
def head(title, desc, path, noindex=False):
    canon = C['SITE'] + '/' + ('' if path == 'index.html' else path)
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#2C7868">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Coach Assiette">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{C['SITE']}/assets/img/partage.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="assets/fonts/nunito-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
<script src="assets/site.js" defer></script>
'''

def header_bare():
    return f'''</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="top">
  <div class="wrap top-in">
    <span class="brand">{LOGO}<span>Coach Assiette</span></span>
  </div>
</header>
<main id="contenu">
'''

def footer_bare():
    return f'''</main>
<footer class="foot">
  <div class="wrap">
    <ul class="foot-bare">
      <li><a href="suppression-compte.html">Supprimer mon compte</a></li>
      <li><a href="confidentialite.html">Politique de confidentialité</a></li>
      <li><a href="conditions.html">Conditions d’utilisation</a></li>
      <li><a href="mentions-legales.html">Mentions légales</a></li>
    </ul>
    <div class="legal">
      <p>Coach Assiette™ est une marque déposée à l’INPI (France). © 2026 Coach Assiette. Tous droits réservés.</p>
      <p>Contact : <a href="mailto:{C['EMAIL']}">{C['EMAIL']}</a></p>
    </div>
  </div>
</footer>
</body>
</html>
'''

def header(active=''):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ''
        return f'<a href="{href}"{cur}>{label}</a>'
    home = '' if active == 'home' else './'
    return f'''</head>
<body>
<a class="acces-mv" href="{C['APP']}?acces=choix"><span aria-hidden="true">👁️</span> Accès malvoyant et non voyant</a>
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="./" aria-label="Coach Assiette, accueil">{LOGO}<span>Coach Assiette</span></a>
    <a class="btn btn-miel btn-petit top-cta" href="{C['APP']}">Essai gratuit</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu<span class="bars" aria-hidden="true"></span></button>
    <nav id="nav" class="nav" aria-label="Menu principal">
      {a(home + '#fonctions', 'L’app', 'app')}
      {a(home + '#tarifs', 'Tarifs', 'tarifs')}
      {a('coachs.html', 'Coachs', 'coachs')}
      {a('assistance.html', 'Aide', 'aide')}
      <a class="btn btn-miel btn-petit" href="{C['APP']}">Essayer gratuitement</a>
    </nav>
  </div>
</header>
<main id="contenu">
'''

def footer(sticky=None):
    st = ''
    if sticky:
        st = f'<div class="sticky-cta" aria-hidden="true"><a class="btn btn-miel" href="{C["APP"]}" tabindex="-1">{sticky}</a></div>\n'
    return f'''</main>
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="./">{LOGO}<span>Coach Assiette</span></a>
        <p style="margin-top:14px;max-width:34ch">Photographie ton assiette, comprends ce que tu manges, avance seul ou avec ton coach.</p>
        <p>Bientôt sur l’App Store et Google Play.</p>
      </div>
      <div>
        <h2>Coach Assiette</h2>
        <ul>
          <li><a href="{C['APP']}">Ouvrir l’app</a></li>
          <li><a href="./#tarifs">Tarifs</a></li>
          <li><a href="coachs.html">Pour les coachs</a></li>
          <li><a href="payer-sur-le-site.html">Médailles et abonnement du site</a></li>
          <li><a href="assistance.html">Aide et contact</a></li>
        </ul>
      </div>
      <div>
        <h2>Informations</h2>
        <ul>
          <li><a href="suppression-compte.html">Supprimer mon compte</a></li>
          <li><a href="confidentialite.html">Politique de confidentialité</a></li>
          <li><a href="conditions.html">Conditions d’utilisation</a></li>
          <li><a href="mentions-legales.html">Mentions légales</a></li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <p>Coach Assiette™ est une marque déposée à l’INPI (France). © 2026 Coach Assiette. Tous droits réservés.</p>
      <p>Contact : <a href="mailto:{C['EMAIL']}">{C['EMAIL']}</a></p>
    </div>
  </div>
</footer>
{st}</body>
</html>
'''

def page(path, title, desc, body, active='', sticky=None, noindex=False, folder=None, bare=False):
    # bare=True : pages données aux stores (confidentialité, suppression) sans lien vers l'app, les tarifs ni le paiement
    if bare:
        body = re.sub(r'<a href="(?:assistance\.html|coachs\.html|\./[^"]*)">(.*?)</a>', r'\1', body)
        out = head(title, desc, path, noindex) + header_bare() + typo(body) + footer_bare()
    else:
        out = head(title, desc, path, noindex) + header(active) + typo(body) + footer(sticky)
    out = re.sub(r'\n{3,}', '\n\n', out)
    d = folder or OUT
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, path), 'w', encoding='utf-8') as f:
        f.write(out)

# ---------- contenus partagés ----------
APP = C['APP']

# ---------- textes qui changent avec la phase de test (n° 195) ----------
PT = C.get('PHASE_TEST', False)
# 6/12/2026 (Seb) : l'essai gratuit va aussi jusqu'au 1er février 2027 pour les coachs ; ensuite, 7 jours pour chaque nouveau coach.
C_BTN = 'Essayer gratuitement' if PT else 'Essayer 7 jours gratuitement'
C_ESSAI = (f'Essai gratuit jusqu’au {C["FIN_ESSAI"]}, sans carte bancaire (ensuite, 7 jours pour chaque nouveau coach).' if PT else '7 jours d’essai gratuit, sans carte bancaire.')
C_STEP = (f'ton essai gratuit commence : tout est ouvert jusqu’au {C["FIN_ESSAI"]}, sans carte bancaire' if PT else 'ton essai gratuit de 7 jours commence : tout est ouvert, sans carte bancaire')
C_META = (f'Essai gratuit jusqu’au {C["FIN_ESSAI"]}.' if PT else '7 jours d’essai.')
FAQ_APRES_48H = ('<details><summary>Et après les 48 h d’essai ?</summary><div class="ans"><p>Tu choisis ta formule pour garder '
                 'l’analyse des photos et les conseils de ton coach. Si tu ne choisis rien, tes repas et tes données restent là, '
                 'et tu peux revenir quand tu veux.</p></div></details>')
FAQ_GRATUIT = ('<details><summary>C’est vraiment gratuit ?</summary><div class="ans"><p>Oui : jusqu’au ' + C['FIN_ESSAI'] + ', tout est '
               'ouvert et gratuit, sans carte bancaire. Ensuite, 48 h d’essai, puis la formule de ton choix ; tu seras prévenu avant. '
               'Tes repas et tes données restent là.</p></div></details>')
TXT = {
    'cta': 'Télécharger gratuitement l’application Coach Assiette' if PT else 'Essayer gratuitement pendant 48 h',
    'sticky': 'Télécharger gratuitement' if PT else 'Essayer gratuitement pendant 48 h',
    'essai': (f'<p class="essai-date">🎁 Essai gratuit de l’application jusqu’au {C["FIN_ESSAI"]}</p>' if PT else ''),
    'reassure': (f'Sans carte bancaire, tout est ouvert. À partir du {C["FIN_ESSAI"].replace(" 2027", "")} : <a href="#tarifs">les tarifs, juste en dessous</a>.' if PT
                 else 'Sans carte bancaire. Tout est ouvert pendant l’essai.'),
    'banner': '',   # 5/12 : remplacé par la ligne « Essai gratuit jusqu’au … » sous le bouton
    'tarifs_h': f'À partir du {C["FIN_ESSAI"]}' if PT else 'Essaie 48 h, puis choisis',
    'tarifs_lead': (f'Jusqu’au {C["FIN_ESSAI"].replace(" 2027", "")}, tout est ouvert et gratuit, sans carte bancaire. Ensuite : 48 h d’essai '
                    'gratuit, puis la formule de ton choix, sans engagement au mois. Tu seras prévenu avant.' if PT
                    else 'Pendant l’essai, tout est ouvert, sans carte bancaire. Ensuite, une formule simple, sans engagement au mois.'),
    'plan_btn': 'Télécharger gratuitement' if PT else 'Commencer l’essai gratuit',
    'abo': 'Tu veux t’abonner dès maintenant ?' if PT else 'Ton essai est terminé ?',
    'faq': FAQ_GRATUIT if PT else FAQ_APRES_48H,
    'prix_aide': ('Jusqu’au ' + C['FIN_ESSAI'] + ', l’app est gratuite, sans carte bancaire. Ensuite : 48 h d’essai gratuit, '
                  'puis 9,99 € par mois (Nutrition), 14,99 € par mois (Nutrition + Sport) ou 99,99 € par an, tout compris ; '
                  'tu seras prévenu avant.' if PT
                  else '48 h d’essai gratuit sans carte bancaire, puis 9,99 € par mois (Nutrition), 14,99 € par mois '
                       '(Nutrition + Sport) ou 99,99 € par an, tout compris.'),
    'meta': f'Gratuit jusqu’au {C["FIN_ESSAI"]}, sans carte bancaire.' if PT else '48 h d’essai gratuit, sans carte bancaire.',
}


def video_block(slug, title_id, title, lead, band='band'):
    """Section vidéo : n'apparaît que si src/assets/video/<slug>.mp4 existe (préparé par outils/prep_video.sh)."""
    mp4 = os.path.join(SRC, 'assets', 'video', slug + '.mp4')
    if not os.path.exists(mp4):
        return ''
    poster = f'assets/video/{slug}.jpg'
    return f'''
<section class="{band}" aria-labelledby="{title_id}">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="{title_id}">{title}</h2>
      <p class="lead muted">{lead}</p>
    </div>
    <div class="vid">
      <video controls playsinline preload="none" poster="{poster}" width="1280" height="720" aria-describedby="{title_id}-d">
        <source src="assets/video/{slug}.mp4" type="video/mp4">
      </video>
    </div>
    <p id="{title_id}-d" class="vid-note muted">Vidéo avec musique, sans paroles. Tout ce qu’elle montre est écrit à l’écran.</p>
  </div>
</section>
'''

def sim_block(title_id='sim-t', intro='', hl='h3'):
    return f'''<div class="sim" data-sim>
  <{hl} id="{title_id}" class="sr-only">Simulateur du forfait coach</{hl}>
  {intro}
  <label for="{title_id}-r">Clients abonnés à l’app : <output class="n" for="{title_id}-r">5</output></label>
  <input id="{title_id}-r" type="range" min="0" max="20" step="1" value="5">
  <ul class="sim-rows" aria-live="polite">
    <li data-base="49"><span><span class="nm">Coach</span><br><span class="was">49 € par mois</span></span><span class="now">24 €</span></li>
    <li data-base="69"><span><span class="nm">Coach Pro</span><br><span class="was">69 € par mois</span></span><span class="now">44 €</span></li>
    <li data-base="89"><span><span class="nm">Coach Illimité</span><br><span class="was">89 € par mois</span></span><span class="now">64 €</span></li>
  </ul>
  <p class="tiny">−5 € par client abonné au mois. Gratuit dès 10, 14 ou 18 clients abonnés. La réduction se recalcule toute seule chaque mois.</p>
</div>'''

# ---------- ACCUEIL ----------
GENTLE = 'Belle assiette : des protéines et des légumes. Ajoute une portion de riz ou de pain pour tenir jusqu’au soir, surtout les jours de sport.'
STRICT = 'Côté protéines, c’est parfait. Mais sans féculents, tu risques d’avoir faim avant le soir. Ajoute du riz ou du pain, surtout si tu t’entraînes aujourd’hui.'

home = f'''
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      {TXT['banner']}
      <h1>Photographie ton assiette. Comprends ce que tu manges.</h1>
      <p class="lead">Une photo suffit : Coach Assiette reconnaît les aliments, estime les portions, les calories, les protéines et les sucres, puis ton coach t’explique quoi faire ensuite. Seul ou avec ton coach.</p>
      <div class="actions" data-cta-watch>
        <a class="btn btn-miel" href="{APP}">{TXT['cta']}</a>
        <a class="btn btn-ligne" href="coachs.html">Je suis coach</a>
      </div>
      {TXT['essai']}
      <p class="reassure">{TXT['reassure']}</p>
      <p class="abo-link">Déjà inscrit ? <a href="{APP}?pay=1">Activer mon abonnement</a></p>
      <p class="author"><span class="ring">{RING}</span><span>Créée par <b>Seb, coach sportif diplômé</b> à Paris, pour ses clients, ses amis et lui-même.</span></p>
    </div>

    <figure class="plate-fig" aria-labelledby="fig-cap">
      <div class="plate-box">
        <div class="plate"><picture><source srcset="assets/img/assiette.webp" type="image/webp"><img src="assets/img/assiette.jpg" width="720" height="720" alt="Assiette de filet de poulet grillé, gombos, tomate cerise et sauce, vue de près"></picture></div>
        <span class="plate-dot" aria-hidden="true"></span>
        <svg class="leaders" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <line data-step="1" x1="55" y1="48" x2="80" y2="30"/>
          <line data-step="2" x1="52" y1="67" x2="70" y2="86"/>
          <line data-step="3" x1="34" y1="64" x2="18" y2="40"/>
          <line data-step="4" x1="23.5" y1="65" x2="16" y2="86"/>
        </svg>
        <span class="food-dot" data-step="1" style="left:55%;top:48%" aria-hidden="true"></span>
        <span class="food-dot" data-step="2" style="left:52%;top:67%" aria-hidden="true"></span>
        <span class="food-dot" data-step="3" style="left:34%;top:64%" aria-hidden="true"></span>
        <span class="food-dot" data-step="4" style="left:23.5%;top:65%" aria-hidden="true"></span>
        <div class="tag kcal-tag" data-step="1" style="right:0;top:24%"><b>Filet de poulet grillé</b><span>150 g, 212 kcal</span></div>
        <div class="tag kcal-tag" data-step="2" style="right:0;bottom:2%"><b>Gombos</b><span>120 g, 27 kcal</span></div>
        <div class="tag kcal-tag" data-step="3" style="left:0;top:26%"><b>Tomates cerises</b><span>15 g, 5 kcal</span></div>
        <div class="tag kcal-tag" data-step="4" style="left:0;bottom:2%"><b>Sauce</b><span>30 g, 24 kcal</span></div>
      </div>
      <ul class="totals" aria-label="Total du repas">
        <li class="kcal">environ <b>270</b> kcal</li>
        <li>Protéines <b>48 g</b></li>
        <li>Glucides <b>5 g</b></li>
        <li>dont sucres <b>4 g</b></li>
        <li>Lipides <b>5 g</b></li>
      </ul>
      <figcaption id="fig-cap" class="fig-note">Exemple d’analyse faite par l’app, calculé avec la table Ciqual de l’ANSES. Photo : Pexels.</figcaption>
    </figure>
  </div>
</section>

<section class="band band-watch" id="montres" aria-labelledby="t-watch">
  <div class="wrap watch-grid" id="apple-watch">
    <div>
      <div class="watch-ic" aria-hidden="true">⌚</div>
      <h2 id="t-watch">Connecter ma montre</h2>
      <p class="lead">Tes pas et tes séances du jour arrivent tout seuls dans l’app. Rien à recopier.</p>
      <p class="watch-note"><b>Avec l’app iPhone ou Android, en cours d’essai, bientôt sur l’App Store et Google Play.</b> En attendant, Coach Assiette marche déjà dans ton navigateur, sans la montre.</p>
      <ul class="watch-list">
        <li>Ta montre envoie ses données à l’app de sa marque, qui les partage avec Apple Santé (iPhone) ou Health Connect (Android). Coach Assiette les lit là.</li>
        <li>Tu donnes ton accord une seule fois. L’app lit seulement, elle n’écrit rien.</li>
        <li>Tes données ne sont ni revendues, ni utilisées pour la publicité.</li>
      </ul>
    </div>
    <div>
      <table class="watch-tb"><caption>Ta montre, ton téléphone</caption><thead><tr><th scope="col">Montre</th><th scope="col">iPhone</th><th scope="col">Android</th></tr></thead><tbody>
        <tr><th scope="row">Apple Watch</th><td><b>✅ Oui</b></td><td>Non</td></tr>
        <tr><th scope="row">Garmin</th><td><b>✅ Oui</b></td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Polar</th><td><b>✅ Oui</b></td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Fitbit, Pixel Watch</th><td><b>✅ Oui</b></td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Samsung Galaxy Watch</th><td>Non</td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Withings</th><td><b>✅ Oui</b></td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Amazfit</th><td><b>✅ Oui</b></td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Xiaomi</th><td><b>✅ Oui</b></td><td><b>✅ Oui</b></td></tr>
        <tr><th scope="row">Huawei</th><td><b>✅ Oui</b></td><td>Non</td></tr>
      </tbody></table>
      <p class="tiny">Apple Watch : déjà essayée. Autres marques : prévues, pas encore essayées. Les noms de montres sont des marques de leurs propriétaires.</p>
    </div>
  </div>
</section>

<section class="band band-tarifs" id="tarifs" aria-labelledby="t-tarifs">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-tarifs">{TXT['tarifs_h']}</h2>
      <p class="lead muted">{TXT['tarifs_lead']}</p>
    </div>
    <div class="plans" data-cta-watch>
      <article class="plan">
        <h3>Nutrition</h3>
        <p class="price">9,99 € <small>par mois</small></p>
        <p class="per">Sans engagement</p>
        <ul>
          <li>Tes repas analysés en photo, à l’écrit ou à la voix</li>
          <li>Ton coach Bienveillant ou Strict</li>
          <li>Idées de repas, semaine de repas et liste de courses</li>
          <li>Eau, sommeil, pas, faim et poids</li>
          <li>Le lien avec ton coach</li>
        </ul>
        <p class="per">Au même prix : <b>Cuisine + Musculation</b>, le mode simplifié (tes séances, ton carnet de charges et la cuisine)</p>
        <a class="btn btn-ligne" href="{APP}">{TXT['plan_btn']}</a>
      </article>
      <article class="plan plan-sport">
        <span class="flag flag-sapin">Le plus complet au mois</span>
        <h3>Nutrition + Sport</h3>
        <p class="price">14,99 € <small>par mois</small></p>
        <p class="per">Sans engagement</p>
        <ul>
          <li>Tout ce qu’il y a dans Nutrition</li>
          <li>Mon sport : Préparer ma séance, course et natation</li>
          <li>Mon carnet : charges, records, séances gardées</li>
          <li>Chrono intégré et Espace sportif pour tes séances d’endurance</li>
        </ul>
        <a class="btn btn-miel" href="{APP}">{TXT['plan_btn']}</a>
      </article>
      <article class="plan plan-annee">
        <span class="flag flag-miel">Plus de 5 mois offerts</span>
        <h3>À l’année, tout compris</h3>
        <p class="price">99,99 € <small>par an</small></p>
        <p class="per">Soit 8,33 € par mois pour Nutrition + Sport</p>
        <p class="rules">Ce prix est déjà réduit : pas de parrainage ni d’autre réduction pendant l’année. Renouvellement automatique, avec un e-mail de rappel 1 à 3 mois avant. Tu as 14 jours après ta souscription pour changer d’avis : remboursé(e) moins les jours déjà utilisés.</p>
        <a class="btn btn-blanc" href="{APP}">{TXT['plan_btn']}</a>
      </article>
    </div>
    <p class="plans-note">Paiement sécurisé par Stripe, par carte ou prélèvement SEPA. Tu résilies quand tu veux dans les Réglages : ton abonnement reste actif jusqu’à la fin de la période payée. Tu as 14 jours après ta souscription pour changer d’avis : remboursement complet au mois (à l’année, moins les jours déjà utilisés) ; ensuite, une période commencée n’est pas remboursée. Prix TTC, TVA non applicable (article 293 B du CGI).</p>
    <div class="avantages">
      <article class="avt avt-parrain">
        <h3><span aria-hidden="true">🎁</span> Parrainage</h3>
        <p>Pour chaque ami qui s’abonne avec ton code : <b>2 € de moins</b> sur ton prochain paiement, une réduction par mois au plus. Ton ami a <b>son 1er mois à prix réduit</b>.</p>
        <p class="avt-note">Avec les formules au mois. Ton abonnement ne devient jamais gratuit.</p>
      </article>
      <article class="avt avt-medaille">
        <h3><span aria-hidden="true">🏅</span> Médailles de régularité</h3>
        <p>Note au moins 2 repas par jour. À 15, 45 et 60 jours : Bronze, Argent, Or.</p>
        <ul>
          <li><b>À 9,99 €</b> : 3 jours, 1 semaine puis 3 semaines de la formule à 14,99 € offerts.</li>
          <li><b>À 14,99 €</b> : 15 jours offerts à un proche, puis 1 € et 2 € de moins.</li>
        </ul>
        <p class="avt-note"><a href="payer-sur-le-site.html">Le détail des médailles</a></p>
      </article>
      <article class="avt avt-coach">
        <h3><span aria-hidden="true">🤝</span> Suivi par un coach ?</h3>
        <p>Ton prix ne change pas. Ton coach peut t’offrir des mois quand tu es fidèle. Être suivi par un vrai coach, ou faire des séances en visio avec lui, reste une option en plus, seulement si tu le veux.</p>
      </article>
    </div>
    <p class="abo-link abo-center">{TXT['abo']} <a href="{APP}?pay=1">Activer mon abonnement</a></p>
  </div>
</section>

<section class="band band-blanc" aria-labelledby="t-comment">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-comment">De la photo au bon conseil, en trois temps</h2>
    </div>
    <ol class="steps">
      <li><h3>Tu prends ton repas en photo</h3><p>Ou tu l’écris, ou tu le dictes. Plusieurs photos si besoin, et tu peux préciser ce qu’il y a dedans.</p></li>
      <li><h3>L’app estime ce que tu manges</h3><p>Aliments, portions, calories, protéines, glucides, lipides et sucres, avec la table officielle Ciqual de l’ANSES. Tu corriges quand tu veux.</p></li>
      <li><h3>Ton coach t’explique</h3><p>Un retour clair qui tient compte de ton objectif, de ta journée et de ta vie. Chaque réponse est vérifiée une deuxième fois avant de s’afficher.</p></li>
    </ol>

    <div class="tone">
      <div>
        <h3>Le ton, c’est toi qui le choisis</h3>
        <p class="muted" style="margin:10px 0 0">Même assiette, deux façons de te le dire. Tu changes de style à tout moment dans l’app.</p>
        <div class="tone-switch" role="group" aria-label="Style du coach">
          <button type="button" data-tone="doux" aria-pressed="true" data-text="{esc(typo(GENTLE))}">Bienveillant</button>
          <button type="button" data-tone="strict" aria-pressed="false" data-text="{esc(typo(STRICT))}">Strict</button>
        </div>
      </div>
      <div class="bubble" id="tone-bubble" data-tone="doux">
        <div class="who">{RING}Ton coach Coach Assiette</div>
        <p id="tone-text" aria-live="polite">{GENTLE}</p>
        <small>Exemple de retour pour l’assiette ci-dessus.</small>
      </div>
    </div>
  </div>
</section>

{video_block('coach-assiette-sportifs', 't-video', 'Coach Assiette en vidéo', 'Le tour de l’app en une minute et demie : tes repas, ton sport (même blessé), un vrai coach en option, l’accès malvoyant, et l’essai gratuit.', 'band band-blanc')}

<section class="band" aria-labelledby="t-captures">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-captures">Voilà ce que tu vois dans l’app</h2>
      <p class="lead muted">De vraies captures de Coach Assiette, avec des données d’exemple.</p>
    </div>
    <ul class="shots">
      <li><figure><picture><source srcset="assets/img/app-home.webp" type="image/webp"><img src="assets/img/app-home.jpg" width="585" height="1266" loading="lazy" alt="Écran Aujourd’hui : calories restantes, cases de couleur pour chaque repas du jour, bouton Écrire ou dicter"></picture><figcaption>Tes repas du jour</figcaption></figure></li>
      <li><figure><picture><source srcset="assets/img/app-meal.webp" type="image/webp"><img src="assets/img/app-meal.jpg" width="585" height="1266" loading="lazy" alt="Détail d’un petit-déjeuner : aliments et grammes, protéines, glucides, lipides, et le message du coach"></picture><figcaption>Le détail et le conseil</figcaption></figure></li>
      <li><figure><picture><source srcset="assets/img/app-cook.webp" type="image/webp"><img src="assets/img/app-cook.jpg" width="585" height="1266" loading="lazy" alt="Onglet Cuisine : une idée de repas, ma liste de courses, plat tout prêt, resto ou livraison, prévoir mes repas, recettes du monde"></picture><figcaption>Quoi manger aujourd’hui</figcaption></figure></li>
      <li><figure><picture><source srcset="assets/img/app-act.webp" type="image/webp"><img src="assets/img/app-act.jpg" width="585" height="1266" loading="lazy" alt="Onglet Activité : minutes et calories du jour, Mon sport, trajets habituels en un appui, sports en un appui"></picture><figcaption>Ton sport et tes trajets</figcaption></figure></li>
    </ul>
  </div>
</section>

<section class="band band-blanc" id="fonctions" aria-labelledby="t-fonctions">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-fonctions">Toute ta journée au même endroit</h2>
      <p class="lead muted">Pas besoin de jongler entre cinq applications : l’assiette, le sport, l’eau, le sommeil et ton coach sont réunis.</p>
    </div>
    <div class="tiles">
      <article class="tile t-cuisine">{ico('cuisine')}
        <h3>Quoi manger, quoi commander</h3>
        <p>Une idée de repas avec ce qu’il y a dans ton frigo, tes repas de 1, 3 ou 7 jours avec la liste de courses rangée par rayon, des recettes du monde, des menus vegan et végétariens, et quoi choisir au restaurant, en livraison ou au supermarché.</p>
      </article>
      <article class="tile t-sport">{ico('sport')}
        <h3>Le sport, autant que l’assiette <span class="pill">14,99 €</span></h3>
        <ul>
          <li>Préparer ma séance : tu coches tes machines ou tes exercices, tu dis combien de temps tu as, ta séance est prête.</li>
          <li>Course et natation, à ton niveau.</li>
          <li>Mon carnet : tes charges, tes records et leurs courbes.</li>
          <li>Un chrono intégré, Tabata compris.</li>
        </ul>
      </article>
      <article class="tile t-jour">{ico('jour')}
        <h3>Ta journée</h3>
        <p>Ton eau, ton sommeil, tes pas, tes trajets, ta faim physique ou émotionnelle, et ton poids si tu le souhaites.</p>
      </article>
      <article class="tile t-coach">{ico('coach')}
        <h3>Avec ton coach, si tu le veux</h3>
        <p>Relie ton compte à ton coach avec son code : tu reçois ses séances avec les exercices dessinés, ses comptes-rendus et ses messages. Tu décides de ce que tu partages, et tu peux retirer ton accord à tout moment. Pas encore de coach ? Tu peux réserver une séance en visio dans l’app.</p>
      </article>
      <article class="tile t-acces">{ico('acces')}
        <h3>Facile pour tout le monde</h3>
        <p>7 langues, un démarrage en 2 minutes, un mode simple, un texte agrandi, et une app lisible avec VoiceOver ou TalkBack.</p>
      </article>
      <article class="tile t-data">{ico('data')}
        <h3>Tes données restent à toi</h3>
        <p>Hébergées en Europe, jamais revendues, jamais utilisées pour de la publicité. Tu exportes ou tu effaces tout depuis l’app.</p>
      </article>
    </div>

    <div class="buddies">
      <p><b>Un compagnon pour t’encourager, si tu en as envie.</b> Chacun représente une part de l’assiette. Il répond à tes questions et fête tes repas notés.</p>
      <ul>
        <li><img src="assets/img/chouglisse.webp" width="256" height="256" alt="" loading="lazy">Chouglisse<br>légumes</li>
        <li><img src="assets/img/costo.webp" width="256" height="256" alt="" loading="lazy">Costo<br>protéines</li>
        <li><img src="assets/img/epillon.webp" width="256" height="256" alt="" loading="lazy">Épillon<br>féculents</li>
        <li><img src="assets/img/libelle.webp" width="256" height="256" alt="" loading="lazy">Libelle<br>eau</li>
      </ul>
    </div>
  </div>
</section>

<section class="band" aria-labelledby="t-seb">
  <div class="wrap">
    <h2 id="t-seb" class="sr-only">Le mot du créateur</h2>
    <figure class="founder">
      <div class="founder-mark">{RING}</div>
      <div>
        <blockquote>
          <p>« Je suis coach sportif diplômé, et j’ai créé Coach Assiette pour mes clients, pour mes amis et pour moi. Un outil que j’utilise moi-même, qui comprend les besoins du sportif comme ceux du coach, car un coach est avant tout un sportif. »</p>
          <p>« Son but : te donner une rampe de lancement. De la connaissance, de la simplicité et un accompagnement pour devenir autonome, sans jugement et sans promesse miracle. »</p>
        </blockquote>
        <figcaption><b>Sébastien Bassous, coach sportif à Paris</b>BPJEPS Activités de la Forme, maître-nageur sauveteur (BEESAN), formé au Pilates et au yoga.</figcaption>
        <ul class="promise">
          <li>Des estimations claires, que tu peux corriger.</li>
          <li>Ne remplace ni un médecin ni un diététicien.</li>
        </ul>
      </div>
    </figure>
  </div>
</section>


<section class="band band-sapin" aria-labelledby="t-coachs">
  <div class="wrap coach-grid">
    <div>
      <h2 id="t-coachs">Tu es coach ? Plus tu fidélises, moins tu paies.</h2>
      <p class="lead" style="margin:18px 0 24px">Suis l’alimentation de tes clients sans y passer tes soirées. Ton forfait baisse de 5 € pour chaque client abonné, jusqu’à devenir gratuit. Ton propre suivi est inclus.</p>
      <div class="actions" data-cta-watch>
        <a class="btn btn-blanc" href="coachs.html">Voir l’offre coachs</a>
      </div>
      <p class="reassure">{C_ESSAI}</p>
    </div>
    {sim_block('sim-home')}
  </div>
</section>

<section class="band" aria-labelledby="t-faq">
  <div class="wrap">
    <div class="sec-head"><h2 id="t-faq">Tes questions</h2></div>
    <div class="faq">
      <details><summary>Les calories sont-elles exactes ?</summary><div class="ans"><p>Ce sont des estimations, calculées avec la table officielle Ciqual de l’ANSES. Tu peux préciser un aliment, une quantité ou ajouter une photo du contenant pour affiner. L’app ne remplace ni un médecin, ni un diététicien, ni un allergologue.</p></div></details>
      <details><summary>Faut-il avoir un coach ?</summary><div class="ans"><p>Non. L’app est pensée pour avancer seul, à ton rythme. Si tu as un coach, tu relies ton compte avec son code, et tu choisis ce qu’il voit.</p></div></details>
      <details><summary>Que deviennent les photos de mes repas ?</summary><div class="ans"><p>Elles sont envoyées à un service d’intelligence artificielle uniquement pour être analysées, puis l’app ne les conserve pas. Tes données sont hébergées en Europe et ne sont jamais revendues. Tout est détaillé dans la <a href="confidentialite.html">politique de confidentialité</a>.</p></div></details>
      {TXT['faq']}
      <details><summary>Comment résilier ?</summary><div class="ans"><p>Dans l’app, en un appui : Réglages, puis « Gérer mon abonnement ». Ton abonnement reste actif jusqu’à la fin de la période déjà payée, et tu peux le reprendre gratuitement d’ici là. Une période commencée n’est pas remboursée, sauf dans les 14 jours qui suivent ta souscription : Réglages › Mon abonnement › « Demander un remboursement ». Ton abonnement et ton accès s’arrêtent dès ta demande.</p></div></details>
      <details><summary>Ça marche sur iPhone et sur Android ?</summary><div class="ans"><p>Oui. Aujourd’hui, l’app s’ouvre dans ton navigateur et s’installe sur ton écran d’accueil, comme une vraie application. Les versions App Store et Google Play arrivent bientôt.</p></div></details>
      <details><summary>Mon coach voit-il tout ?</summary><div class="ans"><p>Non. Il ne voit que ce que tu acceptes de partager, et tu peux retirer ton accord à tout moment. Tes informations les plus privées ne lui sont jamais montrées.</p></div></details>
      <details><summary>À partir de quel âge ?</summary><div class="ans"><p>Coach Assiette est réservée aux personnes de 18 ans et plus.</p></div></details>
    </div>
    <p style="margin-top:26px">Une autre question ? <a href="assistance.html">Écris-nous</a>.</p>
  </div>
</section>

<section class="band band-blanc" aria-labelledby="t-final">
  <div class="wrap final">
    <h2 id="t-final">Commence avec ton prochain repas.</h2>
    <p class="lead muted">Crée ton compte en 2 minutes, prends ton assiette en photo, et regarde ce que ton coach en dit.</p>
    <div class="actions" data-cta-watch>
      <a class="btn btn-miel" href="{APP}">{TXT['cta']}</a>
    </div>
    <p class="reassure">Sans carte bancaire. Réservé aux 18 ans et plus.</p>
  </div>
</section>
'''

# ---------- COACHS ----------
coachs = f'''
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1>Pensée par un coach, pour les coachs.</h1>
      <p class="lead">Suis l’alimentation de tes clients sans y passer tes soirées, échange avec eux et envoie-leur des séances avec des exercices dessinés. Ton forfait baisse de 5 € par client abonné, jusqu’à 0 €.</p>
      <div class="actions" data-cta-watch>
        <a class="btn btn-miel" href="{APP}">{C_BTN}</a>
        <a class="btn btn-ligne" href="#formules">Voir les formules</a>
      </div>
      <p class="reassure">{C_ESSAI} Réservé aux professionnels (un SIREN est demandé).</p>
    </div>
    {sim_block('sim-coach', '<p style="margin:0 0 14px;font-weight:800;font-size:1.2rem">Combien tu paies, selon tes clients</p>', 'h2')}
  </div>
</section>

{video_block('coach-assiette-coachs', 't-video-c', 'La version coach en vidéo', 'Comment tes clients te rejoignent, et comment ton forfait baisse avec eux.')}

<section class="band band-blanc" aria-labelledby="t-pourquoi">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-pourquoi">Ici, c’est toi qu’on met en avant</h2>
      <p class="lead muted">Seb est coach lui-même. Il a construit l’outil qu’il aurait voulu avoir avec ses clients, sans te presser comme un citron.</p>
    </div>
    <div class="tiles">
      <article class="tile t-coach">{ico('coach')}
        <h3>Tes clients, leur suivi, au même endroit</h3>
        <p>Repas, poids et habitudes de chaque client qui l’accepte, bilans, export Excel, style Strict ou Bienveillant choisi pour chacun, messages et comptes-rendus.</p>
      </article>
      <article class="tile t-jour">{ico('jour')}
        <h3>Un prix fixe pour tes clients</h3>
        <p>Tes clients paient leur abonnement à l’app (dès 9,99 € par mois). C’est ce qui fait baisser ton forfait.</p>
      </article>
      <article class="tile t-sport">{ico('sport')}
        <h3>Des séances prêtes à envoyer</h3>
        <p>Une bibliothèque de plus de 300 exercices dessinés et des enchaînements de yoga. Tes clients voient chaque exercice, ils ne se trompent plus de machine.</p>
      </article>
      <article class="tile t-cuisine">{ico('cuisine')}
        <h3>L’IA te fait gagner du temps</h3>
        <p>Point du jour chaque matin, messages préparés à envoyer en un appui, comptes-rendus de séance dictés à la voix.</p>
      </article>
      <article class="tile t-data">{ico('data')}
        <h3>La confiance de tes clients</h3>
        <p>Ils décident de ce qu’ils te partagent. Leurs informations les plus privées ne te sont jamais montrées : c’est ce qui les met à l’aise.</p>
      </article>
      <article class="tile t-acces">{ico('acces')}
        <h3>Ton suivi offert</h3>
        <p>Tu utilises l’app pour toi aussi, c’est inclus dans ton forfait.</p>
      </article>
    </div>
  </div>
</section>

<section class="band" id="formules" aria-labelledby="t-formules">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-formules">Trois formules, une même règle</h2>
      <p class="lead muted">−5 € par client abonné au mois, sur toutes les formules. Sans engagement. Prix TTC, TVA non applicable (article 293 B du CGI).</p>
    </div>
    <div class="formulas">
      <article class="formula mise">
        <h3>Coach</h3>
        <p class="price">49 € <small>par mois</small></p>
        <p class="per">Gratuite dès 10 clients abonnés</p>
        <ul>
          <li>Espace coach : tes clients et leur suivi</li>
          <li>Bilans, export Excel</li>
          <li>Style Strict ou Bienveillant pour chaque client</li>
          <li>Messages avec tes clients</li>
          <li>Comptes-rendus et séances à distance</li>
          <li>Pour découvrir les outils Pro : point du jour pour 3 clients, 10 dictées et 1 h d’enregistrement par mois, 2 séances par mois avec la bibliothèque d’exercices</li>
        </ul>
      </article>
      <article class="formula">
        <span class="soon">Ouverture prochaine</span>
        <h3>Coach Pro</h3>
        <p class="price">69 € <small>par mois</small></p>
        <p class="per">Gratuite dès 14 clients abonnés</p>
        <ul>
          <li>Tout Coach, plus :</li>
          <li>Point du jour par l’IA chaque matin pour 10 clients</li>
          <li>Messages préparés par l’IA, à envoyer en un appui</li>
          <li>Dictée du compte-rendu de séance (100 par mois) et enregistrement de séances (10 h par mois)</li>
          <li>Agenda des séances, carnets de séances, bilans à distance, rappels</li>
          <li>Bibliothèque d’exercices complète le 1er mois, puis 5 séances par mois</li>
        </ul>
      </article>
      <article class="formula">
        <span class="soon">Ouverture prochaine</span>
        <h3>Coach Illimité</h3>
        <p class="price">89 € <small>par mois</small></p>
        <p class="per">Gratuite dès 18 clients abonnés</p>
        <ul>
          <li>Tout Coach Pro, sans limite (clients, dictées, point du jour, messages, agenda)</li>
          <li>Bibliothèque de plus de 300 exercices dessinés et enchaînements de yoga, séance dictée à la voix</li>
          <li>Enregistrement des séances jusqu’à 60 h par mois (environ 15 séances d’une heure par semaine)</li>
          <li>Ton nom et ton logo dans l’app de tes clients</li>
        </ul>
      </article>
    </div>
    <p class="plans-note">Changer de formule : tu montes tout de suite en payant la différence, tu descends au mois suivant. Un client abonné à l’année ne compte pas dans la réduction de 5 €.</p>
  </div>
</section>

<section class="band band-blanc" aria-labelledby="t-paliers">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-paliers">Des cadeaux pour tes clients fidèles</h2>
      <p class="lead muted">Au-delà de la gratuité, tes paliers te donnent des mois à offrir à tes clients, chaque mois.</p>
    </div>
    <ul class="tiers">
      <li class="t-bronze"><b>Bronze, 15 clients abonnés</b>1 mois à offrir à un client.</li>
      <li class="t-argent"><b>Argent, 20 clients abonnés</b>1 mois offert, plus 1 mois à −50 %.</li>
      <li class="t-or"><b>Or, 30 clients abonnés</b>2 mois à offrir.</li>
    </ul>
    <p class="plans-note">Clients abonnés depuis au moins 1 mois. 2 cadeaux par client et par an au plus, à offrir dans les 3 mois.</p>
  </div>
</section>

<section class="band" aria-labelledby="t-visio">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="t-visio">Tes séances en visio, payées d’avance</h2>
      <p class="lead muted">Avec Coach Pro et Coach Illimité (dès leur ouverture), les sportifs de l’app peuvent réserver une séance avec toi. Ils paient avant la séance, l’argent arrive sur ton compte Stripe. Ma part est affichée, sans surprise.</p>
    </div>
    <div class="tbl-wrap">
      <table class="tbl visio-tbl">
        <thead><tr><th scope="col">Séance d’1 h</th><th scope="col">Prix payé par le client</th></tr></thead>
        <tbody>
          <tr><td>À l’unité</td><td>60 €</td></tr>
          <tr><td>Forfait de 5 séances</td><td>55 € la séance</td></tr>
          <tr><td>Forfait de 10 séances</td><td>50 € la séance</td></tr>
        </tbody>
      </table>
    </div>
    <p class="plans-note">Part de Coach Assiette : 5 € sur ta 1re séance du mois, puis 2 € par séance.</p>
  </div>
</section>

<section class="band band-blanc" aria-labelledby="t-demarrer">
  <div class="wrap">
    <div class="sec-head"><h2 id="t-demarrer">Démarrer, pas à pas</h2></div>
    <ol class="steps">
      <li><h3>Crée ton compte et choisis « Coach »</h3><p>Indique ton nom de coach et ton SIREN : l’espace coach est réservé aux professionnels.</p></li>
      <li><h3>Seb valide ta demande</h3><p>Tu reçois un e-mail, et {C_STEP}.</p></li>
      <li><h3>Invite tes clients</h3><p>Donne-leur ton code ou ton lien : ils activent « Suivi par mon coach » dans leurs Réglages. Ta réduction se calcule toute seule.</p></li>
    </ol>
    <div class="actions" style="margin-top:40px" data-cta-watch>
      <a class="btn btn-miel" href="{APP}">{C_BTN}</a>
    </div>
  </div>
</section>

<section class="band" aria-labelledby="t-faq-c">
  <div class="wrap">
    <div class="sec-head"><h2 id="t-faq-c">Questions de coachs</h2></div>
    <div class="faq">
      <details><summary>Qui compte comme « client abonné » ?</summary><div class="ans"><p>Un client relié à toi avec ton code, qui paie son abonnement au mois. Les essais, les comptes offerts et les abonnés à l’année ne comptent pas.</p></div></details>
      <details><summary>Mes clients doivent-ils payer en plus de mes séances ?</summary><div class="ans"><p>Ils paient leur abonnement à l’app, dès 9,99 € par mois. Tes séances, tes prix et ta relation avec eux restent les tiens.</p></div></details>
      <details><summary>Est-ce que je vois toutes les données de mes clients ?</summary><div class="ans"><p>Seulement ce qu’ils acceptent de te partager, et ils peuvent retirer leur accord à tout moment. Leurs informations les plus privées ne te sont jamais montrées.</p></div></details>
      <details><summary>Puis-je arrêter quand je veux ?</summary><div class="ans"><p>Oui, sans engagement. Ton forfait reste actif jusqu’à la fin du mois payé, puis s’arrête. Une fois payé, un mois n’est pas remboursé.</p></div></details>
      <details><summary>Pourquoi un SIREN ?</summary><div class="ans"><p>L’espace coach donne accès aux données de santé de tes clients : il est réservé aux professionnels déclarés.</p></div></details>
    </div>
    <p style="margin-top:26px">Une autre question ? <a href="assistance.html">Écris à Seb</a>.</p>
  </div>
</section>
'''

# ---------- ASSISTANCE ----------
mail_q = f"mailto:{C['EMAIL']}?subject=" + 'Coach%20Assiette%20%3A%20ma%20question'
assistance = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Aide et contact</h1>
    <p class="lead">Une question, un souci avec l’app ? Seb te répond lui-même.</p>
  </div>
</section>
<div class="wrap doc">
  <div class="card card-sapin">
    <h2>Nous écrire</h2>
    <p><b>Dans l’app</b> : onglet « Un souci ? ». Écris comme dans une messagerie, avec une capture d’écran si besoin.</p>
    <p><b>Par e-mail</b> : <a href="{mail_q}">{C['EMAIL']}</a>. Écris depuis l’adresse de ton compte, c’est plus rapide pour te retrouver.</p>
    <p style="margin:0" class="muted">Réponse en général sous 2 jours ouvrés.</p>
  </div>

  <h2>Installer l’app sur ton téléphone</h2>
  <h3>Sur iPhone</h3>
  <ol>
    <li>Ouvre <a href="{APP}">l’app Coach Assiette</a> dans Safari.</li>
    <li>Appuie sur le bouton Partager, puis choisis « Sur l’écran d’accueil ».</li>
    <li>Ouvre ensuite Coach Assiette depuis son icône.</li>
  </ol>
  <h3>Sur Android</h3>
  <ol>
    <li>Ouvre <a href="{APP}">l’app Coach Assiette</a> dans Chrome.</li>
    <li>Appuie sur les trois points en haut à droite, puis sur « Installer l’application » ou « Ajouter à l’écran d’accueil ».</li>
  </ol>

  <h2>Ton compte</h2>
  <div class="faq">
    <details><summary>J’ai oublié mon mot de passe</summary><div class="ans"><p>Sur l’écran de connexion, appuie sur « Mot de passe oublié ? » : tu reçois un e-mail pour en choisir un nouveau. Regarde aussi dans tes courriers indésirables.</p></div></details>
    <details><summary>Je veux relier mon compte à mon coach</summary><div class="ans"><p>Réglages, puis « Suivi par mon coach », et saisis le code de ton coach. Tu peux aussi ouvrir le lien d’invitation qu’il t’a envoyé.</p></div></details>
    <details><summary>Je veux récupérer mes données</summary><div class="ans"><p>Réglages, puis « Mes données », puis « Exporter mes données » : tu reçois un fichier complet, photos de progression comprises.</p></div></details>
    <details><summary>Je veux supprimer mon compte</summary><div class="ans"><p>Tout est expliqué sur la page <a href="suppression-compte.html">Supprimer mon compte</a>, avec ou sans l’app.</p></div></details>
  </div>

  <h2>Ton abonnement</h2>
  <div class="faq">
    <details><summary>Combien ça coûte ?</summary><div class="ans"><p>{TXT['prix_aide']} Le détail est sur la <a href="./#tarifs">page des tarifs</a>.</p></div></details>
    <details><summary>Comment résilier ?</summary><div class="ans"><p>Réglages, puis « Gérer mon abonnement (paiement, résiliation) ». Ton abonnement reste actif jusqu’à la fin de la période déjà payée, et tu peux le reprendre gratuitement d’ici là. Une période commencée n’est pas remboursée, sauf dans les 14 jours qui suivent ta souscription : Réglages › Mon abonnement › « Demander un remboursement ». Ton abonnement et ton accès s’arrêtent dès ta demande.</p></div></details>
    <details><summary>Mon paiement a été refusé</summary><div class="ans"><p>L’analyse des photos et les conseils sont mis en pause, mais tes données restent accessibles. Mets à jour ta carte dans « Gérer mon abonnement ».</p></div></details>
    <details><summary>Puis-je être remboursé ?</summary><div class="ans"><p>Au mois : l’abonnement s’arrête à la fin du mois payé, sans remboursement du mois en cours. À l’année : remboursement possible seulement dans les 48 heures qui suivent le paiement.</p></div></details>
  </div>

  <h2>Les photos et les conseils</h2>
  <div class="faq">
    <details><summary>Comment avoir une estimation plus juste ?</summary><div class="ans"><p>Prends toute l’assiette, avec une bonne lumière. Ajoute une précision (« poulet rôti, sans la peau ») ou une photo du contenant. Tu peux toujours corriger un aliment ou une quantité.</p></div></details>
    <details><summary>Le coach peut-il se tromper ?</summary><div class="ans"><p>Oui, ce sont des estimations. Chaque réponse est vérifiée une deuxième fois, mais l’app ne remplace ni un médecin ni un diététicien. En cas de doute sur ta santé, parles-en à un professionnel.</p></div></details>
  </div>
</div>
'''

# ---------- SUPPRESSION DU COMPTE ----------
mail_del = f"mailto:{C['EMAIL']}?subject=" + 'Suppression%20de%20mon%20compte%20Coach%20Assiette'
suppression = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Supprimer ton compte Coach Assiette</h1>
    <p class="lead">Application Coach Assiette, éditée par {C['OWNER']}. Tu peux supprimer ton compte et toutes tes données, avec ou sans l’app.</p>
  </div>
</section>
<div class="wrap doc">
  <h2>Dans l’app</h2>
  <ol class="ol-steps">
    <li><b>Ouvre Réglages</b>puis « Mes données ».</li>
    <li><b>Appuie sur « Effacer toutes mes données et retirer mon consentement »</b>et confirme.</li>
    <li><b>C’est fait</b>Ton compte et tes données sont effacés immédiatement.</li>
  </ol>

  <h2>Sans ouvrir l’app</h2>
  <p>Écris à <a href="{mail_del}">{C['EMAIL']}</a> <b>depuis l’adresse e-mail de ton compte</b>, en demandant la suppression. Réponse sous un mois au plus.</p>

  <div class="card">
    <h2>Ce qui est effacé, et ce qui est gardé</h2>
    <ul>
      <li>Ton compte et toutes tes données (repas, profil, messages, photos de progression) : effacés immédiatement.</li>
      <li>Les copies de sauvegarde : elles disparaissent sous 30 jours.</li>
      <li>Les factures : gardées 10 ans, comme l’exige la loi.</li>
    </ul>
  </div>

  <div class="warn"><p style="margin:0"><b>Pense à ton abonnement.</b> Si tu paies par l’App Store ou Google Play, résilie-le aussi dans les réglages de ton téléphone : supprimer ton compte n’arrête pas un abonnement pris chez Apple ou Google.</p></div>

  <p>Avant de supprimer, tu peux récupérer une copie de tes données : Réglages › Mes données › « Exporter mes données ».</p>
  <p>Plus de détails dans la <a href="confidentialite.html">politique de confidentialité</a>.</p>
</div>
'''

# ---------- CONFIDENTIALITÉ (même texte que dans l'app) ----------
priv = open(os.path.join(HERE, 'privacy_main.html'), encoding='utf-8').read()
priv = priv.replace('<p><a href="./">Ouvrir l\'application Coach Assiette</a></p>', '')  # page donnée aux stores : pas de lien vers l'app
priv = priv.replace('<section class="box" id="suppression">', '<section class="card card-sapin" id="suppression">')
priv = priv.replace('<p class="d">', '<p class="version">', 1)
confidentialite = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Politique de confidentialité</h1>
    <p class="lead">Quelles données Coach Assiette utilise, pourquoi, qui peut les voir, combien de temps, et comment exercer tes droits.</p>
  </div>
</section>
<div class="wrap doc">
{priv}
</div>
'''

# ---------- CONDITIONS (même texte que dans l'app) ----------
terms = json.load(open(os.path.join(HERE, 'terms_fr.json'), encoding='utf-8'))
tparts = []
for k, h, p in terms:
    p = p.replace('{o}', C['OWNER'])
    tparts.append(f'<h2>{esc(h)}</h2>\n<p>{esc(p)}</p>')
conditions = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Conditions d’utilisation</h1>
    <p class="lead">Les mêmes conditions que celles que tu acceptes en créant ton compte dans l’app.</p>
  </div>
</section>
<div class="wrap doc">
{chr(10).join(tparts)}
<div class="card"><p style="margin:0">Les coachs partenaires acceptent en plus des conditions propres à l’espace coach, présentées dans l’app au moment de choisir leur formule. Une question : <a href="mailto:{C['EMAIL']}">{C['EMAIL']}</a>.</p></div>
</div>
'''

# ---------- MENTIONS LÉGALES ----------
phone = esc(C['PHONE']) if C['PHONE'] else '<span class="todo">à compléter par Seb</span>'
mentions = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Mentions légales</h1>
  </div>
</section>
<div class="wrap doc">
  <h2>Éditeur du site et de l’application</h2>
  <dl class="kv">
    <dt>Nom</dt><dd>{C['OWNER']}, entrepreneur individuel (micro-entreprise)</dd>
    <dt>Nom commercial</dt><dd>Coach Assiette</dd>
    <dt>SIREN</dt><dd>{C['SIREN']}</dd>
    <dt>Adresse</dt><dd>{C['ADDRESS']}</dd>
    <dt>E-mail</dt><dd><a href="mailto:{C['EMAIL']}">{C['EMAIL']}</a></dd>
    <dt>Téléphone</dt><dd>{phone}</dd>
    <dt>TVA</dt><dd>TVA non applicable, article 293 B du CGI</dd>
    <dt>Directeur de la publication</dt><dd>{C['OWNER']}</dd>
  </dl>

  <h2>Hébergement</h2>
  <p><b>Le site</b> est hébergé par GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis. Téléphone : +1 877 448 4820.</p>
  <p><b>Les données de l’application</b> sont hébergées en Europe. La liste des prestataires et leur rôle sont dans la <a href="confidentialite.html">politique de confidentialité</a>.</p>

  <h2>Propriété intellectuelle</h2>
  <p>Coach Assiette™ est une marque déposée à l’INPI (France). Le site et l’application (textes, design, dessins, logo, code) sont protégés par le droit d’auteur. Toute reproduction, même partielle, est interdite sans accord écrit de {C['OWNER']}.</p>
  <p>Photo du repas : Pexels. Police de caractères : Nunito (licence SIL Open Font License).</p>

  <h2>Cookies et mesure d’audience</h2>
  <p>Ce site ne dépose aucun cookie et n’utilise aucun outil de mesure d’audience ni de publicité.</p>

  <h2>Contact</h2>
  <p>Pour toute question sur le site ou l’application : <a href="mailto:{C['EMAIL']}">{C['EMAIL']}</a>, ou la page <a href="assistance.html">Aide et contact</a>.</p>
</div>
'''

# ---------- PAYER SUR LE SITE (n° 179) : publiée le 2/12/2026 avec les médailles v2 (n° 190, « Ok Médaille » de Seb à 8 h 04) ----------
payer = f'''
<section class="page-head">
  <div class="wrap">
    <h1>Passer à l’abonnement du site, pas à pas</h1>
    <p class="lead">Tu paies Coach Assiette par l’App Store ou Google Play ? Sur le site, tes médailles te donnent de vrais euros en moins, au lieu de jours gratuits.</p>
  </div>
</section>
<div class="wrap doc">
  <h2>Tes médailles de régularité</h2>
  <p>Note au moins 2 repas par jour : chaque jour compte. Au bout de 15, 45 et 60 jours, tu gagnes une médaille, et une récompense.</p>
  <div class="tbl-wrap">
    <table class="tbl">
      <thead><tr><th scope="col">Médaille</th><th scope="col">Formule à 9,99 €</th><th scope="col">Formule à 14,99 €</th></tr></thead>
      <tbody>
        <tr><td>🥉 Bronze (15 jours)</td><td>3 jours de la formule à 14,99 €</td><td>15 jours offerts à un proche</td></tr>
        <tr><td>🥈 Argent (45 jours)</td><td>1 semaine de la formule à 14,99 €</td><td><b>1 € offert</b> sur ton prochain paiement</td></tr>
        <tr><td>🥇 Or (60 jours)</td><td>3 semaines de la formule à 14,99 € <b>+ ton 1er mois à 14,99 € au prix de 9,99 €</b></td><td><b>2 € offerts</b> sur ton prochain paiement</td></tr>
      </tbody>
    </table>
  </div>
  <p class="muted small">Un jour compte quand tu notes au moins 2 repas. 2 oublis par semaine sont permis. Les récompenses arrivent après un premier mois payé (abonnement au mois). À 9,99 €, l’Or suivant donne 10 jours de la formule à 14,99 €, et le bon « 1er mois à 14,99 € au prix de 9,99 € » sert une seule fois, dans les 30 jours. Après l’Or, le compteur repart à zéro et tu gardes ta médaille. À la fin des jours offerts, ton programme de Mon sport est mis en pause, jamais effacé.</p>

  <h2>Sur le site ou par Apple et Google</h2>
  <div class="tbl-wrap">
    <table class="tbl">
      <thead><tr><th scope="col">Médaille</th><th scope="col">Abonné à 14,99 € sur le site</th><th scope="col">Abonné à 14,99 € par Apple ou Google</th></tr></thead>
      <tbody>
        <tr><td>🥉 Bronze (15 jours)</td><td>15 jours d’essai offerts à un proche</td><td>Pareil</td></tr>
        <tr><td>🥈 Argent (45 jours)</td><td><b>1 € de moins</b> sur ton paiement suivant</td><td>1 € offert, ajouté en 2 jours gratuits</td></tr>
        <tr><td>🥇 Or (60 jours)</td><td><b>2 € de moins</b> sur ton paiement suivant</td><td>2 € offerts, ajoutés en 4 jours gratuits</td></tr>
      </tbody>
    </table>
  </div>
  <p class="muted small">À 9,99 €, les jours de la formule à 14,99 € sont les mêmes sur le site et dans les apps. Le bon « 1er mois à 14,99 € au prix de 9,99 € » s’utilise sur le site. Tes médailles suivent ton compte, quel que soit ton moyen de paiement.</p>

  <h2>Les 4 étapes</h2>
  <ol class="ol-steps">
    <li><b>Garde le même compte</b>Sur le site, connecte-toi avec la même adresse e-mail que dans l’app. Tes repas, tes médailles et ton historique restent.</li>
    <li><b>Arrête l’abonnement chez Apple ou Google</b>Tu gardes l’accès jusqu’à la fin de la période déjà payée.<br>
      iPhone : Réglages › ton nom › Abonnements › Coach Assiette › Annuler l’abonnement.<br>
      Android : Play Store › ta photo de profil › Paiements et abonnements › Abonnements › Coach Assiette › Résilier.</li>
    <li><b>Le jour où ta période se termine, abonne-toi sur le site</b>9,99 € ou 14,99 € par mois, ou 99,99 € par an, par carte. Pas avant : sinon tu paierais deux fois.</li>
    <li><b>Ensuite, tes médailles comptent en euros</b>Argent : 1 € de moins. Or : 2 € de moins, directement sur ton paiement.</li>
  </ol>

  <div class="card card-miel">
    <h3>Exemple</h3>
    <p style="margin:0">Léa paie par Google. En janvier, elle est régulière et vise l’Or. Elle résilie chez Google le 10 janvier : son accès court jusqu’au 31. Le 31, elle s’abonne sur le site. En mars, son Or lui donne 2 € de moins sur son paiement.</p>
  </div>

  <div class="actions" style="margin-top:28px">
    <a class="btn btn-miel" href="{APP}">Ouvrir Coach Assiette sur le site</a>
  </div>
  <p class="muted small" style="margin-top:18px">Les menus d’Apple et de Google changent parfois de nom. Un souci ? <a href="assistance.html">Écris-nous</a>.</p>
</div>
'''

nf = f'''
<section class="nf">
  <div class="wrap">
    <h1>Cette page n’existe pas.</h1>
    <p class="lead" style="margin:18px 0 26px">Le lien est peut-être ancien. Tu peux repartir de l’accueil ou ouvrir l’app.</p>
    <div class="actions"><a class="btn btn-miel" href="./">Revenir à l’accueil</a><a class="btn btn-ligne" href="{APP}">Ouvrir l’app</a></div>
  </div>
</section>
'''

# ---------- fabrication ----------
def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    if os.path.exists(LATER):
        shutil.rmtree(LATER)
    shutil.copytree(os.path.join(SRC, 'assets'), os.path.join(OUT, 'assets'))
    with open(os.path.join(OUT, 'assets', 'img', 'favicon.svg'), 'w', encoding='utf-8') as f:
        f.write(LOGO.replace(' aria-hidden="true" focusable="false"', ' xmlns="http://www.w3.org/2000/svg"'))

    page('index.html', 'Coach Assiette : photographie ton assiette, comprends ce que tu manges',
         'Une photo de ton repas, et Coach Assiette estime calories, protéines et sucres, puis ton coach t’explique quoi faire. ' + TXT['meta'],
         home, 'home', sticky=TXT['sticky'])
    page('coachs.html', 'Coach Assiette pour les coachs : plus tu fidélises, moins tu paies',
         'L’app nutrition pensée par un coach pour les coachs : suivi des repas de tes clients, séances dessinées, IA. −5 € par client abonné, gratuit dès 10 clients. ' + C_META,
         coachs, 'coachs', sticky=C_BTN)
    page('assistance.html', 'Aide et contact, Coach Assiette',
         'Contacter Coach Assiette, installer l’app, gérer ton compte et ton abonnement.', assistance, 'aide')
    page('suppression-compte.html', 'Supprimer ton compte Coach Assiette',
         'Comment supprimer ton compte Coach Assiette et toutes tes données, avec ou sans l’application.', suppression, bare=True)
    page('confidentialite.html', 'Politique de confidentialité, Coach Assiette',
         'Politique de confidentialité de l’application Coach Assiette.', confidentialite, bare=True)
    page('conditions.html', 'Conditions d’utilisation, Coach Assiette',
         'Conditions d’utilisation de l’application Coach Assiette.', conditions, bare=True)
    page('mentions-legales.html', 'Mentions légales, Coach Assiette',
         'Éditeur, hébergement et propriété intellectuelle du site Coach Assiette.', mentions, bare=True)
    page('404.html', 'Page introuvable, Coach Assiette', 'Cette page n’existe pas.', nf, noindex=True)
    # Page n° 179 : publiée le 2/12/2026 avec les médailles v2 (n° 190), reliée depuis le pied de page
    page('payer-sur-le-site.html', 'Tes médailles et l’abonnement du site, Coach Assiette',
         'Les médailles de régularité de Coach Assiette (Bronze, Argent, Or) et comment passer d’un abonnement Apple ou Google à l’abonnement du site, pas à pas.', payer)

    urls = ['', 'coachs.html', 'payer-sur-le-site.html', 'assistance.html', 'suppression-compte.html', 'confidentialite.html', 'conditions.html', 'mentions-legales.html']
    with open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write(f'  <url><loc>{C["SITE"]}/{u}</loc></url>\n')
        f.write('</urlset>\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(f'User-agent: *\nAllow: /\nSitemap: {C["SITE"]}/sitemap.xml\n')
    with open(os.path.join(OUT, 'CNAME'), 'w', encoding='utf-8') as f:
        f.write('coachassiette.fr\n')
    with open(os.path.join(OUT, '.nojekyll'), 'w') as f:
        f.write('')
    print('Site fabriqué dans', OUT)

if __name__ == '__main__':
    build()
