"""Modèles SQLAlchemy des deux bases d'inventaire."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------- inventaire_a

class Produit(Base):
    __tablename__ = "produit"
    __table_args__ = {"schema": "inventaire_a"}

    id_produit: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prix: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    quantite: Mapped[int]
    id_categorie: Mapped[int]


class MouvementStock(Base):
    __tablename__ = "mouvement_stock"
    __table_args__ = {"schema": "inventaire_a"}

    id_mouvement: Mapped[int] = mapped_column(primary_key=True)
    id_produit: Mapped[int]


class VueInventaire(Base):
    __tablename__ = "vw_inventaire"
    __table_args__ = {"schema": "inventaire_a"}

    id_produit: Mapped[int] = mapped_column(primary_key=True)
    produit: Mapped[str]
    categorie: Mapped[str]
    prix: Mapped[Decimal]
    quantite: Mapped[int]
    valeur_inventaire: Mapped[Decimal]


# ---------------------------------------------------------------- inventaire_b

class Article(Base):
    __tablename__ = "article"
    __table_args__ = {"schema": "inventaire_b"}

    id_article: Mapped[int] = mapped_column(primary_key=True)
    description_article: Mapped[str] = mapped_column(String(100))
    cout_unitaire: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    id_type: Mapped[int]
    date_modification: Mapped[datetime] = mapped_column(server_default=func.current_timestamp())

    # La ligne d'inventaire est créée et supprimée avec son article
    stock: Mapped["Stock"] = relationship(cascade="all, delete-orphan")


class Stock(Base):
    __tablename__ = "inventaire"
    __table_args__ = {"schema": "inventaire_b"}

    id_article: Mapped[int] = mapped_column(
        ForeignKey("inventaire_b.article.id_article"), primary_key=True
    )
    quantite_disponible: Mapped[int]


class VueStockGlobal(Base):
    __tablename__ = "vw_stock_global"
    __table_args__ = {"schema": "inventaire_b"}

    id_article: Mapped[int] = mapped_column(primary_key=True)
    description_article: Mapped[str]
    description_type: Mapped[str]
    cout_unitaire: Mapped[Decimal]
    quantite_disponible: Mapped[int]
    valeur_stock: Mapped[Decimal]
