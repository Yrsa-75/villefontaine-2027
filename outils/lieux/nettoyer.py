"""Nettoie le tableau des lieux (POI) fourni par la mairie et produit un JSON de travail.
Usage : python3 -I nettoyer.py <fichier.xlsx> <sortie.json>
Aucune donnée n'est inventée : seules la forme et les fautes évidentes sont corrigées, et chaque correction est tracée.
"""
import sys, json, re, openpyxl

src, dst = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(src, data_only=True).worksheets[0]

MOJI = re.compile("[\u00C2-\u00F4][\u0080-\u00BF\u0152\u0153\u0160\u0161\u0178\u017D\u017E\u0192\u02C6\u02DC\u2013\u2014\u2018-\u201E\u2020-\u2022\u2026\u2030\u2039\u203A\u20AC\u2122]{1,3}")

def demoji(s):
    """Répare, séquence par séquence, un texte UTF-8 lu comme du Windows-1252 (« Ã‰tang » -> « Étang »).
    Le reste de la chaîne, déjà correct, n'est pas touché."""
    def repare(m):
        t = m.group(0)
        for n in range(len(t), 1, -1):
            try:
                return t[:n].encode("cp1252").decode("utf-8") + t[n:]
            except (UnicodeEncodeError, UnicodeDecodeError):
                continue
        return t
    return MOJI.sub(repare, s)

def propre(v):
    if v is None:
        return ""
    s = demoji(str(v)).replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()

NOMS = {  # fautes évidentes, corrigées une par une (ancien -> nouveau)
    'Crèche " Les Fougères "': "Crèche Les Fougères",
    'Crèche "Saint-Bonnet"': "Crèche Saint-Bonnet",
    'Crèche "Servenoble"': "Crèche Servenoble",
    "Relais Petite Enfance (REP) Villefontaine Secteur 1": "Relais Petite Enfance (RPE) Villefontaine secteur 1",
    "Theatre Le Vellein, Scènes de la CAPI": "Théâtre Le Vellein, Scènes de la CAPI",
    "Cimetière de la rizolière": "Cimetière de la Rizolière",
    "Ecole Maz de la Raz (GS 8) (Maternelle et Elémentaire)": "École Mas de la Raz (GS 8) (Maternelle et Élémentaire)",
    "LE PHARE (au service des Villards de + 60 ans)": "Le Phare (au service des Villards de + 60 ans)",
    "City stade Les Roches - Les Armières": "City stade Les Roches - Les Armières",
    "Parking relais stade de la prairie": "Parking relais Stade de la Prairie",
}
CATEGORIES = {"Equipements sportifs": "Équipements sportifs", "Décheterie": "Déchèterie"}

def nom_propre(n):
    n = NOMS.get(n, n)
    n = re.sub(r"\bEcole\b", "École", n)
    n = re.sub(r"\bElémentaire\b", "Élémentaire", n)
    n = n.replace("Décheterie", "Déchèterie")
    return n

def adresse_propre(a):
    a = re.sub(r",\s*(38090\s+)?Villefontaine,\s*France$", "", a, flags=re.I)
    a = re.sub(r"\bSq\.\s", "square ", a)
    a = a.replace("’", "'")
    return a.strip(" ,")

def nombre(v):
    s = propre(v).rstrip(",;").replace(",", ".")
    try:
        return round(float(s), 6)
    except ValueError:
        return None

lieux, journal = [], []
for i, r in enumerate(ws.iter_rows(values_only=True), 1):
    brut = [propre(c) for c in r[:8]] + [""] * (8 - len(r[:8]))
    if not brut[0]:
        continue
    L = {
        "ligne": i,
        "nom": nom_propre(brut[0]),
        "adresse": adresse_propre(brut[1]),
        "latitude": nombre(r[2]),
        "longitude": nombre(r[3]),
        "ville": "Villefontaine",
        "code_postal": brut[5] or "38090",
        "categorie": CATEGORIES.get(brut[6], brut[6]),
        "sous_categorie": brut[7],
    }
    avant = {"nom": "" if r[0] is None else str(r[0]), "adresse": "" if r[1] is None else str(r[1]),
             "lat": "" if r[2] is None else str(r[2]), "lng": "" if r[3] is None else str(r[3]),
             "categorie": "" if r[6] is None else str(r[6])}
    for cle, a, b in (("nom", avant["nom"], L["nom"]), ("adresse", avant["adresse"], L["adresse"]),
                      ("catégorie", avant["categorie"], L["categorie"])):
        if a != b:
            journal.append({"ligne": i, "champ": cle, "avant": a, "apres": b})
    for cle, a, b in (("latitude", avant["lat"], L["latitude"]), ("longitude", avant["lng"], L["longitude"])):
        if a and (b is None or a.strip() != a or a.rstrip(",;") != a):
            journal.append({"ligne": i, "champ": cle, "avant": a, "apres": b})
    lieux.append(L)

json.dump({"lieux": lieux, "journal": journal}, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(lieux), "lieux ;", len(journal), "corrections")
for j in journal:
    print(f"  l.{j['ligne']:>2} {j['champ']:<9} {j['avant']!r} -> {j['apres']!r}")
