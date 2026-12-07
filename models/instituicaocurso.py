from helpers.database import db

from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.instituicaoensino import InstituicaoEnsino
from models.curso import CursoTecnico


class InstituicaoCurso(db.Model):
    __tablename__ = "tb_instituicao_curso"

    id: Mapped[int] = mapped_column(primary_key=True)

    instituicao_ensino_id: Mapped[int] = mapped_column(
        ForeignKey("tb_instituicao_ensino.id"),
        nullable=False
    )

    curso_id: Mapped[int] = mapped_column(
        ForeignKey("tb_curso_tecnico.id"),
        nullable=False
    )

    ano_censo: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    quantidade_cursos: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    quantidade_matriculas: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    instituicao: Mapped["InstituicaoEnsino"] = relationship(
        back_populates="cursos"
    )

    curso: Mapped["CursoTecnico"] = relationship(
        back_populates="instituicoes"
    )
