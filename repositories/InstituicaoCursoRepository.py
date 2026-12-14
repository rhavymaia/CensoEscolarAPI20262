from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload

from helpers.database import db
from models import CursoTecnico, InstituicaoCurso


class InstituicaoCursoRepository():

    def getCursosByInstituicao(self, instituicao_id):
        stmt = (
            select(InstituicaoCurso)
            .options(joinedload(InstituicaoCurso.curso))
            .join(InstituicaoCurso.curso)
            .where(InstituicaoCurso.instituicao_ensino_id == instituicao_id)
            .order_by(CursoTecnico.nome)
        )
        return db.session.scalars(stmt).all()

    def getVinculo(self, instituicao_id, vinculo_id):
        stmt = (
            select(InstituicaoCurso)
            .options(joinedload(InstituicaoCurso.curso))
            .where(InstituicaoCurso.id == vinculo_id,
                   InstituicaoCurso.instituicao_ensino_id == instituicao_id)
        )
        return db.session.scalars(stmt).first()

    def existeVinculo(self, instituicao_id, curso_id, ano_censo):
        stmt = (
            select(InstituicaoCurso.id)
            .where(InstituicaoCurso.instituicao_ensino_id == instituicao_id,
                   InstituicaoCurso.curso_id == curso_id,
                   InstituicaoCurso.ano_censo == ano_censo)
        )
        return db.session.scalar(stmt) is not None

    def getCursoByCodigo(self, co_curso):
        stmt = select(CursoTecnico).where(CursoTecnico.co_curso == co_curso)
        return db.session.scalars(stmt).first()

    def inserirVinculo(self, instituicao_id, curso, data):
        try:
            vinculo = InstituicaoCurso(
                instituicao_ensino_id=instituicao_id,
                curso_id=curso.id,
                ano_censo=data["ano_censo"],
                quantidade_cursos=data.get("quantidade_cursos"),
                quantidade_matriculas=data.get("quantidade_matriculas"),
            )
            db.session.add(vinculo)
            db.session.commit()
            return vinculo
        except SQLAlchemyError:
            db.session.rollback()
            raise

    def atualizarVinculo(self, vinculo, data):
        try:
            vinculo.quantidade_cursos = data["quantidade_cursos"]
            vinculo.quantidade_matriculas = data["quantidade_matriculas"]
            db.session.commit()
            return vinculo
        except SQLAlchemyError:
            db.session.rollback()
            raise

    def removerVinculo(self, vinculo):
        try:
            db.session.delete(vinculo)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            raise
