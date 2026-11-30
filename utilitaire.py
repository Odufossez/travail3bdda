from decimal import Decimal

def choisir_base():
    base = input("Base (a/b) : ").strip().lower()
    if base not in ("a", "b"):
        raise ValueError("choisir a ou b")
    return base

def lire_entier(invite):
    return int(input(invite))


def lire_montant(invite):
    return Decimal(input(invite).replace(",", "."))

def creer_produit():
    nom = input("Nom : ").strip()
    prix = lire_montant("Prix : ")
    quantite = lire_entier("Quantité : ")
    groupe = lire_entier("Catégorie/type (1 à 5) : ")

    return (nom, prix, quantite, groupe)
