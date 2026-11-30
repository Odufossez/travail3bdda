"""Application avec ORM (étape 6) : tester les permissions sur les inventaires."""
import os
from decimal import Decimal, InvalidOperation

from sqlalchemy import URL, create_engine, func, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from modeles_orm import (Article, MouvementStock, Produit, Stock,
                         VueInventaire, VueStockGlobal)

UTILISATEURS = ["alexandre", "ariette", "bruno", "brigitte", "steve", "amir"]
MOT_DE_PASSE = "securite"


def choisir_base():
    base = input("Base (a/b) : ").strip().lower()
    if base not in ("a", "b"):
        raise ValueError("choisir a ou b")
    return base


def lire_entier(invite):
    return int(input(invite))


def lire_montant(invite):
    return Decimal(input(invite).replace(",", "."))


def trouver(session, modele, ident):
    objet = session.get(modele, ident)
    if objet is None:
        raise ValueError(f"aucun produit avec l'identifiant {ident}")
    return objet


def afficher(session):
    if choisir_base() == "a":
        for p in session.query(Produit).order_by(Produit.id_produit):
            print(f"{p.id_produit:>4}  {p.nom:<28}{p.prix:>10}{p.quantite:>6}")
    else:
        for a in session.query(Article).order_by(Article.id_article):
            quantite = a.stock.quantite_disponible if a.stock else 0
            print(f"{a.id_article:>4}  {a.description_article:<28}{a.cout_unitaire:>10}{quantite:>6}")


def inserer(session):
    base = choisir_base()
    nom = input("Nom : ").strip()
    prix = lire_montant("Prix : ")
    quantite = lire_entier("Quantité : ")
    groupe = lire_entier("Catégorie/type (1 à 5) : ")

    if base == "a":
        objet = Produit(nom=nom, prix=prix, quantite=quantite, id_categorie=groupe)
    else:
        objet = Article(description_article=nom, cout_unitaire=prix, id_type=groupe,
                        stock=Stock(quantite_disponible=quantite))
    session.add(objet)
    session.flush()
    ident = objet.id_produit if base == "a" else objet.id_article
    return f"Produit ajouté, identifiant {ident}"


def modifier(session):
    base = choisir_base()
    modele = Produit if base == "a" else Article
    objet = trouver(session, modele, lire_entier("Identifiant : "))
    prix = lire_montant("Nouveau prix : ")

    if base == "a":
        objet.prix = prix
        return "Prix modifié"

    objet.cout_unitaire = prix
    session.flush()
    session.refresh(objet)
    return f"Coût modifié, date_modification = {objet.date_modification}"


def supprimer(session):
    base = choisir_base()
    modele = Produit if base == "a" else Article
    ident = lire_entier("Identifiant : ")
    objet = trouver(session, modele, ident)

    if base == "a":
        # L'historique référence le produit : il doit être supprimé d'abord
        session.query(MouvementStock).filter_by(id_produit=ident).delete()
    session.delete(objet)
    return "Produit supprimé"


def utiliser_vue(session):
    if choisir_base() == "a":
        for v in session.query(VueInventaire):
            print(f"{v.id_produit:>4}  {v.produit:<28}{v.categorie:<16}{v.valeur_inventaire:>12}")
    else:
        for v in session.query(VueStockGlobal):
            print(f"{v.id_article:>4}  {v.description_article:<28}{v.description_type:<16}{v.valeur_stock:>12}")


def utiliser_fonction(session):
    base = choisir_base()
    ident = lire_entier("Identifiant : ")
    if base == "a":
        valeur = session.query(func.inventaire_a.fn_valeur_produit(ident)).scalar()
        print(f"Valeur du produit : {valeur}")
    else:
        quantite = session.query(func.inventaire_b.fn_qte_disponible(ident)).scalar()
        print(f"Quantité disponible : {quantite}")


def utiliser_procedure(session):
    base = choisir_base()
    ident = lire_entier("Identifiant : ")
    quantite = lire_entier("Quantité à ajouter : ")
    if base == "a":
        requete = "call inventaire_a.sp_ajuster_stock(:ident, :quantite)"
    else:
        requete = "call inventaire_b.sp_reapprovisionner(:ident, :quantite)"
    session.execute(text(requete), {"ident": ident, "quantite": quantite})
    return "Procédure exécutée"


OPERATIONS = {
    "1": ("Afficher les produits", afficher),
    "2": ("Insérer un produit", inserer),
    "3": ("Modifier un produit", modifier),
    "4": ("Supprimer un produit", supprimer),
    "5": ("Utiliser une vue", utiliser_vue),
    "6": ("Utiliser une fonction", utiliser_fonction),
    "7": ("Utiliser une procédure", utiliser_procedure),
}


def connecter():
    print("\nUtilisateurs : " + ", ".join(UTILISATEURS))
    utilisateur = input("Utilisateur (vide pour quitter) : ").strip().lower()
    if not utilisateur:
        return None, None
    if utilisateur not in UTILISATEURS:
        raise ValueError("utilisateur inconnu")

    url = URL.create(
        "mysql+mysqlconnector",
        username=utilisateur,
        password=MOT_DE_PASSE,
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
    )
    engine = create_engine(url)
    with engine.connect():
        print(f"Connexion réussie : {utilisateur}")
    return utilisateur, engine


def menu(utilisateur, engine):
    while True:
        print(f"\n--- {utilisateur} ---")
        for cle, (libelle, _) in OPERATIONS.items():
            print(f"{cle}. {libelle}")
        print("0. Changer d'utilisateur")

        choix = input("Choix : ").strip()
        if choix == "0":
            return
        if choix not in OPERATIONS:
            print("Choix invalide")
            continue

        try:
            # Validation automatique à la fin du bloc, annulation si erreur
            with Session(engine) as session, session.begin():
                message = OPERATIONS[choix][1](session)
            if message:
                print(message)
        except (ValueError, InvalidOperation) as erreur:
            print(f"Saisie invalide : {erreur}")
        except SQLAlchemyError as erreur:
            print(f"Refusé par MySQL : {getattr(erreur, 'orig', erreur)}")


def main():
    try:
        while True:
            try:
                utilisateur, engine = connecter()
                if engine is None:
                    break
                menu(utilisateur, engine)
                engine.dispose()
            except ValueError as erreur:
                print(f"Saisie invalide : {erreur}")
            except SQLAlchemyError as erreur:
                print(f"Connexion impossible : {getattr(erreur, 'orig', erreur)}")
    except (KeyboardInterrupt, EOFError):
        print()
    print("Fin du programme")


if __name__ == "__main__":
    main()
