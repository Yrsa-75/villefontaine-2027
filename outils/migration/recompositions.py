# -*- coding: utf-8 -*-
"""
Pages recomposées à la main pour suivre le document « ARCHITECTURE SITE NEW » (25/11/2026) : les passages en bleu
du document décrivent ce que chaque page doit contenir.

Retour de la mairie du 27/11/2026 : « la même simplicité qu'epernay.fr : un pavé, une image, un titre, vers une page
de contenu ». Budget, Jumelage et Services publics ne contiennent donc plus que des pavés cliquables vers leurs
sous-pages ; Services municipaux n'est plus qu'un annuaire de cartes.

Ces pages ne viennent pas d'une conversion automatique de l'ancien site : leur contenu est décrit ici, puis appliqué
au lot pages.json. Le fichier ne dépend pas de l'export XML de l'ancien site :
- python3 recompositions.py : met à jour pages.json (pages remplacées ou ajoutées, repérées par leur clé) ;
- construire.py l'appelle aussi, pour qu'une reconstruction complète du lot ne perde pas ces pages.
"""
import json
from convertir import j, esc, b_paragraphe, b_titre, b_documents, b_chiffres, b_details, b_boutons, b_a_savoir

DOCS = 'https://villefontaine.fr/wp-content/uploads/'


def page(cle, titre, slug, parent, ordre, extrait, blocs, icone='doc', image='', statut='publish', gabarit=''):
    return {'cle': cle, 'titre': titre, 'slug': slug, 'parent': parent, 'ordre': ordre, 'extrait': extrait,
            'contenu': '\n\n'.join(b for b in blocs if b), 'image': image, 'gabarit': gabarit, 'contact': {},
            'statut': statut, 'icone': icone}


def b_sous_pages(titre, masque=False):
    """Pavés automatiques vers les sous-pages. masque=True : la page ne contient que les pavés, le titre de section
    n'est pas affiché (il reste lu par les lecteurs d'écran)."""
    a = {"titre": titre, "lock": {"move": False, "remove": True}}
    if masque:
        a["titreMasque"] = True
    return f'<!-- wp:vf/sous-pages {j(a)} /-->'


def b_liste_definitions(items):
    """Liste à puces « terme : explication » (le terme en gras)."""
    lis = ''.join(f'<!-- wp:list-item -->\n<li><strong>{esc(t)}</strong> : {d}</li>\n<!-- /wp:list-item -->\n\n' for t, d in items)
    return '<!-- wp:list -->\n<ul class="wp-block-list">' + lis.rstrip('\n') + '</ul>\n<!-- /wp:list -->'


def b_image(url, alt):
    jeton = 'VFIMG' + __import__('hashlib').md5(url.encode()).hexdigest()[:10]
    return (f'<!-- wp:image {{"id":{jeton},"sizeSlug":"large","linkDestination":"none"}} -->\n'
            f'<figure class="wp-block-image size-large"><img src="{url}" alt="{esc(alt)}" class="wp-image-{jeton}"/></figure>\n<!-- /wp:image -->')


# ---------------------------------------------------------------------------
# 1. Le budget de la commune : 6 rectangles (une page par année + les chiffres clés)
# ---------------------------------------------------------------------------
# Documents publiés par la mairie sur le site actuel, classés par année budgétaire. Le compte de l'année précédente
# (compte administratif, devenu compte financier unique) est voté en même temps que le budget : il est rangé avec lui.
BUDGETS = [
    (2026, [
        ('Rapport d’orientation budgétaire 2026', '2026/03/PJ-Rapport-dOrientation-Budgetaire.pdf'),
        ('Budget primitif 2026 : maquette budgétaire', '2026/05/Maquette-budgetaire-BP-2026.pdf'),
        ('Compte financier unique 2025', '2026/05/Maquette-budgetaire-CFU-2025.pdf'),
    ]),
    (2025, [
        ('Rapport d’orientation budgétaire 2025', '2025/03/PJ-RAPPORT-DORIENTATION-BUDGETAIRE-2025.pdf'),
        ('Budget 2025 de la commune', '2025/04/Budget-2025-de-la-commune.pdf'),
        ('Budget primitif 2025 : rapport de présentation', '2025/04/BP-2025-RAPPORT-DE-PRESENTATION.pdf'),
        ('Compte administratif 2024', '2025/04/Compte-administratif-2024.pdf'),
        ('Compte administratif 2024 : rapport de présentation', '2025/04/CA-2024-RAPPORT-DE-PRESENTATION.pdf'),
    ]),
    (2024, [
        ('Rapport d’orientation budgétaire 2024', '2024/02/RAPPORT-DORIENTATION-BUDGETAIRE-2024.pdf'),
        ('Budget primitif 2024', '2024/05/BUDGET-PRIMITIF-2024.pdf'),
        ('Budget primitif 2024 : rapport de présentation', '2024/05/BP-2024-RAPPORT-DE-PRESENTATION.pdf'),
        ('Compte administratif 2023', '2024/05/COMPTE-ADMINISTRATIF-2023.pdf'),
        ('Compte administratif 2023 : rapport de présentation', '2024/05/CA-2023-RAPPORT-DE-PRESENTATION.pdf'),
    ]),
    (2023, [
        ('Rapport d’orientation budgétaire 2023', '2024/02/RAPPORT-DORIENTATION-BUDGETAIRE-2023.pdf'),
        ('Budget primitif 2023', '2024/02/Budget-Primitif-2023-signe.pdf'),
    ]),
    # Documents 2022 : présents dans la médiathèque du site actuel mais plus affichés sur la page Budget.
    (2022, [
        ('Rapport d’orientation budgétaire 2022', '2022/04/RAPPORT-DORIENTATION-BUDGETAIRE-2022.pdf'),
        ('Budget primitif 2022', '2022/08/BP-2022-SIGNE.pdf'),
        ('Compte administratif 2021', '2022/08/CA-2021-SIGNE.pdf'),
    ]),
]


def resume_annee(annee, docs):
    """Chapô d'une page annuelle, selon les documents réellement disponibles."""
    titres = ' '.join(t for t, _ in docs).lower()
    morceaux = []
    if 'orientation' in titres:
        morceaux.append('orientations budgétaires')
    if 'budget' in titres:
        morceaux.append('budget voté')
    if 'compte' in titres:
        morceaux.append(f'compte de l’année {annee - 1}')
    phrase = ', '.join(morceaux[:-1]) + (' et ' if len(morceaux) > 1 else '') + morceaux[-1]
    return phrase[0].upper() + phrase[1:] + '.'


def pages_budget():
    pages = [page(
        'budget', 'Budget de la commune', 'budget', 'la-mairie', 3,
        'Pour bien comprendre le budget et les investissements de la ville.',
        [
            # Retour de la mairie du 27/11/2026 : uniquement les pavés cliquables (ni introduction, ni lexique).
            b_sous_pages('Consulter le budget', masque=True),
        ],
        icone='citoyen', image=DOCS + '2021/04/budget-participatif-freepik-scaled.jpg', gabarit='page-pleine-largeur',
    )]
    for rang, (annee, docs) in enumerate(BUDGETS, start=1):
        pages.append(page(
            f'budget-{annee}', f'Budget {annee}', f'budget-{annee}', 'budget', rang, resume_annee(annee, docs),
            [
                b_paragraphe(f'Les documents du budget {annee} de la commune, tels qu’ils ont été présentés au conseil municipal.'),
                b_documents([(t, DOCS + u) for t, u in docs]),
            ],
            icone='calendrier',
        ))
    # Chiffres clés : la répartition des dépenses publiée par la mairie sur le site actuel (graphique non daté).
    repartition = [
        ('29 %', 'Éducation, familles : 7,7 millions d’euros'),
        ('24 %', 'Gestion des ressources, services généraux, administration, sécurité : 6,5 millions d’euros'),
        ('19 %', 'Culture, vie associative, action sociale, sport : 4,8 millions d’euros'),
        ('15 %', 'Environnement, aménagement, cadre de vie : 4,1 millions d’euros'),
        ('13 %', 'Autofinancement dégagé : 3,4 millions d’euros'),
    ]
    pages.append(page(
        'budget-chiffres-cles', 'Les chiffres clés', 'chiffres-cles', 'budget', len(BUDGETS) + 1,
        'La répartition des dépenses de la ville, en un coup d’œil.',
        [
            b_paragraphe('École, cadre de vie, culture, sport, action sociale : voici comment les dépenses de la ville se répartissent entre ses grandes missions.'),
            b_titre('La répartition des dépenses', 2),
            b_chiffres([{'nombre': n, 'libelle': l} for n, l in repartition]),
            b_image(DOCS + '2024/07/Diagramme.png', 'Graphique circulaire de la répartition des dépenses de la ville. Les parts et les montants sont ceux indiqués juste au-dessus.'),
            b_paragraphe('Pour le détail, consultez les documents de chaque année sur la page <a href="/la-mairie/budget/">Budget de la commune</a>.'),
        ],
        icone='info',
    ))
    return pages


# ---------------------------------------------------------------------------
# 2. Les grands rendez-vous sportifs et culturels : agenda de la page, par catégorie
# ---------------------------------------------------------------------------
# Thématiques de l'agenda affichées sur la page (slugs) : un bouton par thématique permet de choisir.
# Décision de Ju du 26/11/2026 : « Culture et patrimoine » (déjà présente dans l'agenda) et « Sport ».
THEMES_GRANDS_RDV = ['culture-et-patrimoine', 'sport']


def b_agenda_selection(titre, themes, nombre=9):
    return f'<!-- wp:vf/agenda-prochains {j({"format": "cartes", "nombre": nombre, "titre": titre, "thematiques": themes})} /-->'


def recompose_grands_rdv(p):
    p['image'] = DOCS + '2026/02/1140x450px-FdM2025.webp'  # 1re photo du carrousel de la page d'origine (règle de Ju)
    """Place l'agenda (sport et culture) juste après l'introduction et donne un titre aux temps forts de l'année.
    Le texte, les accordéons et les photos viennent de la conversion de l'ancien site : ils ne sont pas réécrits."""
    import re
    contenu = re.sub(r'\s*<!-- wp:vf/agenda-prochains [^>]*?/-->', '', p['contenu'])
    contenu = contenu.replace('<!-- wp:heading -->\n<h2 class="wp-block-heading">Les temps forts de l’année</h2>\n<!-- /wp:heading -->\n\n', '')
    debut = contenu.find('<!-- wp:details')
    if debut < 0:
        return p
    intro, suite = contenu[:debut].rstrip(), contenu[debut:]
    p['contenu'] = '\n\n'.join([intro, b_agenda_selection('Les prochains rendez-vous', THEMES_GRANDS_RDV), b_titre('Les temps forts de l’année', 2), suite])
    return p


# ---------------------------------------------------------------------------
# 3. Jumelage : 4 pavés cliquables, une page par ville jumelle (retour de la mairie du 27/11/2026)
# ---------------------------------------------------------------------------
# Textes repris de la page du site actuel (« Zoom sur nos villes jumelées »), fautes de noms propres corrigées
# (Francfort, la Hesse, Saxe-Anhalt, Kahl am Main). L'historique et « Qu'est-ce que le jumelage ? » ne sont pas repris
# (la mairie les juge en doublon). Le 26/11, Ju avait choisi des rectangles sans sous-page ; la mairie a demandé
# le 27/11 un accès direct vers une page par ville.
VILLES_JUMELLES = [
    ('kahl-am-main', 'Kahl am Main', 'Allemagne, jumelée depuis 1981.',
     ['Premier partenaire de Villefontaine. Kahl am Main est situé à 30 kilomètres de Francfort, à la limite entre la Hesse et la Bavière, dans une région d’étangs et de forêts.']),
    ('bitterfeld-wolfen', 'Bitterfeld-Wolfen', 'Allemagne, jumelée depuis le 23 avril 1994.',
     ['Notre second jumelage allemand s’est fait afin de développer les échanges scolaires pour les élèves du secondaire, ce qui n’est pas possible à Kahl am Main, dépourvu de lycées.',
      'Située à 30 km de Leipzig, dans le Land de Saxe-Anhalt, Wolfen s’honore d’un passé qui remonte à 600 ans.']),
    ('gremda', 'Gremda', 'Tunisie, jumelée depuis le 6 novembre 1994.',
     ['La ville est située à une dizaine de kilomètres au nord-ouest de Sfax, dans la région qu’on appelle le Sahel. Depuis la signature du jumelage avec Villefontaine, plusieurs échanges scolaires ont déjà eu lieu.']),
    ('salzano', 'Salzano', 'Italie, jumelée depuis le 16 mai 2009.',
     ['Ce jumelage a été conclu dans une volonté de consolider la connaissance et l’amitié entre les deux communautés. Salzano fait partie de la ville métropolitaine de Venise, en Vénétie.']),
]


def recompose_jumelage(p):
    """La page ne contient plus que les 4 pavés (bloc automatique : une page ajoutée sous Jumelage crée son pavé)."""
    p['contenu'] = b_sous_pages('Nos villes jumelées', masque=True)
    p['gabarit'] = 'page-pleine-largeur'   # uniquement les pavés : pas de colonne latérale
    return p


def pages_jumelage():
    pages = []
    for rang, (slug, ville, quand, texte) in enumerate(VILLES_JUMELLES, start=1):
        pages.append(page(f'jumelage-{slug}', ville, slug, 'jumelage', rang, quand,
                          [b_paragraphe(x) for x in texte], icone='lieu'))
    return pages


# ---------------------------------------------------------------------------
# 4. Les services municipaux : uniquement l'annuaire des services, en cartes (retour de la mairie du 27/11/2026)
# ---------------------------------------------------------------------------
# Coordonnées et horaires repris des 11 accordéons de la page du site actuel (un accordéon regroupait parfois
# plusieurs services : ils ont chacun leur carte). Retirés de la page : la partie « Contacter la mairie » (ses
# informations sont dans la première carte), le visuel de l'hôtel de ville rénové, la carte des services et la phrase
# d'attente de l'organigramme.
# Adresses complétées le 10/12/2026 (demande de Ju) à partir du tableau des lieux fourni par la mairie
# (« POI 2027 Carte web ») : Info jeunes, CCAS, MJD et les trois maisons pour tous. La coordinatrice sociale reprend
# l'adresse déjà publiée sur la page Police municipale et gendarmerie. Le Phare : l'adresse des accordéons du site
# actuel (15 F impasse Ambroise Croizat) est remplacée par celle du tableau et de la page Le Phare
# (39 rue Jean-Paul Sartre), à faire confirmer par la mairie. Sans adresse trouvée : État civil, Éducation,
# Urbanisme, Vie sportive et culturelle, Économie.
COURRIEL_MAIRIE = 'contact.habitants@mairie-villefontaine.fr'
RDV = 'Ouvert au public sur rendez-vous.'
SERVICES_MUNICIPAUX = [
    dict(titre='Accueil de l’hôtel de ville', texte='Les services accueillent le public uniquement sur rendez-vous.',
         adresse='Place Pierre Mendès France\n38090 Villefontaine', tel='04 74 96 00 00', courriel=COURRIEL_MAIRIE,
         horaires='Lundi, mardi, mercredi et vendredi : 8 h 30 à 12 h et 13 h 30 à 17 h\nJeudi : 10 h 30 à 12 h et 13 h 30 à 17 h\n1er samedi du mois : 8 h 30 à 12 h'),
    dict(titre='État civil', texte=RDV + ' Carte d’identité ou passeport : attendez le SMS qui signale son arrivée en mairie avant de prendre rendez-vous pour le retrait.',
         lien='https://villefontaine.espace-citoyen.fr/#!portreq', lienTexte='Prendre rendez-vous sur l’Espace citoyen'),
    dict(titre='Éducation', texte=RDV, tel='04 74 96 00 00'),
    dict(titre='Urbanisme', texte=RDV, tel='04 74 96 70 20'),
    # Sur le site actuel, l'adresse affichée (info-jeunes@) et l'adresse du lien (bureau.information.jeunesse@) diffèrent :
    # c'est l'adresse affichée qui est reprise, à faire confirmer par la mairie.
    dict(titre='Info jeunes Villefontaine', adresse='90 avenue de la Verpillière', courriel='info-jeunes@mairie-villefontaine.fr',
         horaires='Lundi : 13 h 30 à 17 h 30\nMercredi : 9 h à 12 h et 13 h 30 à 17 h 30\nVendredi : 13 h 30 à 17 h 30'),
    dict(titre='Centre communal d’action sociale (CCAS)', adresse='56 rue du Midi', tel='04 74 96 70 35',
         horaires='Du mardi au vendredi : 9 h à 12 h 30 et 13 h 30 à 17 h\nFermé au public le lundi'),
    dict(titre='Centre technique municipal (CTM)', adresse='9 rue Benoît Frachon', tel='04 74 96 02 18',
         courriel='accueil.ctm@mairie-villefontaine.fr', horaires='Du lundi au vendredi : 8 h 30 à 12 h'),
    dict(titre='Coordinatrice sociale en gendarmerie', texte='Pour toute problématique sociale en lien avec la gendarmerie.',
         adresse='7 rue Montgolfier', tel='06 16 14 16 06',
         horaires='Lundi, mardi, jeudi et vendredi : 9 h à 12 h et 14 h à 17 h 30\nMercredi : 9 h à 12 h'),
    dict(titre='Vie sportive et culturelle', courriel='associationsportculture@mairie-villefontaine.fr'),
    dict(titre='Économie', texte='Commerces, marchés, entreprises.', courriel='deveco@mairie-villefontaine.fr'),
    dict(titre='Le Phare', texte='Au service des Villards de plus de 60 ans.', adresse='39 rue Jean-Paul Sartre', tel='04 74 96 58 61'),
    dict(titre='Maison de la justice et du droit (MJD)', adresse='14 place du 11 Novembre 1918', tel='04 74 96 94 67', courriel='mjd@mairie-villefontaine.fr'),
    dict(titre='Maison pour tous Denise Tronchet', texte='Servenoble et Saint-Bonnet.', adresse='3 rue Pasteur', courriel='mpt.tronchet@mairie-villefontaine.fr'),
    dict(titre='Maison pour tous Abdellatif Loukili', texte='Les Roches.', adresse='Place Nelson Mandela', courriel='mpt.loukili@mairie-villefontaine.fr'),
    dict(titre='Maison pour tous Florence Arthaud', texte='Les Fougères.', adresse='601 chaussée des Escoffiers', courriel='mpt.arthaud@mairie-villefontaine.fr'),
    dict(titre='Police municipale', texte='Urgences : composez le 17.', adresse='15 rue Serge Mauroit', tel='04 74 96 66 15',
         horaires='Accueil téléphonique et physique\nDu lundi au vendredi : 9 h à 12 h et 13 h à 16 h'),
]


def b_contact(titre, **champs):
    d = {'titre': titre, 'texte': '', 'adresse': '', 'tel': '', 'courriel': '', 'lien': '', 'horaires': ''}
    d.update(champs)
    return f'<!-- wp:vf/contact-carte {j(d)} /-->'


def b_grille_contacts(cartes, niveau=2):
    """Annuaire : cartes contact rangées en grille. Le nom de chaque service est un titre (niveau 2 par défaut)."""
    dedans = '\n\n'.join(b_contact(c['titre'], niveau=niveau, **{k: v for k, v in c.items() if k != 'titre'}) for c in cartes)
    return ('<!-- wp:group {"className":"vf-grille-contacts","layout":{"type":"default"}} -->\n'
            '<div class="wp-block-group vf-grille-contacts">' + dedans + '</div>\n<!-- /wp:group -->')


def recompose_services_municipaux(p):
    p['contenu'] = b_grille_contacts(SERVICES_MUNICIPAUX)
    p['gabarit'] = 'page-pleine-largeur'   # pas de colonne latérale : les cartes prennent toute la largeur
    p['contact'] = {}
    return p


# ---------------------------------------------------------------------------
# 5. Services publics : 4 pavés cliquables, une page par organisme (retour de la mairie du 27/11/2026)
# ---------------------------------------------------------------------------
# D'où viennent les contenus (question de la mairie du 27/11/2026) :
# - Pimms : textes, accordéons, documents et coordonnées repris de la page « Services publics » du site actuel ;
# - France Travail, La Poste, impôts : ces organismes n'ont aucun contenu sur le site actuel. Les textes de présentation
#   ont été rédigés par YRSA et les coordonnées relevées le 26/11/2026 sur : francetravail.fr (page de l'agence de
#   Villefontaine), le localisateur de bureaux de La Poste (bureau des Dauphins), un annuaire NON officiel pour l'adresse
#   du service des impôts, et le numéro national des impôts des particuliers. Tout est à valider par la mairie.
def pages_services_publics(source):
    """source : contenu d'où reprendre les accordéons et les documents du Pimms (ancienne page ou sous-page Pimms)."""
    import re
    accordeons = re.findall(r'<!-- wp:details -->.*?<!-- /wp:details -->', source, re.S)
    documents = re.search(r'<!-- wp:vf/documents [^>]*?/-->', source)
    # Le Pimms mobile : la liste des dates d'avril est périmée, la tournée à jour est dans le document joint.
    accordeons = [re.sub(r'\s*<!-- wp:list -->\s*<ul class="wp-block-list"><!-- wp:list-item -->\s*<li>Mardi 1er avril</li>.*?<!-- /wp:list -->', '', a, flags=re.S) for a in accordeons]
    mere = 'services-publics'
    return [
        page('services-publics-france-travail', 'France Travail', 'france-travail', mere, 1,
             'Demande d’emploi, allocations, accompagnement : l’agence France Travail de Villefontaine.', [
                 b_paragraphe('France Travail s’occupe principalement des dossiers de demande d’emploi et du versement des allocations de chômage. L’agence propose un accompagnement personnalisé vers l’emploi et des ateliers collectifs thématiques (CV, lettre de motivation, etc.).'),
                 b_contact('Agence France Travail de Villefontaine', texte='Employeurs : composez le 3995.',
                           adresse='315 rue Serge Mauroit\n38090 Villefontaine', tel='3949',
                           horaires='Sans rendez-vous : du lundi au vendredi, de 8 h 30 à 12 h 30\nSur rendez-vous : lundi, mardi et mercredi de 12 h 30 à 16 h 30, vendredi de 12 h 30 à 15 h 30',
                           lien='https://www.francetravail.fr/annuaire/votre-agence-francetravail/villefontaine-38090'),
             ], icone='citoyen'),
        page('services-publics-la-poste', 'La Poste', 'la-poste', mere, 2,
             'Le bureau de poste et l’agence postale communale de Villefontaine.', [
                 b_paragraphe('Deux points de contact La Poste vous accueillent à Villefontaine.'),
                 b_contact('Bureau de poste Villefontaine Les Dauphins', adresse='Place de l’Hôtel de Ville\n38090 Villefontaine',
                           horaires='Du lundi au vendredi : 9 h à 12 h 30 et 14 h à 17 h 30\nSamedi : 9 h à 12 h',
                           lien='https://www.labanquepostale.fr/particulier/localisation_bureau/resultat_localisation_bureau.detail.html/villefontaine-lesdauphins-385530.html'),
                 b_contact('Agence postale communale', adresse='601 chaussée des Escoffiers\n38090 Villefontaine', lien='https://www.laposte.fr/bureaux-poste'),
             ], icone='courriel'),
        page('services-publics-impots', 'Impôts', 'impots', mere, 3,
             'Le service des impôts des particuliers et les démarches en ligne.', [
                 b_paragraphe('Le service des impôts des particuliers est installé au centre des finances publiques, place Charles-de-Gaulle. La plupart des démarches peuvent aussi se faire en ligne, depuis votre espace particulier sur impots.gouv.fr.'),
                 b_contact('Service des impôts des particuliers', adresse='Centre des finances publiques\nPlace Charles-de-Gaulle\n38097 Villefontaine Cedex',
                           tel='0 809 401 401', lien='https://www.impots.gouv.fr/'),
             ], icone='doc'),
        page('services-publics-pimms', 'Pimms Médiation Isère, France services', 'pimms-france-services', mere, 4,
             'Un lieu d’accueil ouvert à tous pour être aidé dans ses démarches administratives.', [
                 photos([(DOCS + '2020/10/slider-equipe-PIMMS-2020.jpg', 'L’équipe du Pimms devant ses locaux.', 'Équipe du PIMMS 2020'),
                           (DOCS + '2019/05/Pimms.jpg', 'L’enseigne du Pimms sur la façade.', 'Le PIMMS MEDIATION ISERE à Villefontaine')]),
                 b_paragraphe('Depuis 25 ans, les Pimms sont des lieux d’accueil ouverts à tous. Des médiateurs sociaux, professionnels du lien social, aident les habitants dans leurs démarches administratives pour un meilleur accès aux services publics.'),
                 b_paragraphe('Ouvert à Villefontaine en 2014, le Pimms Médiation Isère œuvre à l’accessibilité des habitants aux services nécessaires à la vie courante : il relaie et facilite la compréhension, complète l’offre de services de ses partenaires et propose des services généralistes (information de premier niveau, mise en rapport avec le bon interlocuteur).'),
                 b_contact('Pimms Médiation Isère de Villefontaine', adresse='8 place Jean Jaurès\n38090 Villefontaine', tel='04 37 05 03 69',
                           courriel='villefontaine@pimmsmediation.fr', lien='https://www.pimmsmediation.fr/'),
                 b_paragraphe('Ses partenaires sont : la ville de Villefontaine, la CAPI, EDF, La Poste, SDH, ACTIS, CDC Habitat Social, Keolis Porte de l’Isère.'),
                 b_paragraphe('Trois autres points d’accueil sont situés sur le territoire : à Grenoble, Vizille et à Pont-de-Claix pour le Sud-Isère, ainsi que deux bus France Services.'),
                 b_paragraphe('L’équipe de Villefontaine est constituée de 5 médiateurs sociaux. Elle peut également accueillir des stagiaires (élèves, adultes en formation ou reconversion professionnelle).'),
                 '\n\n'.join(accordeons),
                 documents.group(0) if documents else '',
                 b_boutons([('Rejoignez le réseau Facebook du Pimms Médiation de Villefontaine', 'https://www.facebook.com/pimmsmediationisere/')]),
             ], icone='info'),
    ]


def recompose_services_publics(p):
    """La page ne contient plus que les 4 pavés. La photo du Pimms du bandeau est retirée (elle « mélangeait tout »)."""
    p['contenu'] = b_sous_pages('Les services publics à Villefontaine', masque=True)
    p['image'] = ''
    p['contact'] = {}
    p['gabarit'] = 'page-pleine-largeur'
    return p


# ---------------------------------------------------------------------------
# 6. Info Jeunes : page refaite à la main d'après la page du site actuel (signalement de Ju du 30/11/2026)
# ---------------------------------------------------------------------------
# La conversion automatique avait sorti les horaires, le téléphone et le courriel dans l'encart de la colonne latérale,
# retiré la carte Google Maps (service tiers sans consentement) et laissé de côté les 3 photos du haut de page et
# « À voir aussi » : il restait deux titres sans rien dessous. Elle avait aussi recopié deux défauts de la page
# d'origine (le matériel de l'espace numérique balisé comme des titres, les conditions de la bourse précédées de « > »).
def b_liste(items):
    lis = ''.join(f'<!-- wp:list-item -->\n<li>{x}</li>\n<!-- /wp:list-item -->' for x in items)
    return f'<!-- wp:list -->\n<ul class="wp-block-list">{lis}</ul>\n<!-- /wp:list -->'


def b_galerie(images):
    """images : liste de (adresse, texte alternatif)."""
    dedans = '\n\n'.join(b_image(u, a) for u, a in images)
    return ('<!-- wp:gallery {"linkTo":"none"} -->\n<figure class="wp-block-gallery has-nested-images columns-default is-cropped">'
            + dedans + '</figure>\n<!-- /wp:gallery -->')


def b_cartes(cartes, colonnes=2, niveau=3):
    """Bloc « Cartes de liens » : pavés cliquables vers d'autres pages."""
    return f'<!-- wp:vf/cartes-liens {j({"cartes": cartes, "colonnes": colonnes, "niveau": niveau})} /-->'


def page_info_jeunes():
    p = page(
        'info-jeunes', 'Info Jeunes', 'info-jeunes', 'jeunesse', 1,
        'Le B.I.J. est un lieu d’information libre et gratuit à destination des jeunes Villards.',
        [
            b_galerie([
                (DOCS + '2026/09/20260922_114100.jpg', 'Le mur de documentation d’Info Jeunes : brochures classées par thème et classeurs en libre consultation.'),
                (DOCS + '2024/09/Espace-informatique.jpg', 'L’espace informatique d’Info Jeunes : des postes en libre accès et une table de travail.'),
                (DOCS + '2026/09/20260922_114045.jpg', 'L’accueil d’Info Jeunes et ses présentoirs de brochures.'),
            ]),
            b_documents([('Les temps forts de l’info jeunes, octobre 2026', DOCS + '2026/09/VOK-Info-Jeunes-temps-forts-Toussaint.pdf')]),
            b_titre('Horaires d’ouverture au public', 2),
            b_contact('Info Jeunes Villefontaine', tel='04 74 96 10 24', courriel='info-jeunes@mairie-villefontaine.fr',
                      horaires='Lundi : 13 h 30 à 17 h 30\nMercredi : 9 h à 12 h et 13 h 30 à 17 h 30\nVendredi : 13 h 30 à 17 h 30'),
            b_titre('Où trouver Info Jeunes Villefontaine', 2),
            # La carte Google Maps intégrée n'est pas reprise (service tiers chargé sans consentement) : un lien vers une carte la remplace.
            b_paragraphe('90 avenue de la Verpillière, 38090 Villefontaine. <a href="https://www.openstreetmap.org/search?query=90%20avenue%20de%20la%20Verpilli%C3%A8re%2C%20Villefontaine">Voir sur une carte</a>'),
            b_titre('9 thèmes d’information', 2),
            b_image(DOCS + '2023/09/Schema-9-cles.png', 'Les 9 thèmes accompagnés : études, formation, accès aux droits, partir à l\'étranger, orientation, emploi, se divertir, santé, se loger'),
            b_paragraphe('Info Jeunes propose une documentation complète sous forme de fiches CIDJ sur les thématiques suivantes :'),
            b_liste(['étude et métier', 'formation', 'orientation', 'emploi', 'sports et loisirs', 'vacances', 'travail et études à l’étranger', 'vie pratique', 'santé']),
            b_paragraphe('Info Jeunes vous accompagne dans la réalisation de curriculum vitae et lettres de motivation mais aussi dans vos recherches d’emploi.'),
            b_titre('En libre consultation', 2),
            b_paragraphe('De nombreux documents sont en libre consultation tels que :'),
            b_liste(['Brochures d’information jeunesse sur le logement, les jobs d’été, l’engagement, les études à l’étranger…', 'Fiches CIDJ : les métiers']),
            b_titre('Un espace numérique', 2),
            b_paragraphe('À la disposition des jeunes Villards se trouvent :'),
            b_liste(['5 postes informatiques', '1 photocopieur et 1 imprimante', '1 scanner', 'Accès Wifi gratuit']),
            b_titre('Des actions partenariales', 2),
            b_paragraphe('Dans le cadre de ses missions, Info Jeunes Villefontaine mène des actions communes avec ses partenaires toute l’année :'),
            b_liste([
                '<strong>Les Chantiers jeunes</strong> : dispositif réservé aux jeunes Villards âgés de 16/17 ans, leur permettant de travailler sur un chantier encadré par la mairie pendant les vacances scolaires. Une expérience enrichissante et rémunérée.',
                '<strong>Les forums jobs d’été</strong> : rencontres avec les entreprises qui proposent des offres d’emplois saisonniers. Il est organisé chaque année à Villefontaine pendant les vacances de printemps.',
                'Éducation aux médias',
                '<strong>B.S.A</strong> : interventions dans les écoles, accompagnement à la recherche de stage et de contrat d’apprentissage',
                'Journées à thème',
            ]),
            b_titre('Dispositif bourse au permis', 2),
            b_paragraphe('Villefontaine porte depuis 2009 un dispositif de bourse au permis de conduire, soutenu par la CAPI et l’État dans le cadre du « contrat de ville ». Objectif : prendre en charge une partie du coût du permis de conduire afin de favoriser l’accès à l’emploi et les parcours d’insertion professionnelle des Villards les plus en difficulté.'),
            b_paragraphe('Cette aide, d’un montant allant de 200 € à 600 € selon la situation, s’adresse aux Villards inscrits dans un parcours d’insertion professionnelle.'),
            b_paragraphe('Les conditions :'),
            b_liste(['être âgé de 18 à 30 ans ou être chef·fe de famille monoparentale ; être de nationalité française ou avoir un titre de séjour en cours de validité ;',
                     'être titulaire du code de la route et être inscrit dans une auto-école de la CAPI.']),
            b_paragraphe('Dossier à retirer au bureau Info Jeunes.'),
            b_paragraphe('Il sera étudié par une commission et l’aide accordée versée directement à l’auto-école. Le bénéficiaire doit, en parallèle, réaliser des heures de bénévolat auprès d’une association villarde.'),
        ],
        icone='', image=DOCS + '2019/04/Benoit-Gillardeau-BIJ.jpg',
    )
    # Colonne latérale : téléphone et courriel seulement, les horaires sont maintenant dans la page.
    p['contact'] = {'titre': 'Contact', 'adresse': '', 'tel': '04 74 96 10 24', 'courriel': 'info-jeunes@mairie-villefontaine.fr', 'lien': '', 'horaires': ''}
    return p


# ---------------------------------------------------------------------------
# 7. Le Phare : page refaite à la main d'après la page du site actuel (demande de Ju du 30/11/2026)
# ---------------------------------------------------------------------------
# La conversion automatique avait gardé le texte mais perdu 3 des 4 photos du haut de page, l'adresse (carte Google
# Maps retirée, service tiers sans consentement), le lien vers « la chaîne des papis » et « À voir aussi ». Elle avait
# aussi rangé toute la première moitié de la page sous le premier titre, et affichait le contact de l'hôtel de ville
# dans la colonne latérale. Le texte est celui de la page d'origine ; seules des fautes évidentes sont corrigées
# (liste dans docs/etat-du-chantier.md).
def volet(titre, *paragraphes):
    return b_details(titre, [b_paragraphe(x) for x in paragraphes])


def page_le_phare():
    p = page(
        'le-phare', 'Le Phare', 'le-phare', 'seniors', 1,
        'Animations, services de proximité (téléalarme, portage de repas), accompagnement personnalisé dans les demandes d’aide (maintien à domicile, santé, retraite) : découvrez le PHARE, ouvert toute l’année pour les Villards de plus de 60 ans !',
        [
            # La 1re photo du carrousel d'origine (l'entrée du Phare) est l'image du bandeau ; les 2 autres photos sont ici.
            # La 4e image, l'affiche du groupe Tournesol, est une image de texte : illisible en vignette, elle est placée en grand
            # dans le volet « Groupe Tournesol ».
            b_galerie([
                (DOCS + '2026/07/Sejour-Phare-2025.jpg', 'Les participants du séjour 2025 du Phare, en groupe devant leur autocar.'),
                (DOCS + '2025/10/Phare-composition-florale-web.webp', 'Atelier de composition florale au Phare : des participantes réalisent des bouquets.'),
            ]),
            b_paragraphe('L’équipe pluridisciplinaire du Phare vous propose différents services et activités tout au long de l’année.'),
            b_documents([('Découvrez le programme du Phare de octobre à décembre 2026', DOCS + '2026/11/2026-PHARE-programme-octobre-decembre-2026-VF.pdf')]),
            # La carte Google Maps intégrée n'est pas reprise (service tiers chargé sans consentement) : l'adresse et un lien vers une carte la remplacent.
            b_paragraphe('<strong>Le Phare</strong> : 39 rue Jean-Paul Sartre, 38090 Villefontaine. <a href="https://www.openstreetmap.org/search?query=39%20rue%20Jean-Paul%20Sartre%2C%20Villefontaine">Voir sur une carte</a>'),

            b_titre('Accompagnement à la demande d’aides', 2),
            b_paragraphe('Pour toute difficulté concernant la santé, l’accès aux droits ou au logement, la gestion budgétaire, un agent social et une conseillère en économie sociale et familiale vous accompagne.<br>Sur rendez-vous au <a href="/carte-des-services/">PHARE</a> (déplacement à domicile possible).'),

            b_titre('Aide aux démarches administratives et sociales', 2),
            volet('Maintien à domicile', 'Aide sollicitée auprès des organismes partenaires pour financer une aide à domicile, le portage de repas, la téléalarme, l’aménagement du logement (Département, les caisses de retraite de base et complémentaire, les mutuelles, etc).'),
            volet('Du domicile à un lieu de vie adapté', 'Accompagnement et aide à la constitution de la demande : l’accueil sur du long terme, l’accueil temporaire, l’accueil familial ou l’accueil de jour en fonction de la situation.'),
            volet('Accompagnement social',
                  'Chaque villard de plus de 60 ans peut solliciter le travailleur social lorsqu’il rencontre une difficulté liée à la santé, à l’accès aux droits, au logement, à la gestion budgétaire et/ou administrative.',
                  'Le travailleur social reçoit au Phare sur rendez-vous (visites à domicile sous certaines conditions).'),

            b_titre('Service de portage', 2),
            b_paragraphe('<strong>Le portage de repas</strong> consiste à livrer chaque jour à domicile un repas complet aux personnes qui en font la demande. Livraison en fonction de critères de dépendance, toute l’année au rythme souhaité.'),
            b_paragraphe('Comment obtenir ce service ? Contactez le PHARE : <a href="tel:0474960547">04 74 96 05 47</a> ou l’accueil au <a href="tel:0474965861">04 74 96 58 61</a><br>Tarif selon les revenus et suite à une visite à domicile, sauf pour les sorties d’hospitalisation.'),
            b_paragraphe('<strong>Le portage de livres</strong> est également proposé par l’intermédiaire des bibliothèques municipales. Tout habitant de + de 60 ans immobilisé à son domicile pour une période ponctuelle ou durable peut être livré chaque dernier vendredi du mois. La livraison est souvent l’occasion d’un moment d’échanges et de convivialité.'),

            b_titre('Le Phare : un service de proximité', 2),
            volet('Téléalarme', 'La téléalarme vise à faire face à des chutes ou situations d’urgence pour les personnes en perte d’autonomie. Elle permet en cas de besoin une relation directe avec les services de secours, 24h/24h – 365 jours/an. Une liste des prestataires est disponible au Phare.'),
            volet('Transport pour les activités', 'Ce service est réservé aux personnes en perte d’autonomie et permet d’assurer leur transport à proximité du domicile jusqu’au lieu d’activité (nombre de place limité). Une inscription préalable est nécessaire auprès de l’accueil du Phare.'),
            volet('Emplettes', 'Elles consistent à permettre aux personnes en perte d’autonomie et isolées de réaliser de « petites courses », une fois par semaine, avec un transport assuré par un agent du Phare.'),
            volet('Livres à domicile', 'Dans le cadre d’un partenariat avec les bibliothèques villardes, des livres prêtés sont livrés par un agent du Phare. Le choix de l’ouvrage est fait en fonction des préférences de chacun après un entretien téléphonique.'),

            b_titre('Actions de prévention', 2),
            b_documents([('Que faut-il faire pendant la canicule ?', DOCS + '2022/05/DEPLIANT-CANICULE-POUR-LE-SITE-INTERNET-2022.pdf')]),
            b_titre('S’inscrire sur le registre des personnes vulnérables', 3),
            b_paragraphe('Depuis la canicule de 2003, les collectivités ont l’obligation de tenir un registre dans le cadre de leur participation au « plan départemental d’alerte et d’urgence au profit des personnes âgées et/ou en situation de handicap en cas de risques exceptionnels ».'),
            b_paragraphe('Ce registre, conforme au RGPD (Règlement général pour la protection des données) et approuvé par la CNIL (Commission Nationale de l’Informatique et des Libertés), est encadré par les dispositions du code de l’action sociale et des familles. À Villefontaine, il est géré par le CCAS (Centre Communal d’Action Sociale) et permet, notamment en période de canicule, de contacter les personnes inscrites pour vérifier leur état de santé et leur fournir des conseils sanitaires appropriés. Toutes les personnes ayant accès à ces données sont tenues au secret professionnel.'),
            b_paragraphe('Sont concernées les personnes suivantes, qui résident toutes à leur domicile :'),
            b_liste(['Les personnes âgées de 65 ans et plus ;', 'Les personnes de plus de 60 ans reconnues inaptes au travail ;',
                     'Les personnes adultes handicapées bénéficiant de la qualité de travailleur handicapé ou d’une pension d’invalidité.']),
            b_documents([('Formulaire d’inscription sur le registre des personnes vulnérables du Phare', DOCS + '2026/06/FORMULAIRE-INSCRIPTION-CANICULE-2024-ok-1.pdf')]),

            b_titre('Zoom sur les actions d’animations du Phare', 2),
            b_titre('Renforcer le lien social', 3),
            volet('Les ateliers « cuisine »', 'Un groupe d’environ 6 personnes prépare le repas qui sera ensuite partagé avec un groupe plus important'),
            volet('Le Voltaire',
                  'C’est un lieu d’accueil en petit groupe permettant aux personnes isolées et en perte d’autonomie de créer et maintenir du lien social.',
                  'Un agent du Phare les réunit une à deux fois par semaine dans un lieu dédié autour de repas confectionnés sur place par les participants, avec réalisation d’activités collectives, organisation de sorties, des emplettes.'),
            b_details('Groupe Tournesol : tournez le dos à la solitude', [
                b_paragraphe('Ce groupe de bénévoles soutenu par le Phare visite régulièrement des personnes âgées isolées sortant peu ou pas de leur domicile.'),
                b_paragraphe('Objectif ? Créer du lien social, tenir compagnie à la personne et apporter un peu de joie et de chaleur dans le quotidien. Le service est gratuit.'),
                b_paragraphe('<strong>Vous souhaitez recevoir des visites ou devenir bénévoles ?</strong> Contactez le PHARE.'),
                b_image(DOCS + '2026/07/Carrousel-web-Tournesol-scaled.jpg', 'Groupe Tournesol, tourner le dos à la solitude. Tournesol est un groupe de bénévoles, piloté par le Phare, service du CCAS de Villefontaine. Chaque bénévole rend visite à une ou plusieurs personnes âgées isolées, directement à leur domicile. Bénéficier du service ou devenir bénévole ? Contactez-nous au 04 74 96 58 61 ou à phare@mairie-villefontaine.fr.'),
            ]),
            volet('Court métrage', 'Anciennement en partenariat avec le lycée Léonard de Vinci (BTS Audiovisuel) et le Phare. Les personnes âgées souhaitant participer à cette action, étaient acteurs d’un court métrage qui était présenté par les étudiants lors de leur examen final pour l’obtention de leur diplôme. Par la suite, une représentation publique est organisée, et chaque acteur se voit offrir le DVD du film en souvenir.'),
            # Sur la page d'origine : un titre « Cliquez sur l'icône Youtube pour ouvrir "la chaîne des papis" » et une icône. Un lien en clair le remplace.
            b_boutons([('Ouvrir « la chaîne des papis » sur YouTube', 'https://youtube.com/playlist?list=PLNhTXKCWWd6P-TPrPm5GM3vLYjvnIffyw')]),

            b_titre('L’animation au Phare : à chacun son activité', 3),
            volet('Cinéma', 'À partir d’un film proposé par le cinéma Le Fellini de Villefontaine, les Villards de plus de 60 ans bénéficient d’un tarif préférentiel pour une séance de cinéma une fois par mois. Un coupon de réduction est à retirer à l’accueil du Phare.'),

            b_titre('Activités ponctuelles', 3),
            volet('Sorties à la journée',
                  'Destinations variées : pêche, restaurant, spectacle, visites,…',
                  'Les activités présentées peuvent nécessiter une participation financière et elles sont soumises à inscription préalable et en fonction des places disponibles auprès de l’accueil du Phare.',
                  'Un programme trimestriel des activités et des informations sur les dates d’inscriptions sont disponibles à l’accueil du Phare.'),
            volet('Les clubs',
                  '3 clubs, accueillis dans des locaux municipaux (Phare, salle des Roches) interviennent sur la commune, proposant des activités différentes : Le Printemps Villard, Culture et Loisirs et La Retraite Sportive.',
                  'N’hésitez pas à les contacter pour connaitre les actions réalisées.'),

            b_titre('L’évènementiel dédié à la personne âgée', 3),
            volet('Le Banquet des Ainés', 'En janvier, la Ville organise un repas festif, suivi d’un après-midi dansant. Prochaine édition le 14 janvier 2027 !'),
            volet('Le ballotin de chocolat', 'En fin d’année, la municipalité offre aux personnes âgées un présent, qui est à retirer au Phare.'),
            volet('La Semaine Bleue : du 5 au 8 octobre 2026', 'À l’automne, une semaine est dédiée à la personne âgée : des actions, des activités sont organisées à cette occasion, ouvertes à tous. Plus d’infos en page d’accueil du site web, rubrique actualités. Prochaine édition du 5 au 8 octobre 2026.'),
            volet('Le séjour estival du Phare', 'Un séjour estival d’une semaine est organisé chaque année et encadré par des agents du Phare.'),
        ],
        icone='', image=DOCS + '2026/07/entree-du-Phare-web.jpg',
    )
    # Colonne latérale : les coordonnées du Phare (adresse de la carte d'origine ; téléphone et courriel de l'affiche Tournesol du carrousel), à la place de celles de l'hôtel de ville.
    p['contact'] = {'titre': 'Le Phare', 'adresse': '39 rue Jean-Paul Sartre\n38090 Villefontaine', 'tel': '04 74 96 58 61', 'courriel': 'phare@mairie-villefontaine.fr', 'lien': '', 'horaires': ''}
    return p


# ---------------------------------------------------------------------------
# 8. Pages converties automatiquement, remises au contenu de la page du site actuel (contrôle du 30/11/2026)
# ---------------------------------------------------------------------------
# Contrôle demandé par Ju : chaque page comparée à sa page d'origine sur villefontaine.fr. Le texte courant était bon,
# mais la conversion automatique perdait partout les mêmes éléments : le texte d'introduction placé sous le titre, les
# photos du carrousel (une seule gardée, en bandeau), les cartes Google Maps (retirées sans adresse à la place) et les
# encarts de contact, sortis du texte vers la colonne latérale. Ces retouches les remettent.
# RÈGLES DE JU (30/11) :
# - ne JAMAIS reprendre les blocs « À voir aussi » du site actuel ;
# - d'après ses retouches à la main sur Info Jeunes et Le Phare : pas de galerie avec les photos du carrousel (il les a
#   retirées), la phrase du bandeau reste courte, et le texte d'introduction de la page d'origine devient le premier
#   paragraphe du contenu. Les photos restent décrites ici (textes alternatifs rédigés) : passer PHOTOS_DU_CARROUSEL
#   à True suffit à les remettre.
# - l'image mise en avant (bandeau) est la 1re photo du carrousel de la page d'origine. La conversion automatique
#   prenait la vignette de l'ancienne page, souvent une autre photo.
# Fonctionnement : chaque retouche repart du contenu converti d'origine, gardé dans bases.json (sinon une deuxième
# exécution ajouterait tout en double). Si une page est reconvertie depuis l'export, supprimer sa clé de bases.json.
import re as _re
import os as _os
import copy as _copy
import html as _html
from urllib.parse import quote as _quote


PHOTOS_DU_CARROUSEL = False


def b_photo(url, alt, legende=''):
    b = b_image(url, alt)
    if legende:
        b = b.replace('</figure>', f'<figcaption class="wp-element-caption">{esc(legende)}</figcaption></figure>')
    return b


def b_photos(images):
    """images : liste de (adresse, texte alternatif[, légende]). Une image seule, ou une galerie."""
    if len(images) == 1:
        return b_photo(*images[0])
    dedans = '\n\n'.join(b_photo(*i) for i in images)
    return ('<!-- wp:gallery {"linkTo":"none"} -->\n<figure class="wp-block-gallery has-nested-images columns-default is-cropped">'
            + dedans + '</figure>\n<!-- /wp:gallery -->')


def photos(images):
    return b_photos(images) if PHOTOS_DU_CARROUSEL else ''


def lien_carte(adresse):
    """La carte Google Maps intégrée n'est pas reprise (service tiers chargé sans consentement) : lien vers OpenStreetMap."""
    return f'<a href="https://www.openstreetmap.org/search?query={_quote(adresse)}">Voir sur une carte</a>'


def lien_point(lat, lon):
    return f'<a href="https://www.openstreetmap.org/?mlat={lat}&amp;mlon={lon}#map=17/{lat}/{lon}">Voir sur une carte</a>'


def _norme(t):
    t = _html.unescape(_re.sub(r'<[^>]+>', '', t)).replace('’', "'").lower()
    return _re.sub(r'\s+', ' ', t).strip()


_TITRE = _re.compile(r'<!-- wp:heading(?: \{[^}]*\})? -->\n<h(\d) class="wp-block-heading">(.*?)</h\1>\n<!-- /wp:heading -->', _re.S)


def _titre(c, texte):
    if texte.endswith('…'):  # « début du titre… » : le titre commence par ce texte
        trouves = [m for m in _TITRE.finditer(c) if _norme(m.group(2)).startswith(_norme(texte[:-1]))]
    else:
        trouves = [m for m in _TITRE.finditer(c) if _norme(m.group(2)) == _norme(texte)]
    assert len(trouves) == 1, ('titre introuvable ou en double', texte, len(trouves))
    return trouves[0]


def avant_titre(c, texte, *blocs):
    blocs = [b for b in blocs if b]
    if not blocs:
        return c
    m = _titre(c, texte)
    return c[:m.start()] + '\n\n'.join(blocs) + '\n\n' + c[m.start():]


def apres_titre(c, texte, *blocs):
    blocs = [b for b in blocs if b]
    if not blocs:
        return c
    m = _titre(c, texte)
    return c[:m.end()] + '\n\n' + '\n\n'.join(blocs) + c[m.end():]


def titre_devient(c, texte, bloc):
    m = _titre(c, texte)
    return c[:m.start()] + bloc + c[m.end():]


def apres_bloc(c, fragment, fin, *blocs):
    """Insère après le bloc qui contient `fragment` (fin : commentaire de fermeture de ce bloc)."""
    assert c.count(fragment) == 1, ('fragment introuvable ou en double', fragment, c.count(fragment))
    i = c.index(fin, c.index(fragment)) + len(fin)
    return c[:i] + '\n\n' + '\n\n'.join(blocs) + c[i:]


def remplace(c, ancien, nouveau):
    assert c.count(ancien) == 1, ('texte introuvable ou en double', ancien[:60], c.count(ancien))
    return c.replace(ancien, nouveau)


def en_tete(c, *blocs):
    blocs = [b for b in blocs if b]
    if not blocs:
        return c
    return '\n\n'.join(blocs) + '\n\n' + c


def en_fin(c, *blocs):
    blocs = [b for b in blocs if b]
    if not blocs:
        return c
    return c + '\n\n' + '\n\n'.join(blocs)


def titres_documents(c):
    """« Cliquez ici pour ouvrir… » avait été tronqué en « pour ouvrir… » : la phrase reprend sa majuscule."""
    return _re.sub(r'"titre":"pour (\w)', lambda m: '"titre":"' + m.group(1).upper(), c)


def credit_bandeau(c, credit):
    """La photo du bandeau n'a pas de légende : son crédit, affiché sur le site actuel, est rappelé en fin de page."""
    if not PHOTOS_DU_CARROUSEL:
        return c
    return en_fin(c, b_paragraphe(f'<em>Photo du haut de page : {esc(credit)}</em>'))


CONTACT_VIDE = {}


def contact_lateral(titre, tel='', courriel=''):
    return {'titre': titre, 'adresse': '', 'tel': tel, 'courriel': courriel, 'lien': '', 'horaires': ''}


def r_mobilites_douces(p):
    p['_intro_sous'] = 'Les mobilités douces'
    p['_intro'] = 'Villefontaine possède un réseau très étendu de chemins piétons et cyclables. Le cadre de vie nature de la ville rend d’ailleurs ces déplacements particulièrement agréables.'
    c = p['contenu']
    c = apres_titre(c, 'Le plan vélo', photos([(DOCS + '2022/03/slider-plan-velo.png', 'Un enfant casqué à vélo sur un chemin, dans un parc.', '© Benoît Gillardeau')]))
    p['contenu'] = c


def r_covoiturage(p):
    p['_intro'] = 'Avez-vous pensé au covoiturage pour vos déplacements à Villefontaine et dans sa région ? Deux plateformes de covoiturage local ont vu le jour récemment.'
    c = p['contenu']
    c = remplace(c, '<p>La borne de Villefontaine se trouve ici :</p>',
                 '<p>La borne de Villefontaine se trouve ici : avenue Steve Biko, 38090 Villefontaine. ' + lien_carte('Avenue Steve Biko, 38090 Villefontaine') + '</p>')
    # Les deux parkings relais étaient suivis chacun d'une carte : les deux listes d'un seul élément n'en font plus qu'une.
    i = c.index('<!-- wp:list -->', c.index('Les parking relais de Villefontaine'))
    c = c[:i] + b_liste(['<strong>RD 36, La Prairie :</strong> ' + lien_point(45.605288, 5.163859),
                         '<strong>Avenue S Biko, Rond-point de Salzano :</strong> ' + lien_point(45.624387, 5.161922)])
    p['contenu'] = c


def r_transports(p):
    p['_intro_sous'] = 'Les transports en commun'
    p['_intro'] = 'Plusieurs solutions de transport en commun s’offrent aux Villards et à toute personne souhaitant se déplacer : réseaux de bus urbains et interurbains, gare routière et ferroviaire, parking relais…'
    c = p['contenu']
    # La section « Contacts » ajoutée par la conversion alignait 4 numéros sans nom : chaque contact retrouve sa place.
    c = c[:_titre(c, 'Contacts').start()].rstrip('\n')
    c = apres_titre(c, 'Les transports en commun', photos([
        (DOCS + '2020/11/slider-ruban-ligne-A-2020-RET.jpg', 'Un bus du réseau Ruban sur une voie réservée.', '© Mairie de Villefontaine'),
        (DOCS + '2020/11/slider-gare-routiere-centre-ville-2020.jpg', 'La gare routière du centre-ville de Villefontaine.', '© Mairie de Villefontaine')]))
    # Ruban : contact avant le volet TixiPass, comme sur la page d'origine.
    i = c.index('<!-- wp:details -->', _titre(c, 'Ruban').end())
    c = c[:i] + b_contact('Ruban', tel='04 74 94 62 03', lien='http://www.rubantransport.com', lienTexte='www.rubantransport.com') + '\n\n' + c[i:]
    # Les documents de Transisère avaient été rangés sous Ruban.
    docs = _re.findall(r'<!-- wp:vf/documents \{.*?\} /-->', c)
    transisere = next(d for d in docs if 'Carte des points de vente' in d)
    c = c.replace('\n\n' + transisere, '')
    c = avant_titre(c, 'Itinisère', b_contact('Transisère', tel='08 20 08 38 38', lien='http://www.transisere.fr', lienTexte='www.transisere.fr'), transisere)
    c = avant_titre(c, 'Ouibus', b_contact('Itinisère', lien='http://www.itinisere.fr', lienTexte='www.itinisere.fr'))
    c = avant_titre(c, 'La gare routière du centre-ville', b_contact('Wimoov', tel='04 79 85 95 22', courriel='contact-ara@wimoov.org'))
    c = avant_titre(c, 'La gare ferroviaire de La Verpillière', b_contact('Gare routière du centre-ville', tel='04 74 96 48 07'))
    c = apres_bloc(c, 'Située avenue de la gare', '<!-- /wp:paragraph -->', b_contact('Gare ferroviaire de La Verpillière', tel='36 35', lien='http://www.ter-sncf.com', lienTexte='www.ter-sncf.com'))
    c = apres_titre(c, 'Venir à Villefontaine',
                    b_paragraphe('Villefontaine est idéalement situé, à 30 km de Lyon, 20 minutes de l’aéroport Saint Exupéry et dispose d’une sortie autoroutière. Découvrez comment accéder à notre ville.'),
                    photos([(DOCS + '2019/04/Acce%CC%80sVillefontaine.jpg', 'Une avenue de Villefontaine bordée de pelouses et d’arbres.', 'Copyright Pierre Grasset')]))
    c = titres_documents(c)
    p['contenu'] = credit_bandeau(c, '© Benoît Gillardeau')
    p['contact'] = CONTACT_VIDE


def r_stationnement(p):
    p['image'] = DOCS + '2026/08/Parking-site-web-stationnement.jpg'  # 1re photo du carrousel de la page d'origine
    p['_intro'] = 'Plusieurs parkings sont disponibles à travers la ville ainsi qu’un parc relais. 74 places de stationnement sont réservées pour les personnes à mobilité réduite.'
    p['contenu'] = titres_documents(p['contenu'])


def r_ccas(p):
    p['image'] = DOCS + '2019/05/CCAS_1.jpg'  # 1re photo du carrousel de la page d'origine
    p['_intro'] = 'Le Centre Communal d’Action Sociale (C.C.A.S.) est un établissement public administratif communal géré par un conseil d’administration. Distinct de la mairie, il est chargé de conduire la politique d’action sociale sur la commune.'
    c = p['contenu']
    c = en_tete(c, photos([
        (DOCS + '2019/05/CCAS_1.jpg', 'Le bâtiment qui accueille le CCAS.', '© Benoît Gillardeau'),
        (DOCS + '2020/11/slider-distribution-masques-PHARE-mai-2020.jpg', 'Une agente masquée remet des masques à un couple de seniors, en mai 2020.', '© Mairie de Villefontaine'),
        (DOCS + '2020/11/slider-CEI-3.jpg', 'Des agents du Chantier Environnement Insertion, en gilet jaune, chargent du matériel.', '© Mairie de Villefontaine'),
        (DOCS + '2020/11/slider-CEI-8.jpg', 'Un véhicule utilitaire et des débroussailleuses du Chantier Environnement Insertion.', '© Mairie de Villefontaine'),
        (DOCS + '2020/11/slider-jardin-collectif-vaugelas-3.jpg', 'Les parcelles du jardin collectif de Vaugelas.', '© Benoît Gillardeau')]))
    # Une phrase entière était balisée comme un titre (elle l'est aussi sur la page d'origine) : c'est un paragraphe.
    phrase = 'Dans le cadre de l’action sociale développée par le C.C.A.S, il existe 2 types d’aides : l’aide sociale légale et l’aide sociale facultative toutes deux soumises à conditions. Dans les deux cas, des professionnels vous aideront à instruire les dossiers.'
    c = titre_devient(c, phrase, b_paragraphe(phrase))
    for t in ('L’aide sociale légale', 'L’aide sociale facultative'):
        c = titre_devient(c, t, b_titre(t, 3))
    c = en_fin(c, b_contact('Contactez le C.C.A.S de Villefontaine', adresse='56 rue du Midi\n38090 Villefontaine', tel='04 74 96 70 35',
                            courriel='ccas.accueil@mairie-villefontaine.fr', horaires='Ouvert au public du mardi au vendredi de 9h à 12h30 et de 13h30 à 17h.'))
    p['contenu'] = credit_bandeau(c, '© Benoît Gillardeau')
    p['contact'] = contact_lateral('Contactez le C.C.A.S de Villefontaine', '04 74 96 70 35', 'ccas.accueil@mairie-villefontaine.fr')


def r_maison_pouvoir_achat(p):
    # La conversion n'avait gardé qu'un pavé sans titre : le texte de la page d'origine est remis.
    p['contenu'] = '\n\n'.join([
        b_paragraphe('Les élus de la commune se sont engagés à agir localement sur le pouvoir d’achat des villards avec la création de la Maison du pouvoir d’achat qui a pour vocation de permettre aux habitants de réaliser des économies sur des services et/ou biens grâce à des offres d’achats groupés et/ou mutualisés.'),
        b_paragraphe('La première offre proposée dans le cadre de la Maison du pouvoir d’achat est la complémentaire santé des Villards.'),
        b_boutons([('En savoir plus sur la complémentaire santé des Villards', '/vie-quotidienne/sante-solidarite/complementaire-sante/')]),
    ])


def r_complementaire_sante(p):
    p['image'] = DOCS + '2026/03/carousel-1140x450px-02260323.webp'  # 1re photo du carrousel de la page d'origine
    c = p['contenu']
    c = en_tete(c, photos([(DOCS + '2026/03/carousel-1140x450px-02260323.webp', 'La complémentaire santé des Villards. Découvrez la formule adaptée à vos besoins !')]))
    # Le titre « Téléchargez le dépliant » était un lien sur la page d'origine : le document avait disparu.
    c = titre_devient(c, 'Téléchargez le dépliant complémentaire santé',
                      b_contact('Contactez un conseiller par téléphone', tel='05 64 10 00 48', horaires='Du lundi au vendredi, de 9h à 18h',
                                lien='http://www.associationactiom.org', lienTexte='www.associationactiom.org')
                      + '\n\n' + b_documents([('Téléchargez le dépliant complémentaire santé', DOCS + '2026/03/depliant-sante-2026.pdf')]))
    p['contenu'] = c
    p['contact'] = contact_lateral('Contactez un conseiller par téléphone', '05 64 10 00 48')


def r_indicateurs(p):
    p['extrait'] = 'Des expertises sont faites régulièrement pour vérifier la qualité sanitaire de l’eau du robinet et de l’air sur la commune de Villefontaine.'


def r_recrutement(p):
    # Candidature spontanée : le formulaire du site actuel (avec CV en pièce jointe) est repris par le modèle
    # « candidature » du bloc Formulaire de contact (Socle 1.5.21, décision de Ju du 30/11). Le bloc porte son propre
    # titre : le titre et la phrase orpheline laissés par la conversion sont retirés.
    c = p['contenu']
    i = _titre(c, 'Candidature spontanée').start()
    formulaire = {'titre': 'Candidature spontanée', 'modele': 'candidature',
                  'intro': 'Les candidatures spontanées (CV et lettre de motivation) sont à adresser à l’attention de Monsieur le Maire. Nous répondons à toutes les candidatures reçues.',
                  # Adresse fictive en attendant celle du service des ressources humaines (à saisir dans le bloc).
                  'destinataires': [{'libelle': 'Ressources humaines', 'courriel': 'recrutement@example.org'}]}
    c = c[:i].rstrip('\n') + '\n\n<!-- wp:vf/formulaire-contact ' + j(formulaire) + ' /-->'
    # Lien de la page « Je suis en recherche d'emploi » du site actuel.
    p['contenu'] = en_fin(c, b_boutons([('Candidature à un stage ou contrat d’apprentissage', 'https://villefontaine-recrutement.simply-jobs.fr/cv/upload/vacancy/346')]))


def r_structures_emploi(p):
    p['image'] = DOCS + '2019/04/Benoit-Gillardeau-BIJ.jpg'  # 1re photo du carrousel de la page d'origine
    p['contenu'] = en_tete(p['contenu'],
                           photos([(DOCS + '2019/04/Benoit-Gillardeau-BIJ.jpg', 'L’accueil d’Info Jeunes et ses présentoirs de documentation.', 'Le BIJ - Copyright Benoît Gillardeau')]),
                           b_paragraphe('La commune de Villefontaine œuvre pour l’emploi au travers de différentes structures et actions en partenariat avec France Travail. À Villefontaine, différentes structures accompagnent les habitants vers l’emploi :'))


def r_chantier_insertion(p):
    p['image'] = DOCS + '2020/11/slider-CEI-3.jpg'  # 1re photo du carrousel de la page d'origine
    p['_intro'] = 'Piloté par le CCAS, le Chantier Environnement Insertion est une action d’insertion, proposée et soutenue par la Mairie de Villefontaine.'
    m = '© Mairie de Villefontaine'
    c = en_tete(p['contenu'], photos([
        (DOCS + '2020/11/slider-CEI-3.jpg', 'Des agents du chantier, en gilet jaune, chargent du matériel.', m),
        (DOCS + '2020/11/slider-CEI-6.jpg', 'Un agent de dos, en gilet « Chantier Environnement Insertion », sur un parking.', m),
        (DOCS + '2020/11/slider-CEI-2.jpg', 'Un agent en gilet « Chantier Environnement Insertion » dans l’atelier.', m),
        (DOCS + '2020/11/slider-CEI-4.jpg', 'Des agents chargent un véhicule de service.', m),
        (DOCS + '2020/11/slider-CEI-7.jpg', 'Quatre agents masqués, en gilet jaune, devant des sacs de déchets verts.', m),
        (DOCS + '2020/11/slider-CEI-5.jpg', 'Débroussaillage d’un talus.', m),
        (DOCS + '2020/11/slider-CEI-8.jpg', 'Un véhicule utilitaire et des débroussailleuses du chantier.', m),
        (DOCS + '2020/11/slider-CEI-1.jpg', 'Deux agents en gilet jaune près d’un camion-benne.', m),
        (DOCS + '2019/04/Chantier1.jpg', 'Des agents nettoient un escalier extérieur.', 'Entretien des espaces publics dans le cadre des Chantiers Environnement Insertion de Villefontaine')]))
    c = en_fin(c, b_contact('Contactez le Chantier Environnement Insertion (CEI)', adresse='11, avenue Benoît Frachon', tel='04 74 96 50 78',
                            horaires='Lundi, mardi : 8h/12h et 12h45/16h15\nMercredi : 8h/13h\nJeudi ou vendredi : 8h/12h et 12h45/15h51'))
    p['contenu'] = c
    p['contact'] = contact_lateral('Contactez le Chantier Environnement Insertion (CEI)', '04 74 96 50 78')


def r_s_implanter(p):
    p['image'] = DOCS + '2019/12/Les-girandieres-villefontaine.jpg'  # 1re photo du carrousel de la page d'origine
    p['_intro_sous'] = 'S’implanter à Villefontaine'
    p['_intro'] = 'Villefontaine, résolument attractive : accueille les porteurs de projets (artisans, commerçants, entreprises, professions libérales…). Et si vous ouvriez votre point de vente à Villefontaine ?'
    c = p['contenu']
    c = apres_titre(c, 'S’implanter à Villefontaine', photos([
        (DOCS + '2019/12/Les-girandieres-villefontaine.jpg', 'La résidence Les Girandières, immeuble récent aux balcons orangés.'),
        (DOCS + '2019/12/les-demeures-des-fontaines.jpg', 'La résidence Les Demeures des Fontaines.')]))
    c = apres_titre(c, 'Le Patio, espace de coworking',
                    b_paragraphe('La volonté de créer un espace de coworking sur la commune de Villefontaine a été initiée en 2016 par le maire de Villefontaine Patrick Nicole-Williams : elle se concrétise avec l’ouverture du Patio par le Groupe OSEZ. C’est aujourd’hui un équipement central, vecteur de flux qui se trouve au cœur du centre-ville : un véritable moteur pour l’attractivité économique de la ville.'),
                    photos([
                        (DOCS + '2025/04/Patio-ext-web-2025.jpg', 'Le bâtiment du Patio, sur la place du centre-ville.'),
                        (DOCS + '2021/06/tiers-lieu-et-coworking-eclaire-e1743602355864.jpg', 'La façade du Patio, en bois et panneaux colorés.'),
                        (DOCS + '2025/04/Le-Patio-0041-e1743602559120.jpg', 'Des coworkers installés dans un espace de travail du Patio.'),
                        (DOCS + '2025/04/Le-Patio-web2025-e1743602482632.jpg', 'Une réunion dans une salle du Patio.')]))
    c = apres_bloc(c, 'Le Patio propose', '<!-- /wp:paragraph -->',
                   b_contact('Des visites sont proposées aux coworkers sur RDV', adresse='1 place de la République\n38090 Villefontaine', tel='07 57 00 33 83', courriel='lepatio@groupe-osez.fr'))
    p['contenu'] = c
    p['contact'] = CONTACT_VIDE  # l'encart latéral affichait le contact du Patio pour toute la page


def r_zones_activite(p):
    p['_intro'] = 'Villefontaine est au cœur d’un tissu économique important réparti en plusieurs zones d’activités. Ces dernières sont gérées par la CAPI qui détient la compétence du développement économique.'
    citation = '« Idéalement située et conjuguant emplacement stratégique et cadre de vie, Villefontaine est un territoire d’avenir pour les chefs d’entreprise qui savent se saisir des opportunités »'
    p['contenu'] = en_fin(p['contenu'], '<!-- wp:quote -->\n<blockquote class="wp-block-quote">' + b_paragraphe(citation) + '</blockquote>\n<!-- /wp:quote -->')


def r_commerce_proximite(p):
    p['image'] = DOCS + '2025/01/20250115_094141-scaled.jpg'  # 1re photo du carrousel de la page d'origine
    c = p['contenu']
    c = apres_titre(c, 'Les marchés',
                    b_paragraphe('Le mercredi matin au centre-ville et le samedi matin aux Roches, profitez des marchés villards !'),
                    photos([
                        (DOCS + '2025/01/20250115_094141-scaled.jpg', 'Un étal de fruits et légumes sur le marché.'),
                        (DOCS + '2025/01/20250115_094235-scaled.jpg', 'Un étal de légumes sous un barnum rouge.'),
                        (DOCS + '2025/01/20250115_094639-scaled.jpg', 'Un stand de vêtements sur le marché.'),
                        (DOCS + '2025/01/Boucherie-scaled.jpg', 'La vitrine réfrigérée d’un camion de boucherie.')]))
    c = avant_titre(c, 'Le marché des Roches, samedi matin – rue du Midi',
                    b_paragraphe('Place de la République, 38090 Villefontaine. ' + lien_carte('Place de la République, 38090 Villefontaine')))
    c = avant_titre(c, 'Règlement des marchés de Villefontaine',
                    b_paragraphe('Rue du Midi, 38090 Villefontaine. ' + lien_carte('Rue du Midi, 38090 Villefontaine')))
    p['contenu'] = titres_documents(c)


def r_the_village(p):
    p['image'] = DOCS + '2019/05/THEVILLAGE_1.jpg'  # 1re photo du carrousel de la page d'origine
    p['_intro'] = 'Situé entre la sortie d’autoroute et le cœur de Villefontaine, « The Village – French Outlet* » c’est plus de 110 enseignes de luxe, premium luxe et sport, ainsi que des restaurants qui accueillent des visiteurs de l’Isère, de la région et des touristes du monde entier !'
    p['contenu'] = en_tete(p['contenu'], photos([(DOCS + '2019/05/THEVILLAGE_1.jpg', 'Vue aérienne de The Village : des boutiques aux toits végétalisés autour d’un plan d’eau.')]))



# --- Lot 2 : Cadre de vie, Sortir et bouger (30/11) ---
def sans_section_contacts(c):
    """Retire la section « Contacts » ajoutée en fin de page par la conversion ; renvoie le contenu et ses cartes (attributs)."""
    m = _titre(c, 'Contacts')
    cartes = [json.loads(x) for x in _re.findall(r'<!-- wp:vf/contact-carte (\{.*?\}) /-->', c[m.end():])]
    return c[:m.start()].rstrip('\n'), cartes


def carte(d, **plus):
    d = dict(d, **plus)
    return f'<!-- wp:vf/contact-carte {j(d)} /-->'


def adresse_carte(adresse):
    return b_paragraphe(esc(adresse) + '. ' + lien_carte(adresse))


def r_police_gendarmerie(p):
    c, cartes = sans_section_contacts(p['contenu'])
    c = apres_titre(c, 'La police municipale', b_paragraphe('Placée sous l’autorité du Maire, la police municipale assure, en étroite collaboration avec la Gendarmerie, des missions de prévention et de surveillance du bon ordre, de la tranquillité, de la sécurité, de la salubrité publique conformément à l’article L.2212-2 du Code général des collectivités Territoriales. Elle assure également une relation de proximité avec la population. Les agents se concentrent sur des missions quotidiennes de terrain et assurent des patrouilles pédestres selon la volonté du maire Patrick Nicole-Williams.'))
    c = avant_titre(c, 'Opération tranquillité vacances', b_contact('Horaires d’accueil de la Police municipale de Villefontaine', tel='04 74 96 66 15',
                    texte='Les personnes sont accueillies au poste de police dans le respect de la confidentialité.',
                    horaires='Accueil du public du lundi au jeudi : 9h à 12h - 13h à 16h, vendredi de 9h à 12h.\nAccueil téléphonique de 7h45 à 22h du lundi au vendredi et de 7h30 à 14h30 le samedi.'))
    c = apres_titre(c, 'La gendarmerie', b_paragraphe('Placée sous l’autorité du ministère de l’Intérieur, la Gendarmerie nationale est une institution militaire garante de la sécurité, de la paix des concitoyens et de la protection de leurs biens.'))
    assert len(cartes) == 2
    c = avant_titre(c, 'Une coordination sociale du C.C.A.S en gendarmerie', carte(cartes[0], adresse='6 rue Montgolfier\n38090 Villefontaine'))
    c = avant_titre(c, 'Application "Ma sécurité"', carte(cartes[1], adresse='7 rue Montgolfier\n38090 Villefontaine'))
    p['contenu'] = c
    p['contact'] = contact_lateral('Police municipale de Villefontaine', '04 74 96 66 15')


def r_ville_vigilante(p):
    p['image'] = DOCS + '2019/10/voisins-vigilants-e1787228942469.jpg'
    p['_intro'] = 'Villefontaine met en œuvre de nombreux dispositifs en collaboration avec les différents acteurs du territoire pour assurer la sécurité et la tranquillité publique dans la commune.'


def r_maison_justice(p):
    p['_intro'] = 'Outre une présence judiciaire de proximité (avec la présence du Délégué du Procureur et du SPIP Service pénitentiaire d’insertion et de probation), la MJD offre différents services afin de mieux répondre aux demandes des usagers.'
    p['contenu'] = en_fin(p['contenu'], b_contact('Contactez la maison de la Justice et du Droit', tel='04 74 96 94 67', courriel='mjd@mairie-villefontaine.fr', horaires='Du lundi au vendredi de 8h30 à 12h et de 13h à 17h'))
    p['contact'] = contact_lateral('Contactez la maison de la Justice et du Droit', '04 74 96 94 67', 'mjd@mairie-villefontaine.fr')
    c = p['contenu']
    i = _titre(c, 'Horaires de permanence').end()
    c = c[:i] + _TITRE.sub(lambda m: b_paragraphe(m.group(2).replace('rendez-vous :MJD', 'rendez-vous : MJD')), c[i:])
    p['contenu'] = c


def r_risques_majeurs(p):
    p['image'] = DOCS + '2023/09/DICRIM-2023_VOD_V03-1.jpg'
    p['_intro'] = 'La commune de Villefontaine est exposée à des risques naturels et technologiques majeurs du fait de sa situation géographique et des activités économiques implantées sur le territoire. Il est nécessaire de les identifier le plus précisément possible et de connaître le comportement à adopter afin d’y faire face.'


def r_s_installer(p):
    p['_intro'] = 'Vous venez d’arriver à Villefontaine ou vous envisagez de le faire ? Voici quelques informations utiles.'
    p['contenu'] = en_fin(p['contenu'], b_contact('Demande de logement social : contactez le CCAS', tel='04 74 96 70 35'))


def r_logement_social(p):
    p['contenu'] = en_fin(p['contenu'], b_contact('Vous pouvez également prendre rendez-vous au CCAS', tel='04 74 96 70 35'))


def r_energie(p):
    p['_intro'] = 'Projet de construction ou de rénovation énergétique, choix des professionnels, priorisation des travaux, aides éligibles, etc… L’Espace Info Energie vous accompagne gratuitement à Bourgoin-Jallieu.'


def r_plu(p):
    p['image'] = DOCS + '2019/05/67-PONT-01.jpg'
    p['_intro'] = 'Le PLU – Plan Local d’Urbanisme – outil règlementaire, définit la destination générale des sols sur le territoire de Villefontaine. Il est assorti du Projet d’Aménagement et de Développement Durable (PADD) dans lequel la ville exprime ses choix pour un aménagement durable de la ville.'


def r_domaine_public(p):
    c, cartes = sans_section_contacts(p['contenu'])
    c = avant_titre(c, 'Chantier privé sur le domaine public', b_contact('Merci de vous adresser au centre technique municipal', tel='04 74 96 02 18'))
    p['contenu'] = en_fin(c, *[carte(x) for x in cartes])


def r_decheteries(p):
    p['_intro'] = 'Pour tous vos déchets exceptionnels : encombrants, végétaux, ferrailles, gravats, etc., rendez-vous aux déchèteries de Villefontaine ou Saint Quentin Fallavier en fonction de votre lieu d’habitation.'


def r_accessibilite_ville(p):
    p['_intro'] = 'Le Comité d’accessibilité, composé d’habitants volontaires, d’élus et de techniciens, mène des actions pour améliorer l’adaptation des équipements municipaux aux personnes à mobilité réduite.'
    p['contenu'] = en_fin(p['contenu'], b_contact('Contactez le comité accessibilité', courriel='accessibilite@mairie-villefontaine.fr'))


def r_coeur_de_ville(p):
    p['image'] = DOCS + '2020/12/Le-Patio-nuit.jpg'
    p['_intro'] = 'Depuis 2009, l’opération Coeur de ville modifie, par étapes, le centre-ville de Villefontaine. Ce grand projet de restructuration et rénovation urbaine transforme Villefontaine en plein coeur et dessine un centre-ville comme lieu de vie agréable et central.'


def r_renovation_urbaine(p):
    p['image'] = DOCS + '2022/05/Travaux-renovation-urbaine-villefontain-Benoit-Gillardeau.jpg'
    p['_intro'] = 'Depuis 2009, l’opération centre-ville modifie, par étapes, le coeur de Villefontaine. Ce grand projet de restructuration et rénovation urbaine transforme globalement ce quartier et dessine un centre-ville comme lieu de vie agréable et central.'


def r_campus(p):
    p['_intro'] = 'Situé au cœur de la commune de Villefontaine, le Campus de la Construction Durable est un espace de développement des innovations constructives.'


def r_patrimoine(p):
    c, cartes = sans_section_contacts(p['contenu'])
    assert len(cartes) == 2
    reserve = [m for m in _TITRE.finditer(c) if m.group(1) == '2' and _norme(m.group(2)) == 'la réserve naturelle'][0]
    c = c[:reserve.start()] + b_contact('Pour en savoir plus sur l’histoire de Villefontaine et son patrimoine, découvrez l’association Pierres & Terres',
                                        adresse='105 avenue du Vellein - cidex 737\n38090 Villefontaine', lien='https://pierres-et-terres.org/', lienTexte='pierres-et-terres.org') + '\n\n' + c[reserve.start():]
    c = avant_titre(c, 'Le rallye-photo', carte(cartes[0], lienTexte='Les balades guidées sur pierres-et-terres.org'))
    c = en_fin(c, carte(cartes[1], lienTexte='pierres-et-terres.org'))
    p['contact'] = CONTACT_VIDE
    c = apres_titre(c, 'L’histoire de la ville', b_paragraphe('En 1968, Villefontaine est un petit village de 452 habitants. Le 8 février 1968, sur décision de l’Etat, le projet de la ville nouvelle de l’Isle d’Abeau est lancé. Voulue et conçue pour être une ville à la campagne, Villefontaine est devenue « ville nature ».'))
    c = apres_titre(c, 'Les sites remarquables', b_paragraphe('Villefontaine possède un patrimoine architectural ancien et une architecture contemporaine, émaillée de créations artistiques actuelles. Le Village Terre est un site incontournable de la ville, classé parmi les 45 trésors du développement durable de la Région.'))
    c = apres_titre(c, 'Visiter la ville autrement', b_paragraphe('« Pierres &amp; Terres » est une association villarde qui s’intéresse à l’Histoire de la ville. Plusieurs fois par an, elle organise des « balades villardes » sous forme de visites guidées de Villefontaine.'))
    if 'Histoire-de-Villefontaine-en-BD' not in c:  # le lien vers la BD avait disparu
        c = apres_titre(c, 'L’histoire de Villefontaine en BD', b_documents([('L’histoire de Villefontaine en BD', DOCS + '2019/04/Histoire-de-Villefontaine-en-BD-2.pdf')]))
    p['contenu'] = c


def r_nuisibles(p):
    p['image'] = DOCS + '2024/07/20231206_ARS22_MOUSTIQUE-TIGRE_AP_1-4-PAGEA4_V3-ok.png'
    # La conversion avait transformé des liens en titres (et perdu leur adresse) : ils redeviennent des liens.
    c = p['contenu']
    c = titre_devient(c, 'Cliquez ici pour télécharger le flyer…', b_documents([('Télécharger le flyer « Comment participer à la lutte contre l’ambroisie »', DOCS + '2020/07/Flyer_AmbroisieV4.pdf')]))
    c = titre_devient(c, 'Cliquez ici pour connaitre les éléments d\'identification…', b_boutons([
        ('Connaitre les éléments d’identification des frelons asiatiques', 'https://www.frelonsasiatiques.fr/identification-frelon-asiatique.html'),
        ('Signaler un nid', 'https://www.frelonsasiatiques.fr/signaler-frelon-asiatique-auvergne-rhone-alpes.html')]))
    c = titre_devient(c, 'Cliquez ici pour signaler un nid', '')
    c = titre_devient(c, 'Plateforme dédiée pour le signalement…', b_paragraphe('Plateforme dédiée pour le signalement gérée par le GDS : <a href="https://www.frelonsasiatiques.fr">www.frelonsasiatiques.fr</a>'))
    c = titre_devient(c, 'Coordonnées en cas de non connexion…', b_paragraphe('Coordonnées en cas de non connexion à internet : GDS Isère : 145 Espace Trois Fontaines - 38140 Rives. Tel : 09 74 50 85 85 - Mail : gds38@reseaugds.com'))
    c = titre_devient(c, 'Plus d\'informations sur le moustique tigre…', '')  # renvoyait vers une page du site actuel qui n'existe pas sur le nouveau site
    c = titre_devient(c, 'Pour signaler la présence du moustique tigre…', b_paragraphe('Pour signaler la présence du moustique tigre : <a href="https://signalement-moustique.anses.fr/signalement_albopictus/">signalement moustique</a>'))
    p['contenu'] = _re.sub(r'\n{3,}', '\n\n', c)


def r_mediatheque(p):
    p['_intro'] = 'Villefontaine compte deux bibliothèques communales et une médiathèque gérée par la CAPI. Ces lieux vous proposent, en plus des ressources à emprunter, des animations toute l’année : ateliers écriture…'
    c, cartes = sans_section_contacts(p['contenu'])
    c = apres_titre(c, 'Bibliothèque communale des Fougères', adresse_carte('15 chaussée des Saules, 38090 Villefontaine'))
    c = apres_titre(c, 'Bibliothèque communale des Roches', adresse_carte('Place Nelson Mandela, 38090 Villefontaine'))
    c = avant_titre(c, 'Les boîtes à échange de livres', b_contact('Contactez les bibliothèques communales de Villefontaine', tel='07 61 80 69 30', courriel='bibliotheques@mairie-villefontaine.fr'))
    c = avant_titre(c, 'Ville en poésie', *[carte(x, adresse='Centre Simone Signoret\n38090 Villefontaine') for x in cartes])
    p['contenu'] = c


def r_theatre_cinema(p):
    c = p['contenu']
    c = apres_titre(c, 'Le Vellein, scènes de la CAPI', b_paragraphe('Théatre, danse, concert, humour… Le Vellein, Scènes de la CAPI propose une programmation pluridisciplinaire, tous publics, ainsi qu’une programmation spécifique jeune public. Le Vellein produit également un temps fort important à l’échelle du territoire, La Biennale de Cirque de la CAPI. Découvrez cet espace culturel et sa programmation.'))
    if 'levellein.capi-agglo.fr/"' not in c and "levellein.capi-agglo.fr'" not in c and 'href="https://levellein.capi-agglo.fr"' not in c:
        c = avant_titre(c, 'Le cinéma', b_boutons([('Accéder au site internet du Vellein', 'https://levellein.capi-agglo.fr/')]))
    c = apres_titre(c, 'Le cinéma', b_paragraphe('Villefontaine dispose d’un complexe cinématographique, Le Fellini, ayant une capacité de 604 sièges et d’une association de cinéma le « Huit et demi ».'))
    c = en_fin(c, b_contact('Contactez l’association « huit et demi »', courriel='huit.demi@gmail.com', lien='http://www.huitetdemi.org/old/hui_t_demi.htm', lienTexte='Site de l’association'))
    p['contenu'] = c


def r_street_art(p):
    p['image'] = DOCS + '2025/09/IMG_6120-1-scaled.webp'
    p['_intro'] = 'Depuis quelques années, des oeuvres fleurissent sur les murs de Villefontaine. Pour poursuivre cette démarche de création urbaine, l’équipe municipale s’est engagée dans la réalisation d’un parcours street-art. Avec ce parcours, la ville souhaite proposer une balade intégrant les créations déjà existantes, notamment celles réalisées par le collectif ASSPUR dans la galerie culturelle des Roches, et les fresques réalisées pour l’occasion en octobre 2022. C’est aussi l’opportunité pour la ville de faire découvrir et mettre en valeur le cadre urbain et naturel, ainsi que les nombreux cheminements piétons qui traversent la commune.'


def r_sports(p):
    c = p['contenu']
    c = apres_titre(c, 'Les équipements sportifs', b_paragraphe('Villefontaine dispose de nombreux équipements sportifs ouverts aux associations, aux écoles, aux particuliers… Une pluralité de sports est proposée pour tous. Au quotidien, le service VSC (Vie Sportive et Culturelle) veille à la gestion et à l’entretien des équipements sportifs de la ville pour offrir des conditions d’accueil et de pratique optimales à tous les usagers.'))
    c = apres_titre(c, 'Complexe multisports', adresse_carte('Espace Perredière, 38090 Villefontaine'))
    c = apres_titre(c, 'Le sport nature', b_paragraphe('Villefontaine dispose d’une piscine (CAPI) pour des moments de nage et de détente ainsi que de nombreux étangs pour les amateurs de pêche de Villefontaine.'))
    c = apres_titre(c, 'Le parcours fitness', b_paragraphe('La ville de Villefontaine s’est dotée d’un parcours sportif plein-air, une démarche collaborative lancée en 2015. Cet itinéraire relie deux quartiers Politique de la Ville par un parcours fitness composé d’agrès des nouvelles pratiques que sont le Street Work Out et le Parkour.'))
    phrase = 'Villefontaine dispose pour la baignade d’une piscine, gérée par la CAPI (Communauté d’Agglomération Porte de l’Isère).'
    c = titre_devient(c, phrase, b_paragraphe(phrase))
    if 'z-card-parcours-sportifs' not in c:
        c = en_fin(c, b_documents([('Télécharger le dépliant parcours sportif plein-air de Villefontaine', DOCS + '2021/01/z-card-parcours-sportifs-2021-web.pdf')]))
    p['contenu'] = c


def r_jardins(p):
    p['image'] = DOCS + '2020/11/slider-jardin-collectif-vaugelas-3.jpg'
    p['_intro'] = 'Il existe à Villefontaine un petit coin tranquille où les habitants se rejoignent pour jardiner ensemble… Ce jardin collectif, porté par le CCAS de Villefontaine, est situé vers l’étang de Vaugelas sur le boulevard de Villefontaine.'
    c = p['contenu']
    c = apres_titre(c, 'Contactez-nous', b_contact('Jardin collectif de Vaugelas', tel='06 25 39 29 60', horaires='Activité de jardinage ouverte à tous du lundi au vendredi de 8h30 à 12h30.'))
    c = apres_titre(c, 'Localisation', adresse_carte('Jardin collectif, impasse Vaugelas, 38090 Villefontaine'))
    p['contenu'] = c
    p['contact'] = contact_lateral('Jardin collectif de Vaugelas', '06 25 39 29 60')


def r_associations(p):
    p['image'] = DOCS + '2025/10/1.webp'
    c, cartes = sans_section_contacts(p['contenu'])
    c = apres_titre(c, 'Les associations villardes', b_paragraphe('Villefontaine propose à ses habitants de multiples activités et évènements grâce un vivier d’associations dynamiques dans divers secteurs : solidarité, culture, sports et loisirs, citoyenneté, jeunesse, ou encore environnement. Du côté des associations, le Guichet Ressource Associations est à votre disposition pour vous orienter en fonction de vos démarches. Plus d’infos ci-dessous !'))
    c = avant_titre(c, 'Demander une subvention', b_contact('Contactez le Guichet Ressource Associations', tel='06 29 99 52 46', courriel='vie_associative@mairie-villefontaine.fr'))
    c = avant_titre(c, 'Promouvoir votre événement', *[carte(x) for x in cartes])
    c = titre_devient(c, 'Un parc de panneaux d\'affichage libre…', b_paragraphe('Un parc de panneaux d’affichage libre est à votre disposition :'))
    p['contenu'] = c


RETOUCHES_LOT2 = {
    'police-gendarmerie': r_police_gendarmerie, 'ville-vigilante': r_ville_vigilante, 'maison-justice': r_maison_justice,
    'risques-majeurs': r_risques_majeurs, 's-installer': r_s_installer, 'logement-social': r_logement_social, 'energie': r_energie,
    'plu': r_plu, 'domaine-public': r_domaine_public, 'decheteries': r_decheteries, 'accessibilite-ville': r_accessibilite_ville,
    'coeur-de-ville': r_coeur_de_ville, 'renovation-urbaine': r_renovation_urbaine, 'campus': r_campus, 'patrimoine': r_patrimoine,
    'nuisibles': r_nuisibles, 'mediatheque': r_mediatheque, 'theatre-cinema': r_theatre_cinema, 'street-art': r_street_art,
    'sports': r_sports, 'jardins': r_jardins, 'associations': r_associations,
}

RETOUCHES = {
    'mobilites-douces': r_mobilites_douces, 'covoiturage': r_covoiturage, 'transports-en-commun': r_transports,
    'stationnement': r_stationnement, 'ccas': r_ccas, 'maison-pouvoir-achat': r_maison_pouvoir_achat,
    'complementaire-sante': r_complementaire_sante, 'indicateurs': r_indicateurs, 'recrutement': r_recrutement,
    'structures-emploi': r_structures_emploi, 'chantier-insertion': r_chantier_insertion, 's-implanter': r_s_implanter,
    'zones-activite': r_zones_activite, 'commerce-proximite': r_commerce_proximite, 'the-village': r_the_village,
}
RETOUCHES.update(RETOUCHES_LOT2)
_BASES = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'bases.json')


# --- Page Logement et habitat : contenu de l'ancienne page « Info ENEDIS » (03/12, demande de Ju) ---
# La page de rubrique garde ses pavés ; le contenu de https://villefontaine.fr/info-enedis/ est ajouté dessous.
# L'encadré « Coupures électriques » est celui que les agents mettent à jour quand Enedis annonce une coupure.
ENEDIS_PANNES = 'https://www.enedis.fr/panne-et-interruption'


def r_logement(p):
    # Résumé du bandeau saisi par Ju sur la préprod le 30/11 : on le garde.
    p['extrait'] = 'Agir pour préserver votre qualité de vie et préparer la ville de demain.'
    p['contenu'] = en_fin(
        p['contenu'],
        b_titre('Info Enedis'),
        b_paragraphe('Découvrez la liste des coupures d’électricité prévues par Enedis sur la commune.'),
        b_a_savoir('Coupures électriques', [b_paragraphe('Aucune coupure prévue.')]),
        b_paragraphe('Pour répondre aux besoins de sa clientèle, Enedis a prévu de réaliser sur le réseau de distribution des travaux qui entraîneront une ou plusieurs coupures d’électricité.'),
        b_paragraphe('Pour protéger au mieux vos appareils sensibles, nous vous recommandons de les débrancher avant l’heure de début de coupure indiquée, et de ne les rebrancher qu’une fois le courant rétabli.'),
        b_paragraphe('Pendant la coupure, pour suivre son évolution et connaître l’heure approximative de rétablissement du courant, vous pouvez consulter le site <a href="https://www.enedis.fr/">enedis.fr</a> ou télécharger l’application « Enedis à mes côtés ». Toutefois l’alimentation pourra être rétablie à tout moment avant la fin de la plage indiquée.'),
        b_boutons([('Pannes et interruptions électriques sur le site d’Enedis', ENEDIS_PANNES)]),
        b_a_savoir('Consignes Enedis', [b_paragraphe('Le personnel d’Enedis et ses prestataires travaillent sur le réseau électrique afin d’assurer la qualité et la continuité du service public de la distribution d’électricité. Pour que ces travaux puissent être réalisés en toute sécurité, nous vous rappelons que si vous deviez utiliser un moyen de réalimentation (groupe électrogène, alternateur sur tracteur…), il est obligatoire d’ouvrir votre disjoncteur général Enedis (le positionner sur 0).')]),
        b_contact('Enedis L’Isle-d’Abeau', tel='0 970 831 970', lien='https://www.enedis.fr/', lienTexte='enedis.fr', niveau=3),
        b_titre('Que faire en cas de coupure d’électricité (imprévue) à Villefontaine ?'),
        b_paragraphe('Vous constatez une coupure de courant dans votre logement ?'),
        b_paragraphe('Il peut s’agir d’une panne générale de réseau qui touche tout le quartier, ou d’une panne individuelle qui ne touche que votre logement.'),
        b_paragraphe('Voici les démarches à suivre en fonction du type de panne :'),
        b_paragraphe('<strong>Comment savoir si la coupure est générale ou si elle ne concerne que votre logement ?</strong> Rendez-vous sur le site <a href="' + ENEDIS_PANNES + '">Info Coupure Enedis</a>. Saisissez votre adresse ou votre code postal, puis cliquez sur Rechercher. Le site vous informe des pannes détectées dans votre quartier et répertorie les rues concernées par des anomalies. Si aucune panne n’est détectée, il est très probable que seul votre logement soit concerné.'),
        b_paragraphe('<strong>Que faire en cas de coupure générale sur le réseau ?</strong> Vous pouvez prévenir Enedis par téléphone au 09 726 750 XX (XX correspond aux deux chiffres de votre département). Une équipe de techniciens Enedis interviendra rapidement.'),
        b_paragraphe('<strong>Que faire en cas de coupure individuelle ?</strong> Plusieurs causes peuvent expliquer une panne de courant dans votre logement :'),
        b_liste([
            'Factures impayées : contactez votre fournisseur d’électricité afin de régulariser votre situation.',
            'Surcharge de consommation : débranchez les appareils électriques non indispensables puis refaites fonctionner le disjoncteur.',
            'Court-circuit : testez les disjoncteurs un par un pour identifier la pièce dans laquelle il y a un court-circuit. Testez ensuite un à un les appareils électriques de cette pièce.',
        ]),
    )


RETOUCHES['logement'] = r_logement
# Ancienne adresse de la page Info ENEDIS : à renvoyer vers la page Logement et habitat (table écrite par l'étape « finaliser »).
REDIRECTIONS_AJOUTEES = {
    '/info-enedis/': 'logement',
    # Actualités saisies par la mairie sur la préprod (17/12/2026) : leur adresse sur l'ancien site renvoie vers elles.
    '/voeux-a-la-population/': '/actualites/voeux-a-la-population/',
    '/chantiers-jeunes/': '/actualites/chantiers-jeunes/',
}


def retoucher(pages):
    bases = json.load(open(_BASES, encoding='utf-8')) if _os.path.exists(_BASES) else {}
    nouvelles = False
    for q in pages:
        f = RETOUCHES.get(q['cle'])
        if not f:
            continue
        if q['cle'] not in bases:
            bases[q['cle']] = {k: q[k] for k in ('contenu', 'extrait', 'image', 'contact')}
            nouvelles = True
        q.update(_copy.deepcopy(bases[q['cle']]))
        f(q)
        intro, sous = q.pop('_intro', ''), q.pop('_intro_sous', '')
        if intro:
            q['contenu'] = apres_titre(q['contenu'], sous, b_paragraphe(intro)) if sous else en_tete(q['contenu'], b_paragraphe(intro))
    if nouvelles:
        json.dump(bases, open(_BASES, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


def toutes(source_pimms=''):
    return pages_budget() + pages_jumelage() + pages_services_publics(source_pimms) + [page_info_jeunes(), page_le_phare()]


def appliquer(pages):
    """Remplace dans la liste les pages recomposées (même clé) et ajoute les nouvelles, juste après leur page mère."""
    par_cle = {q['cle']: q for q in pages}
    # Accordéons et documents du Pimms : pris dans l'ancienne page Services publics, ou dans la sous-page si elle existe déjà.
    source_pimms = next((par_cle[c]['contenu'] for c in ('services-publics', 'services-publics-pimms')
                         if c in par_cle and 'wp:details' in par_cle[c]['contenu']), '')
    for q in pages:
        if q['cle'] == 'grands-rdv':
            recompose_grands_rdv(q)
        if q['cle'] == 'jumelage':
            recompose_jumelage(q)
        if q['cle'] == 'services-municipaux':
            recompose_services_municipaux(q)
        if q['cle'] == 'services-publics':
            recompose_services_publics(q)
    for p in toutes(source_pimms):
        positions = [i for i, q in enumerate(pages) if q['cle'] == p['cle']]
        if positions:
            pages[positions[0]] = p
            continue
        meres = [i for i, q in enumerate(pages) if q['cle'] == p['parent'] or q.get('parent') == p['parent']]
        pages.insert((meres[-1] + 1) if meres else len(pages), p)
    retoucher(pages)
    return pages


if __name__ == '__main__':
    lot = json.load(open('pages.json', encoding='utf-8'))
    avant = {p['cle'] for p in lot['pages']}
    appliquer(lot['pages'])
    lot.setdefault('redirections', {}).update(REDIRECTIONS_AJOUTEES)
    json.dump(lot, open('pages.json', 'w', encoding='utf-8'), ensure_ascii=False)
    faites = [p['cle'] for p in toutes()]  # (sans source : seules les clés servent ici)
    print(len(lot['pages']), 'pages ; recomposées :', [c for c in faites if c in avant] + ['grands-rdv', 'jumelage', 'services-municipaux', 'services-publics'], '; ajoutées :', [c for c in faites if c not in avant])
