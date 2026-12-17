# -*- coding: utf-8 -*-
"""
Mise à jour des actualités et des événements entre la migration de novembre 2026 et la mise en ligne.

L'export complet de l'ancien site (items.json) date du 13/11/2026. Ce script ajoute au lot (contenus.json)
ce qui a été publié ou modifié depuis sur villefontaine.fr, à partir d'un relevé du site en ligne
(maj/AAAA-MM-JJ.json : articles lus par l'API publique, événements lus sur leur page publique).

- python3 maj.py maj/2026-12-17.json : met à jour contenus.json et affiche les clés à importer ;
- sur le site : route /vf-deploiement/v1/migration, {etape: 'actualites' | 'evenements', cles: [...]}.
  Seules ces clés sont créées ou remplacées : rien d'autre n'est touché (voir docs/etat-du-chantier.md).

Les fonctions de nettoyage sont celles de construire.py (mêmes règles que la migration de novembre) ;
elles sont lues dans le fichier sans l'exécuter, car construire.py a besoin de l'export complet.
"""
import ast, datetime, html, json, re, sys
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from convertir import *  # noqa: F401,F403 (blocs, nettoyage HTML)
from alts import ALTS
import thematiques

# ---------------------------------------------------------------------------
# 1. Fonctions de nettoyage reprises de construire.py
# ---------------------------------------------------------------------------
REPRISES = {'phrase', 'nettoie_blocs', 'niveaux', 'liens_propres', 'titres_dans_listes', 'images_externes',
            'textes_alternatifs', 'finalise', 'reecrit_liens', 'premiere_image'}
CONSTANTES = {'HUBS', 'H2_BLOCS', 'MOTIF_BLOC'}
_arbre = ast.parse(open('construire.py', encoding='utf-8').read())
_garde = [n for n in _arbre.body
          if (isinstance(n, ast.FunctionDef) and n.name in REPRISES)
          or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in CONSTANTES for t in n.targets))]
assert {n.name for n in _garde if isinstance(n, ast.FunctionDef)} == REPRISES, 'construire.py a changé : fonctions introuvables'
exec(compile(ast.Module(body=_garde, type_ignores=[]), 'construire.py', 'exec'), globals())

# ---------------------------------------------------------------------------
# 2. Anciennes adresses -> nouvelles (d'après le lot de pages)
# ---------------------------------------------------------------------------
_lot_pages = json.load(open('pages.json', encoding='utf-8'))
_par_cle = {p['cle']: p for p in _lot_pages['pages']}

def _chemin(cle):
    p = _par_cle[cle]
    return (_chemin(p['parent']) if p.get('parent') else '/') + p['slug'] + '/'

def nouvelle_adresse(url):
    """Lien vers une page de l'ancien site -> adresse de la nouvelle page (None si inconnue ou si ce n'est pas une page)."""
    u = urlparse(url)
    if u.netloc not in ('villefontaine.fr', 'www.villefontaine.fr') or u.path.startswith('/wp-content/'):
        return None
    ch = '/' + u.path.strip('/') + '/' if u.path.strip('/') else '/'
    if ch == '/':
        return '/'
    cible = _lot_pages['redirections'].get(ch)
    if cible:
        return cible if cible.startswith(('/', 'http')) else (_chemin(cible) if cible in _par_cle else None)
    return '/agenda/' if u.path.startswith('/events/') else None

# ---------------------------------------------------------------------------
# 3. Retouches à la main, par contenu (clé = identifiant d'adresse sur l'ancien site)
# ---------------------------------------------------------------------------
EMOJIS = re.compile('[\U0001F300-\U0001FAFF\u2728\u2600-\u27BF\uFE0F]\\s*')

def _commun(h):
    h = EMOJIS.sub('', h)               # Émojis décoratifs : lus un par un par les lecteurs d'écran.
    h = h.replace(' – ', ' - ')         # Même écriture que le lot de novembre (WordPress affiche un tiret demi-cadratin).
    return re.sub(r'\s+</(a|strong|b|em)>', r'</\1>', h)

def r_boutique(h):
    for mot in ('Adresse', 'Local', 'Activité', 'Bail'):   # En gras sur la page d'origine (mise en forme perdue au relevé).
        assert f'<p>{mot} :' in h
        h = h.replace(f'<p>{mot} :', f'<p><strong>{mot}</strong> :')
    h = h.replace('<i></i> Retrouvez le programme ici ! Chez Amandine 38, jusqu\'au 1er mars 2027', 'Le programme : Chez Amandine 38, jusqu\'au 1er mars 2027')
    return h.replace('Rond_Plan-de-travail-1.jpg" alt=""', 'Rond_Plan-de-travail-1.jpg" alt="Louez-moi ! Une semaine, un mois… 04 74 96 70 52"')

def r_chats(h):
    assert '<p><b>Vous êtes propriétaire d’un chat ?</b></p>' in h
    h = h.replace('<p><b>Vous êtes propriétaire d’un chat ?</b></p>', '<h2>Vous êtes propriétaire d’un chat ?</h2>')
    return h.replace('Villefontaine , le centre-ville', 'Villefontaine, le centre-ville')

def r_braderie(h, champs):
    c = champs[0]['html']   # Champ « Contact » de l'ancien agenda, utilisé pour les horaires d'ouverture.
    assert c.startswith('<p>Ouverture exceptionnelle du Bloc [155]</p>')
    return h + c.replace('<p>Ouverture exceptionnelle du Bloc [155]</p>', '<h2>Ouverture exceptionnelle du Bloc [155]</h2>', 1)

def r_concert(h, champs):
    a = '<p>Au programme :<br> L’ensemble vocal Accord Sensible, sous la direction de Lucie Lerède, pour des chants qui font vibrer le cœur<br> Des contes de Noël, pour émerveiller petits et grands<br> L’ensemble instrumental Les Accord’elles, pour des mélodies pleines de douceur et d’harmonie</p>'
    assert a in h, h
    h = h.replace(a, '<p>Au programme :</p><ul><li>L’ensemble vocal Accord Sensible, sous la direction de Lucie Lerède, pour des chants qui font vibrer le cœur</li><li>Des contes de Noël, pour émerveiller petits et grands</li><li>L’ensemble instrumental Les Accord’elles, pour des mélodies pleines de douceur et d’harmonie</li></ul>')
    return h.replace('Concert-de-Noel.jpg" alt=""', 'Concert-de-Noel.jpg" alt="Affiche du concert de Noël : ensemble vocal Accord Sensible (direction Lucie Lerède), contes de Noël, ensemble instrumental Les Accord’elles. Dimanche 13 décembre 2026 à 17 h, église de Villefontaine. Gratuit, libre participation aux frais."')

def r_marche(h, champs):
    # Phrase d'accroche balisée comme un titre : elle redevient un paragraphe.
    h = re.sub(r'^<h2>(.*?)</h2>', r'<p><strong>\1</strong></p>', h)
    h = h.replace('cadeaux,<br> de décorations', 'cadeaux, de décorations')
    return h + '<p><a href="https://villefontaine.fr/wp-content/uploads/2026/11/Depliant-A4-Marche-de-noel-2026_version-web.pdf">Programme du marché de Noël</a></p>'

def r_ephemeres(h, champs):
    h = h.replace('Terrein de basket', 'Terrain de basket').replace('(accessible entre 18h à 21h30</li>', '(accessible de 18h à 21h30)</li>')
    return h + champs[0]['html']   # Mention sur le droit à l'image.

RETOUCHES = {
    'la-belle-ephemere-boutique-en-centre-ville': r_boutique,
    'campagne-de-sterilisation-des-chats-errants-3': r_chats,
    'la-grande-braderie': r_braderie,
    'concert-de-noel-3': r_concert,
    'marche-de-noel-3': r_marche,
    'spectacle-poetique-les-ephemeres-de-villefontaine': r_ephemeres,
}

# Thématiques des événements ajoutés (l'ancien agenda ne classait rien) : voir aussi thematiques.py.
THEMES = {
    'evt-40347': ['Culture et patrimoine'],   # La grande braderie (collectif d'artistes, Le Bloc [155])
    'evt-40286': ['Culture et patrimoine'],   # Concert de Noël
    'evt-40245': ['Culture et patrimoine'],   # Spectacle poétique : Les éphémères
    'evt-35786': ['Animations et fêtes'],     # Marché de Noël
    'evt-40327': ['Vie citoyenne'],           # Vœux à la population
    'evt-39817': ['Vie citoyenne'],           # Conseil municipal (comme en novembre)
}

# Heures retirées : sur plusieurs jours, l'ancien agenda donnait l'heure du vernissage et celle de la fermeture du dernier jour
# (« 18 h à 18 h » sur la fiche). Les horaires d'ouverture, différents selon les jours, sont dans le texte.
SANS_HEURES = {'evt-40347'}   # La grande braderie

# ---------------------------------------------------------------------------
# 4. Conversion
# ---------------------------------------------------------------------------
def blocs_de(h, titre, slug):
    ctx = Contexte(titre)
    blocs = nettoie_blocs(convertir_noeuds([{'t': 'html', 'html': h}], ctx), slug)
    return finalise('\n\n'.join(b for b in blocs if b))

def actualite(a):
    h = _commun(a['html'])
    if a['slug'] in RETOUCHES:
        h = RETOUCHES[a['slug']](h)
    return {'cle': 'actu-' + str(a['id']), 'titre': phrase(a['titre']), 'slug': a['slug'], 'date': a['date'],
            'extrait': a['extrait'][:300], 'contenu': blocs_de(h, a['titre'], a['slug']), 'image': a['image'],
            'categories': a['categories'], 'ancien': a['ancien']}

def evenement(e):
    h = _commun(e['html'])
    champs = [dict(c, html=_commun(c['html'])) for c in e.get('champs', [])]
    if e['slug'] in RETOUCHES:
        h = RETOUCHES[e['slug']](h, champs)
    # Comme dans construire.py : l'ancien agenda enregistre l'heure locale comme si elle était en temps universel.
    d0 = datetime.datetime.fromtimestamp(e['srow'], datetime.timezone.utc)
    d1 = datetime.datetime.fromtimestamp(e['erow'], datetime.timezone.utc)
    cle = 'evt-' + str(e['id'])
    return {'cle': cle, 'titre': e['titre'], 'slug': e['slug'], 'date': e['date'], 'contenu': blocs_de(h, e['titre'], e['slug']),
            'image': e['image'], 'debut': d0.strftime('%Y-%m-%d'), 'fin': d1.strftime('%Y-%m-%d') if d1.date() > d0.date() else '',
            'heure_debut': '' if cle in SANS_HEURES else d0.strftime('%H:%M'),
            'heure_fin': d1.strftime('%H:%M') if d1 > d0 and cle not in SANS_HEURES else '',
            'lieu': e['lieu'], 'adresse': e.get('adresse', ''), 'themes': list(THEMES.get(cle, [])), 'infos': '', 'lien': '',
            'annule': bool(re.search(r'annul', e['titre'], re.I)), 'ancien': '/events/' + e['slug'] + '/'}

if __name__ == '__main__':
    releve = json.load(open(sys.argv[1], encoding='utf-8'))
    lot = json.load(open('contenus.json', encoding='utf-8'))
    bilan = {}
    for etape, convertit in (('actualites', actualite), ('evenements', evenement)):
        places = {c['cle']: i for i, c in enumerate(lot[etape])}
        bilan[etape] = []
        for source in releve[etape]:
            nouveau = convertit(source)
            if nouveau['cle'] in places:
                lot[etape][places[nouveau['cle']]] = nouveau
                bilan[etape].append((nouveau['cle'], 'remplacé', nouveau['titre']))
            else:
                lot[etape].append(nouveau)
                bilan[etape].append((nouveau['cle'], 'ajouté', nouveau['titre']))
    thematiques.appliquer(lot['evenements'])
    json.dump(lot, open('contenus.json', 'w', encoding='utf-8'), ensure_ascii=False)
    for etape, lignes in bilan.items():
        print(etape, ':', len(lot[etape]), 'dans le lot')
        for cle, action, titre in lignes:
            print('  ', cle, action, '|', titre)
        print('   cles =', json.dumps([l[0] for l in lignes]))
