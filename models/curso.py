from helpers.database import db

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.instituicaocurso import InstituicaoCurso


class CursoTecnico(db.Model):
    __tablename__ = "tb_curso_tecnico"

    id: Mapped[int] = mapped_column(primary_key=True)

    co_curso: Mapped[int] = mapped_column()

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
