from sqlalchemy import Integer, SmallInteger, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from helpers.database import db


class Uf(db.Model):
    """Tabela criada por dataset/uf_municipio_ibge.sql."""
    __tablename__ = "tb_uf"

    id: Mapped[int] = mapped_column(primary_key=True)
    co_uf: Mapped[int] = mapped_column(SmallInteger, nullable=False, unique=True)
    no_uf: Mapped[str] = mapped_column(String(50), nullable=False)


class Municipio(db.Model):
    """Tabela criada por dataset/uf_municipio_ibge.sql."""
    __tablename__ = "tb_municipio"

    id: Mapped[int] = mapped_column(primary_key=True)
    co_municipio: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    co_uf: Mapped[int] = mapped_column(
        SmallInteger, ForeignKey("tb_uf.co_uf"), nullable=False)
    no_municipio: Mapped[str] = mapped_column(String(100), nullable=False)
