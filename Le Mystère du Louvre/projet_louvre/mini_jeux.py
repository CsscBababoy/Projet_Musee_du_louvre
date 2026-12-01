import random
from utils import charger_fichier


def _charger_enigme(identifiant):
    enigmes = charger_fichier("enigmes.json")
    for enigme in enigmes:
        if enigme["id"] == identifiant:
            return enigme
    return {}


def _normaliser(texte):
    texte = texte.strip().lower()
    accents = [("à", "a"), ("â", "a"), ("ä", "a"),
               ("é", "e"), ("è", "e"), ("ê", "e"), ("ë", "e"),
               ("î", "i"), ("ï", "i"),
               ("ô", "o"), ("ö", "o"),
               ("ù", "u"), ("û", "u"), ("ü", "u"),
               ("ç", "c"), ("ÿ", "y"), ("œ", "oe"), ("æ", "ae")]
    for avec, sans in accents:
        texte = texte.replace(avec, sans)
    return texte


def enigme_logique(detective):
    enigme = _charger_enigme("E01")
    print()
    print("--- ÉNIGME LOGIQUE ---")
    print(enigme["question"])
    tentatives = 3
    while tentatives > 0:
        code = input("Code (3 chiffres) : ").strip()
        if code == enigme["reponse"]:
            print("Bien vu ! Le voyant passe au vert.")
            detective["score"] = detective["score"] + 10
            return True
        tentatives = tentatives - 1
        if tentatives > 0:
            print("Code refusé (" + str(tentatives) + " tentative(s) restante(s)). Indice : " + enigme["indice"])
    print("Code refusé. Vous forcez la porte avec un pied-de-biche.")
    detective["score"] = detective["score"] - 10
    return False


def mots_cles(detective):
    enigme = _charger_enigme("E02")
    print()
    print("--- RECHERCHE DE MOTS-CLÉS ---")
    print("Contenu du registre (clé USB trouvée dans le bureau de la sécurité) :")
    print("  « " + enigme["texte"] + " »")
    print("Quel mot-clé revient le plus souvent dans ce registre ?")
    tentatives = 3
    while tentatives > 0:
        mot = input("Mot-clé : ")
        if _normaliser(mot) == _normaliser(enigme["reponse"]):
            print("Exact. Ce détail confirme plusieurs présences.")
            detective["score"] = detective["score"] + 10
            return True
        tentatives = tentatives - 1
        detective["score"] = detective["score"] - 2
        if tentatives > 0:
            print("Ce n'est pas ça (" + str(tentatives) + " tentative(s) restante(s)). Indice : " + enigme["indice"])
    print("Raté. Le mot-clé était : « " + enigme["reponse"] + " ».")
    return False


def incoherence(detective, verite):
    enigme = _charger_enigme("E03")
    version = {}
    for v in enigme["versions"]:
        if v["type"] == verite["type_affaire"]:
            version = v
    if version == {}:
        return False

    print()
    print("--- DÉTECTION D'INCOHÉRENCES ---")
    print(version["question"])
    print()
    lettres = []
    for lettre, texte in version["choix"].items():
        lettres.append(lettre)
        print("  " + lettre + ". " + texte)

    tentatives = 3
    while tentatives > 0:
        choix = input("Votre choix (" + ", ".join(lettres[:-1]) + " ou " + lettres[-1] + ") : ").strip().upper()
        if choix not in lettres:
            print("Choix invalide, tapez une des lettres proposées.")
        elif choix == version["bonne_reponse"]:
            print("Incohérence identifiée : vous savez désormais interpréter ces éléments.")
            detective["score"] = detective["score"] + 10
            return True
        else:
            tentatives = tentatives - 1
            detective["score"] = detective["score"] - 3
            if tentatives > 0:
                print("Mauvaise piste (" + str(tentatives) + " tentative(s) restante(s)).")
    bonne = version["bonne_reponse"]
    print("Raté. La bonne réponse était " + bonne + ". " + version["choix"][bonne])
    return False


def _afficher_chronologie(evenements):
    for ev in evenements:
        print("  " + ev["heure"] + " — " + ev["evenement"])


def horaires(detective):
    enigme = _charger_enigme("E04")
    evenements = enigme["evenements"]

    melange = []
    for ev in evenements:
        melange.append(ev)
    random.shuffle(melange)

    lettres = "abcdefghijklmnopqrstuvwxyz"
    attendu = ""
    for ev in evenements:
        for i in range(len(melange)):
            if melange[i] == ev:
                attendu = attendu + lettres[i]

    print()
    print("--- RECONSTRUCTION D'HORAIRES ---")
    print("Six événements ont été extraits des journaux techniques. Remettez-les")
    print("dans l'ordre chronologique en tapant leurs lettres (ex : a b c d e f).")
    print()
    for i in range(len(melange)):
        print("  " + lettres[i] + ") " + melange[i]["evenement"])

    tentatives = 3
    while tentatives > 0:
        saisie = input("Ordre chronologique : ")
        reponse = _normaliser(saisie).replace(" ", "")
        if reponse == attendu:
            print()
            print("Chronologie validée :")
            _afficher_chronologie(evenements)
            detective["score"] = detective["score"] + 10
            return True
        tentatives = tentatives - 1
        detective["score"] = detective["score"] - 3
        if tentatives > 0:
            print("Ordre incorrect (" + str(tentatives) + " tentative(s) restante(s)). Indice : " + enigme["indice"])
    print()
    print("Raté. Voici la chronologie correcte :")
    _afficher_chronologie(evenements)
    return False
