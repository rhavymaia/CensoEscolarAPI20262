from flask_restful import Resource
from sqlalchemy.exc import SQLAlchemyError as DatabaseError

from helpers.logger import logger
from models.indicadores import ResumoMunicipioSchema
from services.MunicipioService import MunicipioService
from services.excecoes import NaoEncontradoError

resumoSchema = ResumoMunicipioSchema()


class MunicipioResumoResource(Resource):
    def get(self, id):
        try:
            resumo = MunicipioService().get_resumo(id)
            return resumoSchema.dump(resumo), 200
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except DatabaseError:
            logger.exception("Erro ao consultar resumo do município")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500
