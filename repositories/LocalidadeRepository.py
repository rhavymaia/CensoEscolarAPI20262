from sqlalchemy import select

from helpers.database import db
from models import Uf, Municipio


class LocalidadeRepository():

    def getUfByCodigo(self, co_uf):
        return db.session.scalars(select(Uf).where(Uf.co_uf == co_uf)).first()

    def getMunicipio(self, id):
        return db.session.get(Municipio, id)
