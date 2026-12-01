import time
import jeu


def titre():
    print("=" * 60)
    print("            LE MYSTÈRE DU LOUVRE")
    print("     Le vol des Joyaux de la Couronne")
    print("=" * 60)
    time.sleep(2)
    print("Paris, une nuit de mars.")
    time.sleep(2)
    print("Quatre bijoux majeurs ont disparu de la Galerie d'Apollon :")
    time.sleep(2)
    print("  - le Collier de la Reine")
    print("  - le Diadème impérial")
    print("  - la Broche des Bourbon")
    print("  - le Bracelet de l'Impératrice")
    time.sleep(2)
    print("Un appel du musée vous confie la mission de résoudre l'affaire.")
    print("=" * 60)
    time.sleep(2)


def main():
    nom = input("Entrez le nom du détective : ")
    while nom == "":
        print("Le nom ne peut pas être vide.")
        nom = input("Entrez le nom du détective : ")

    detective = {
        "nom": nom,
        "chapitre": 1,
        "score": 0,
        "suspects_identifies": [],
        "indices_trouves": []
    }

    titre()
    print("L'enquête commence, Détective " + detective["nom"] + " !")
    time.sleep(1)
    jeu.debuter_enquete(detective)


main()
