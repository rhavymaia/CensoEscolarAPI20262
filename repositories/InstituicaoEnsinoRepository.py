from sqlalchemy import select, func
from sqlalchemy.exc import SQLAlchemyError

from helpers.database import db
from models.instituicaoensino import InstituicaoEnsino
from models.curso import CursoTecnico
from models.instituicaocurso import InstituicaoCurso


CAMPOS_EDITAVEIS = (
    "no_entidade", "co_entidade", "no_uf", "sg_uf", "co_uf", "no_municipio",
    "co_municipio", "nu_ano_censo", "qt_mat_bas", "qt_mat_inf", "qt_mat_fund",
    "qt_mat_med", "qt_mat_prof", "qt_mat_eja", "qt_mat_esp"
)


class InstituicaoEnsinoRepository():

    def getInstituicoes(self, limit, offset):
        stmt = (
            select(InstituicaoEnsino)
            .where(InstituicaoEnsino.deleted_at.is_(None))
            .order_by(InstituicaoEnsino.id)
            .limit(limit)
            .offset(offset)
        )
        return db.session.scalars(stmt).all()

    def countInstituicoes(self):
        stmt = (
            select(func.count(InstituicaoEnsino.id))
            .where(InstituicaoEnsino.deleted_at.is_(None))
        )
        return db.session.scalar(stmt)

    def getInstituicao(self, id):
        stmt = (
            select(InstituicaoEnsino)
            .where(InstituicaoEnsino.id == id, InstituicaoEnsino.deleted_at.is_(None))
        )
        return db.session.scalars(stmt).first()

    def getCursosByInstituicaoEnsino(codigo_inep: int, id: int):
        stmt = (
            select(CursoTecnico)
            .join(CursoTecnico.instituicoes)
            .join(InstituicaoCurso.instituicao)
            .where(InstituicaoEnsino.codigo_inep == codigo_inep)
            .where(InstituicaoEnsino.id == id)
            .where(InstituicaoCurso.ano_censo == 2025)
        )
        cursos = db.session.scalars(stmt).all()
        return cursos

    def inserirInstituicao(self, data):
        try:
            instituicao = InstituicaoEnsino(**data)
            db.session.add(instituicao)
            db.session.commit()
            return instituicao
        except SQLAlchemyError:
            db.session.rollback()
            raise

    def atualizarInstituicao(self, id, data):
        try:
            instituicao = self.getInstituicao(id)

            if instituicao is None:
                return None

            for campo in CAMPOS_EDITAVEIS:
                setattr(instituicao, campo, data[campo])

            db.session.commit()
            return instituicao
        except SQLAlchemyError:
            db.session.rollback()
            raise

    def softDeleteInstituicao(self, id):
        try:
            instituicao = self.getInstituicao(id)

            if instituicao is None:
                return False

            instituicao.deleted_at = func.current_timestamp()
            db.session.commit()
            return True
        except SQLAlchemyError:
            db.session.rollback()
            raise
