import random
from utils import charger_fichier
from personnages import VISITEURS, EMPLOYES


def trouver_personne(code):
    for code_p, nom, role in VISITEURS:
        if code_p == code:
            return "visiteur", nom, role
    for code_p, nom, role in EMPLOYES:
        if code_p == code:
            return "employe", nom, role
    return None, None, None


def interroger(detective, code, verite, contexte):
    categorie, nom, role = trouver_personne(code)
    if categorie is None:
        print("Aucune personne ne correspond au code " + code + ".")
        return

    temoignages = charger_fichier("temoignages.json")
    fiche = {}
    for t in temoignages:
        if t["code"] == code:
            fiche = t

    implique = code == verite["coupable_principal"] or code == verite["complice"]
    if implique:
        phrase = random.choice(fiche["coupable"])
        nerveux = True
    else:
        phrase = random.choice(fiche["innocent"])
        nerveux = False

    if random.randint(1, 10) <= 3:
        nerveux = not nerveux

    print()
    print("Vous interrogez " + nom + ", " + role + " (présent(e) hier soir).")
    print("  " + nom + " déclare : « " + phrase + " »")
    if nerveux:
        print("  (Micro-attitude : le témoin semble nerveux et évite votre regard.)")
    else:
        print("  (Micro-attitude : le témoin est calme et répond avec précision.)")

    if code not in contexte["interroges"]:
        contexte["interroges"].append(code)
        detective["score"] = detective["score"] + 5

    if categorie == "visiteur" and code not in detective["suspects_identifies"]:
        detective["suspects_identifies"].append(code)
