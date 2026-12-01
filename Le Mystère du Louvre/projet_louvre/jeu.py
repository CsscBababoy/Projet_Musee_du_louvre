import random
from utils import charger_fichier, ecrire_json, noter_au_journal, remplacer_rapport
from personnages import VISITEURS, EMPLOYES, CODES
from indices import choisir_indices, analyser, afficher_cartes, afficher_scores
from mini_jeux import enigme_logique, mots_cles, incoherence, horaires
from enquete import interroger, trouver_personne
from sauvegarde import verifier, charger, sauvegarder, effacer


def entrer():
    input("Appuyez sur Entrée pour continuer… ")


def _titre(texte):
    print()
    print("=" * 62)
    print(texte)
    print("=" * 62)
    print()


def _euros(montant):
    texte = str(montant)
    resultat = ""
    while len(texte) > 3:
        resultat = " " + texte[-3:] + resultat
        texte = texte[:-3]
    return texte + resultat + " €"


def _generer_partie():
    types = ["voleur_unique", "voleur_complice", "mise_en_scene", "faux_vol"]
    type_affaire = random.choice(types)

    codes_visiteurs = []
    for visiteur in VISITEURS:
        codes_visiteurs.append(visiteur[0])
    codes_employes = []
    for employe in EMPLOYES:
        codes_employes.append(employe[0])

    coupable = None
    complice = None
    innocente = None
    if type_affaire != "faux_vol":
        coupable = random.choice(codes_visiteurs)
    if type_affaire == "voleur_complice":
        complice = random.choice(codes_employes)
    if type_affaire == "mise_en_scene":
        autres = []
        for code in codes_visiteurs:
            if code != coupable:
                autres.append(code)
        innocente = random.choice(autres)

    scores = {}
    for code in codes_visiteurs + codes_employes:
        scores[code] = random.randint(5, 30)

    total = 0
    for objet in charger_fichier("objets_voles.json"):
        total = total + objet["valeur_estimee"]

    verite = {
        "coupable_principal": coupable,
        "complice": complice,
        "type_affaire": type_affaire,
        "innocente": innocente,
        "vol_au_depart": total,
        "scores_de_base": scores
    }
    ecrire_json(verite, "verite_partie.json")
    return verite


def _afficher_etat(detective, verite):
    print()
    print("--- État de l'enquête — Chapitre " + str(detective["chapitre"]) + " ---")
    print("Score du détective : " + str(detective["score"]))
    noms = []
    for code in detective["suspects_identifies"]:
        noms.append(CODES[code])
    print("Suspects identifiés (" + str(len(noms)) + "/" + str(len(VISITEURS)) + ") : " + ", ".join(noms))
    disponibles = choisir_indices(verite["type_affaire"])
    print("Indices trouvés (" + str(len(detective["indices_trouves"])) + "/" + str(len(disponibles)) + ") : "
          + ", ".join(detective["indices_trouves"]))
    print()


def _relever_indice(detective, code, verite):
    if code in choisir_indices(verite["type_affaire"]) and code not in detective["indices_trouves"]:
        detective["indices_trouves"].append(code)
        print("  [+ Indice " + code + " ajouté à votre dossier]")


def _chapitre1(detective, contexte, verite):
    _titre("CHAPITRE 1 — DÉCOUVERTE DU VOL")
    print("Paris, 8 h 05. Une nuit froide de mars vient de s'achever.")
    print("Le téléphone sonne : le directeur du musée du Louvre est au bout du fil.")
    print()
    print("« Détective " + detective["nom"] + ", il faut venir immédiatement ! Cette nuit, la Galerie")
    print("d'Apollon a été dérobée. Quatre pièces majeures ont disparu »")
    print()
    print("Liste des pièces disparues :")
    for objet in charger_fichier("objets_voles.json"):
        print("  • " + objet["id"] + " — " + objet["nom"] + " — vitrine " + objet["vitrine"] + ", "
              + objet["emplacement"] + " — " + _euros(objet["valeur_estimee"]))
    print("  Valeur totale estimée : " + _euros(verite["vol_au_depart"]))
    print()
    print("Vous gagnez la Galerie d'Apollon : quatre vitrines vides, un sas d'alarme")
    print("neutralisé, et un personnel sous le choc. L'enquête commence.")
    print()
    noter_au_journal("Chapitre 1 : découverte du vol des quatre bijoux.")
    detective["chapitre"] = 2
    entrer()


def _chapitre2(detective, contexte, verite):
    _titre("CHAPITRE 2 — INSPECTION DE LA SCÈNE")
    print("La scène est bouclée, rubalises déployées. Vous examinez les vitrines :")
    print("les serrures V12, V14, V16 et V18 présentent des micro-rayures récentes,")
    print("et le système d'alarme a été neutralisé de 23 h 52 à 00 h 01.")
    _relever_indice(detective, "I01", verite)
    print()
    print("Seule une personne connaissant le code de maintenance a pu agir ainsi.")
    print("Le directeur vous confie les accès : « Ouvrez la salle des caméras pour")
    print("consulter les enregistrements de la nuit. »")
    print()
    reussi = enigme_logique(detective)
    print()
    if reussi:
        print("La salle des caméras est ouverte.", end=" ")
    else:
        print("La porte cède sous le pied-de-biche.", end=" ")
    print("Les images sont copiées ; leur analyse")
    print("demandera quelques heures (elle sera disponible au chapitre 4).")
    print()
    if reussi:
        noter_au_journal("Chapitre 2 : scène inspectée, code de la salle des caméras trouvé.")
    else:
        noter_au_journal("Chapitre 2 : scène inspectée, porte de la salle des caméras forcée.")
    detective["chapitre"] = 3
    entrer()


def _chapitre3(detective, contexte, verite):
    _titre("CHAPITRE 3 — INTERROGATOIRES")
    print("Sept visiteurs étaient présents au musée durant la nuit :")
    for code, nom, role in VISITEURS:
        print("  " + code + " — " + nom + " (" + role + ")")
    print()
    print("Cinq employés étaient de service :")
    for code, nom, role in EMPLOYES:
        print("  " + code + " — " + nom + " (" + role + ")")
    print()
    print("Interrogez les personnes une à une. Tapez un code (V01 à V07, E01 à")
    print("E05), 'aide' pour rappeler la liste, ou 'suite' pour passer au chapitre")
    print("suivant.")

    termine = False
    while not termine:
        print()
        saisie = input("Code : ").strip()
        if saisie.lower() == "suite":
            termine = True
        elif saisie.lower() == "aide":
            print("  Visiteurs : V01 à V07. Employés : E01 à E05.")
        else:
            code = saisie.upper()
            categorie, nom, role = trouver_personne(code)
            if categorie is None:
                print("  Code inconnu. Tapez 'aide' pour voir les codes disponibles.")
            else:
                interroger(detective, code, verite, contexte)

    print()
    print("Avant de quitter le musée, un gardien vous remet le registre de nuit")
    print("retrouvé sur une clé USB dans le bureau de la sécurité.")
    _relever_indice(detective, "I03", verite)
    if mots_cles(detective):
        _relever_indice(detective, "I04", verite)
    else:
        print("Le registre reste inexploitable pour le moment.")
    print()
    print("En recoupant les déclarations, vous repérez une contradiction nette.")
    _relever_indice(detective, "I05", verite)
    noter_au_journal("Chapitre 3 : " + str(len(contexte["interroges"])) + " personne(s) interrogée(s).")
    detective["chapitre"] = 4
    entrer()


def _chapitre4(detective, contexte, verite):
    _titre("CHAPITRE 4 — ANALYSE DES INDICES")
    print("Le laboratoire et le service vidéo rendent leurs conclusions :")
    _relever_indice(detective, "I02", verite)
    _relever_indice(detective, "I06", verite)
    _relever_indice(detective, "I08", verite)
    print()
    afficher_cartes(detective, verite)
    print()
    print("Un détail vous chiffonne dans le dossier. Examinez les incohérences.")
    incoherence(detective, verite)
    print()
    print("Vous confrontez chaque indice aux emplois du temps : les scores de")
    print("suspicion évoluent.")
    print()
    scores = analyser(detective, verite)
    afficher_scores(scores)
    noter_au_journal("Chapitre 4 : analyse des indices et calcul des scores de suspicion.")
    detective["chapitre"] = 5
    entrer()


def _chapitre5(detective, contexte, verite):
    _titre("CHAPITRE 5 — RECONSTITUTION CHRONOLOGIQUE")
    print("Les journaux techniques de la nuit sont enfin exploitables.")
    print("Reconstituez le déroulé des faits pour comprendre la mécanique du vol.")
    print()
    if horaires(detective):
        print()
        _relever_indice(detective, "I07", verite)
        _relever_indice(detective, "I09", verite)
        noter_au_journal("Chapitre 5 : chronologie reconstituée.")
    else:
        print()
        print("La chronologie reste floue : aucun nouvel indice.")
        noter_au_journal("Chapitre 5 : chronologie non reconstituée.")
    print()
    afficher_cartes(detective, verite)
    detective["chapitre"] = 6
    entrer()


def _saisir_code(message, codes_valides):
    while True:
        saisie = input(message).strip()
        if saisie.lower() == "aucun":
            return None
        if saisie.upper() in codes_valides:
            return saisie.upper()
        print("  Code inconnu, recommencez.")


def _chapitre6(detective, contexte, verite):
    _titre("CHAPITRE 6 — ACCUSATION FINALE")
    _relever_indice(detective, "I10", verite)
    print()
    scores = analyser(detective, verite)
    afficher_scores(scores)
    print()
    print("Le procureur attend votre mandat. Qui est le coupable ?")
    print("Codes : V01 à V07 — ou 'aucun' si vous pensez qu'il n'y a pas de vol.")
    print()

    codes_visiteurs = []
    for visiteur in VISITEURS:
        codes_visiteurs.append(visiteur[0])
    codes_employes = []
    for employe in EMPLOYES:
        codes_employes.append(employe[0])

    code_accuse = _saisir_code("Coupable (V01 à V07, ou 'aucun') : ", codes_visiteurs)
    code_complice = None
    if code_accuse is not None:
        code_complice = _saisir_code("Complice (E01 à E05, ou 'aucun') : ", codes_employes)

    _conclure(detective, contexte, verite, code_accuse, code_complice)


def _nom_ou_aucun(code):
    if code is None:
        return "aucun"
    return CODES[code]


def _conclure(detective, contexte, verite, code_accuse, code_complice):
    coupable = verite["coupable_principal"]
    complice = verite["complice"]

    if verite["type_affaire"] == "faux_vol":
        if code_accuse is None:
            denouement = "affaire_resolue"
        else:
            denouement = "erreur_judiciaire"
    elif code_accuse is None:
        denouement = "affaire_non_resolue"
    elif code_accuse != coupable:
        denouement = "erreur_judiciaire"
    elif complice is not None:
        if code_complice == complice:
            denouement = "affaire_resolue"
        else:
            denouement = "coupable_trouve_complice_manquant"
    elif code_complice is None:
        denouement = "affaire_resolue"
    else:
        denouement = "erreur_judiciaire"

    points = {
        "affaire_resolue": 60,
        "coupable_trouve_complice_manquant": 30,
        "erreur_judiciaire": 10,
        "affaire_non_resolue": 5
    }
    detective["score"] = detective["score"] + points[denouement]

    _titre("VERDICT")
    if denouement == "affaire_resolue":
        if verite["type_affaire"] == "faux_vol":
            print("  Vous avez vu juste : il n'y a jamais eu de vol. Les quatre bijoux")
            print("  dormaient dans la réserve. Le musée vous remercie de votre lucidité.")
        else:
            print("  Mandat exécuté à l'aube : " + CODES[coupable] + " est arrêté(e).")
            if complice is not None:
                print("  Son complice, " + CODES[complice] + ", tombe le même jour.")
            print("  Les bijoux sont retrouvés. Affaire résolue, bravo Détective !")
    elif denouement == "coupable_trouve_complice_manquant":
        print("  " + CODES[coupable] + " est bien arrêté(e), mais son complice,")
        print("  " + CODES[complice] + ", reste libre. Une partie du butin a disparu.")
    elif denouement == "erreur_judiciaire":
        print("  " + _nom_ou_aucun(code_accuse) + " est inculpé(e) à tort. Quelques semaines plus tard,")
        print("  la vérité éclate : c'est une erreur judiciaire.")
    else:
        print("  Faute d'accusation, le parquet classe l'affaire sans suite.")
        print("  " + CODES[coupable] + " n'est jamais inquiété(e) et les bijoux restent")
        print("  introuvables. L'affaire du Louvre restera non résolue.")
    print()
    print("  Type d'affaire réel : " + verite["type_affaire"])
    print("  Coupable réel : " + _nom_ou_aucun(coupable))
    if complice is not None:
        print("  Complice réel : " + CODES[complice])
    print("  Score final du détective : " + str(detective["score"]))
    print()

    lignes = [
        "RAPPORT FINAL — LE MYSTÈRE DU LOUVRE",
        "Détective : " + detective["nom"],
        "Type d'affaire : " + verite["type_affaire"],
        "Coupable réel : " + _nom_ou_aucun(coupable),
        "Complice réel : " + _nom_ou_aucun(complice),
        "Coupable accusé : " + _nom_ou_aucun(code_accuse),
        "Complice accusé : " + _nom_ou_aucun(code_complice),
        "Dénouement : " + denouement,
        "Score final : " + str(detective["score"])
    ]
    remplacer_rapport("\n".join(lignes) + "\n")
    noter_au_journal("Fin de l'enquête : " + denouement + ", score final " + str(detective["score"]) + ".")

    print("Rapport final enregistré dans data/rapport_final.txt")
    print("Journal de bord enregistré dans data/journal_enquete.txt")
    print()
    print("Merci d'avoir enquêté, Détective " + detective["nom"] + ".")


def debuter_enquete(detective):
    reprise = False
    if verifier():
        reponse = input("Une enquête sauvegardée existe. La reprendre ? (o/n) : ").strip().lower()
        if reponse == "o":
            reprise = True

    if reprise:
        sauvegarde_detective, contexte, verite = charger()
        for cle, valeur in sauvegarde_detective.items():
            detective[cle] = valeur
        print("Reprise de l'enquête du Détective " + detective["nom"] + ".")
        _afficher_etat(detective, verite)
        noter_au_journal("Reprise de l'enquête au chapitre " + str(detective["chapitre"]) + ".")
    else:
        verite = _generer_partie()
        contexte = {"interroges": []}
        noter_au_journal("Nouvelle enquête du Détective " + detective["nom"] + ".")

    while detective["chapitre"] <= 5:
        if detective["chapitre"] == 1:
            _chapitre1(detective, contexte, verite)
        elif detective["chapitre"] == 2:
            _chapitre2(detective, contexte, verite)
        elif detective["chapitre"] == 3:
            _chapitre3(detective, contexte, verite)
        elif detective["chapitre"] == 4:
            _chapitre4(detective, contexte, verite)
        else:
            _chapitre5(detective, contexte, verite)
        sauvegarder(detective, contexte, verite)

    _chapitre6(detective, contexte, verite)
    effacer()
