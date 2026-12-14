from marshmallow import Schema, fields, validate
from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpers.database import db

ANO_CENSO_PADRAO = 2025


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


class InstituicaoCursoSchema(Schema):
    id = fields.Int(dump_only=True)
    co_curso = fields.Int(attribute="curso.co_curso", dump_only=True)
    no_curso = fields.Str(attribute="curso.nome", dump_only=True)
    co_area = fields.Int(attribute="curso.codigo_area", dump_only=True)
    no_area = fields.Str(attribute="curso.nome_area", dump_only=True)
    ano_censo = fields.Int(dump_only=True)
    quantidade_cursos = fields.Int(dump_only=True)
    quantidade_matriculas = fields.Int(dump_only=True)


class InstituicaoCursoCreateSchema(Schema):
    co_curso = fields.Int(required=True)
    ano_censo = fields.Int(load_default=ANO_CENSO_PADRAO,
                           validate=validate.Range(min=0))
    quantidade_cursos = fields.Int(load_default=None, allow_none=True,
                                   validate=validate.Range(min=0))
    quantidade_matriculas = fields.Int(load_default=None, allow_none=True,
                                       validate=validate.Range(min=0))


class InstituicaoCursoUpdateSchema(Schema):
    quantidade_cursos = fields.Int(required=True, allow_none=True,
                                   validate=validate.Range(min=0))
    quantidade_matriculas = fields.Int(required=True, allow_none=True,
                                       validate=validate.Range(min=0))
