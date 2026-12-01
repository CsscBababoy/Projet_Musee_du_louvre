from utils import charger_fichier, trier
from personnages import VISITEURS, CODES


def choisir_indices(type_affaire):
    if type_affaire == "faux_vol":
        return ["I01", "I07", "I09", "I10"]
    liste = ["I01", "I02", "I03", "I04", "I05", "I06", "I07"]
    if type_affaire == "mise_en_scene":
        liste.append("I08")
    return liste


def _ajouter(liste, code):
    if code is not None and code not in liste:
        liste.append(code)


def _cibles(role, verite):
    implique = []
    innocente = []
    coupable = verite["coupable_principal"]
    complice = verite["complice"]
    piege = verite["innocente"]

    if role == "contournement_alarme" or role == "temoignage_contradictoire":
        if complice is not None:
            _ajouter(implique, complice)
        else:
            _ajouter(implique, coupable)
    elif role == "empreinte_gants" or role == "chronologie_trou":
        _ajouter(implique, coupable)
    elif role == "extrait_camera":
        if verite["type_affaire"] == "mise_en_scene":
            _ajouter(implique, piege)
        else:
            _ajouter(implique, coupable)
    elif role == "mise_en_scene":
        _ajouter(implique, piege)
    elif role == "alibi_solide":
        for visiteur in VISITEURS:
            if visiteur[0] != coupable and visiteur[0] != piege:
                _ajouter(innocente, visiteur[0])
    elif role == "faux_vol":
        for visiteur in VISITEURS:
            _ajouter(innocente, visiteur[0])

    return implique, innocente


def cartes_trouvees(detective, verite):
    toutes = charger_fichier("indices.json")
    cartes = []
    for code in detective["indices_trouves"]:
        for carte in toutes:
            if carte["id"] == code:
                implique, innocente = _cibles(carte["role"], verite)
                carte["implique"] = implique
                carte["innocente"] = innocente
                cartes.append(carte)
    return cartes


def _borner(score):
    if score < 0:
        return 0
    if score > 100:
        return 100
    return score


def analyser(detective, verite):
    scores = {}
    for code, score in verite["scores_de_base"].items():
        scores[code] = score

    for carte in cartes_trouvees(detective, verite):
        for code in carte["implique"]:
            scores[code] = _borner(scores[code] + 15)
        for code in carte["innocente"]:
            scores[code] = _borner(scores[code] - 20)

    hypotheses = []
    for code, score in trier(scores):
        nom = CODES[code]
        if score >= 70:
            hypotheses.append(nom + " : très suspect — concentrez vos recherches.")
        elif score >= 45:
            hypotheses.append(nom + " : suspect — à interroger en priorité.")
        elif score <= 10:
            hypotheses.append(nom + " : quasiment innocenté.")
    detective["hypotheses"] = hypotheses

    return scores


def afficher_cartes(detective, verite):
    cartes = cartes_trouvees(detective, verite)
    if len(cartes) == 0:
        print("Aucun indice dans votre dossier pour le moment.")
    for carte in cartes:
        print("  ◈ " + carte["titre"])
        print("    " + carte["texte"])


def afficher_scores(scores):
    print("--- Scores de suspicion (sur 100) ---")
    classement = trier(scores)
    for i in range(len(classement)):
        code, score = classement[i]
        ligne = "  {:<22}{:>3}".format(CODES[code], score)
        if i == 0:
            ligne = ligne + " ◄"
        print(ligne)
