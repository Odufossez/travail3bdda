"""Tableau de bord - application sans ORM (étape 5)."""
import os

import mysql.connector
from mysql.connector import Error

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
        "select * "
        "from vw_produits order by source, id_produit"
    )
    lignes = curseur.fetchall()

    print(f"{'BD':<3}{'ID':>4}  {'Produit':<28}{'Catégorie':<16}{'Prix':>10}{'Qté':>5}{'Valeur':>12}")
    for source, id, produit, categorie, prix, quantite, valeur in lignes:
        print(f"{source:<3}{id:>4}  {produit:<28}{categorie:<16}{prix:>10}{quantite:>5}{valeur:>12}")
    print(f"{len(lignes)} produits")


def main():
    connexion = None
    try:
        connexion = mysql.connector.connect(**CONFIG)
        print("Connexion ouverte (app_tableau_bord)")
        curseur = connexion.cursor()

        afficher_produits(curseur, "Produits au départ")
        input("\nEntrée pour ajouter un produit dans inventaire_a...")

        # nom, prix, quantité, id_categorie
        curseur.callproc("sp_ajouter_produit_a", ["Station d'accueil USB-C", 149.99, 10, 2])
        afficher_produits(curseur, "Après l'ajout dans inventaire_a")
        input("\nEntrée pour ajouter un produit dans inventaire_b...")

        # description, coût, quantité, id_type
        curseur.callproc("sp_ajouter_produit_b", ["Micro de conférence", 179.99, 6, 2])
        afficher_produits(curseur, "Après l'ajout dans inventaire_b")

        curseur.close()

    except Error as erreur:
        print(f"Erreur MySQL : {erreur}")

    if connexion is not None and connexion.is_connected():
        connexion.close()
        print("\nConnexion fermée")


if __name__ == "__main__":
    main()
