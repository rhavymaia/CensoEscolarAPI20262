from marshmallow import Schema, fields
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpers.database import db


class CursoTecnico(db.Model):
    __tablename__ = "tb_curso_tecnico"

    id: Mapped[int] = mapped_column(primary_key=True)

    co_curso: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)

    nome: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    codigo_area: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    nome_area: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True
    )

    instituicoes: Mapped[list["InstituicaoCurso"]] = relationship(
        back_populates="curso"
    )


class CursoTecnicoSchema(Schema):
    id = fields.Int(dump_only=True)
    co_curso = fields.Int()
    nome = fields.Str()
    codigo_area = fields.Int(allow_none=True)
    nome_area = fields.Str(allow_none=True)
