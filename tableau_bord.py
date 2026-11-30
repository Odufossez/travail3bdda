"""Tableau de bord - application sans ORM (étape 5)."""
import os

import mysql.connector
from mysql.connector import Error
from utilitaire import creer_produit

CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": "app_tableau_bord",
    "password": "securite",
    "database": "tableau_bord",
    "autocommit": True,
}


def afficher_produits(curseur, titre):
    print(f"\n=== {titre} ===")
    curseur.execute(
        "select source, id_produit, produit, categorie, prix, quantite, valeur "
        "from vw_produits order by source, id_produit"
    )
    lignes = curseur.fetchall()

    print(f"{'BD':<3}{'ID':>4}  {'Produit':<28}{'Catégorie':<16}{'Prix':>10}{'Qté':>5}{'Valeur':>12}")
    for source, id, produit, categorie, prix, quantite, valeur in lignes:
        print(f"{source:<3}{id:>4}  {produit:<28}{categorie:<16}{prix:>10}{quantite:>5}{valeur:>12}")
    print(f"{len(lignes)} produits")


def ajouter_produit(curseur, procedure, valeurs):
    # Le dernier paramètre (OUT) reçoit 0 si réussi, 1 en cas d'échec
    resultat = curseur.callproc(procedure, valeurs + [0])

    if resultat[-1] == 0:
        print("Produit ajouté")
        return

    # En cas d'échec, la procédure retourne le numéro et le message d'erreur
    for lignes in curseur.stored_results():
        for numero, message in lignes.fetchall():
            print(f"Échec de l'ajout : erreur {numero} - {message}")



def main():
    connexion = None
    try:
        connexion = mysql.connector.connect(**CONFIG)
        print("Connexion ouverte (app_tableau_bord)")
        curseur = connexion.cursor()

        afficher_produits(curseur, "Produits au départ")
        input("\nEntrée pour ajouter un produit dans inventaire_a...")

        # nom, prix, quantité, id_categorie
        (nom, prix, quantite, groupe) = creer_produit()
        ajouter_produit(curseur, "sp_ajouter_produit_a", 
                        [nom, prix, quantite, groupe])
        afficher_produits(curseur, "Après l'ajout dans inventaire_a")
        input("\nEntrée pour ajouter un produit dans inventaire_b...")

        # description, coût, quantité, id_type
        (nom, prix, quantite, groupe) = creer_produit()
        ajouter_produit(curseur, "sp_ajouter_produit_b", 
                        [nom, prix, quantite, groupe])
        afficher_produits(curseur, "Après l'ajout dans inventaire_b")

        curseur.close()

    except Error as erreur:
        print(f"Erreur MySQL : {erreur}")

    if connexion is not None and connexion.is_connected():
        connexion.close()
        print("\nConnexion fermée")


if __name__ == "__main__":
    main()
