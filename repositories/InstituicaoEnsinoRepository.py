from sqlalchemy import select, func
from sqlalchemy.exc import SQLAlchemyError

from helpers.database import db
from models import InstituicaoEnsino


CAMPOS_EDITAVEIS = (
    "no_entidade", "co_entidade", "no_uf", "sg_uf", "co_uf", "no_municipio",
    "co_municipio", "nu_ano_censo", "qt_mat_bas", "qt_mat_inf", "qt_mat_fund",
    "qt_mat_med", "qt_mat_prof", "qt_mat_eja", "qt_mat_esp",
    "in_internet", "in_biblioteca", "in_laboratorio_informatica",
    "in_quadra_esportes", "in_acessibilidade_inexistente", "in_agua_potavel",
    "in_esgoto_inexistente"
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

    def getIndicadoresPorUf(self, co_uf):
        """Conta as instituições (ativas) da UF que possuem cada indicador.

        Colunas "_inexistente" são invertidas: possui = valor False.
        Valores NULL (não informados) não são contabilizados.
        """
        ie = InstituicaoEnsino

        def possui(coluna):
            return func.count().filter(coluna.is_(True))

        def nao_inexistente(coluna):
            return func.count().filter(coluna.is_(False))

        stmt = (
            select(
                func.count().label("qt_instituicao_ensino"),
                possui(ie.in_internet).label("qt_internet"),
                possui(ie.in_biblioteca).label("qt_biblioteca"),
                possui(ie.in_laboratorio_informatica).label("qt_lab_informatica"),
                possui(ie.in_quadra_esportes).label("qt_quadra_esportes"),
                nao_inexistente(ie.in_acessibilidade_inexistente).label("qt_acessibilidade"),
                possui(ie.in_agua_potavel).label("qt_agua_potavel"),
                nao_inexistente(ie.in_esgoto_inexistente).label("qt_esgoto"),
            )
            .where(ie.co_uf == co_uf, ie.deleted_at.is_(None))
        )
        return dict(db.session.execute(stmt).mappings().one())

    def getResumoPorMunicipio(self, co_municipio):
        stmt = (
            select(
                func.count(InstituicaoEnsino.id).label("qt_instituicao_ensino"),
                func.coalesce(func.sum(InstituicaoEnsino.qt_mat_bas), 0).label("qt_matricula"),
            )
            .where(InstituicaoEnsino.co_municipio == co_municipio,
                   InstituicaoEnsino.deleted_at.is_(None))
        )
        return dict(db.session.execute(stmt).mappings().one())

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
                if campo in data:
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
