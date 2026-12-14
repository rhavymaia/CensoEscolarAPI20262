from flask import request
from flask_restful import Resource
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError as DatabaseError

from helpers.logger import logger
from models.indicadores import IndicadoresQuerySchema, IndicadoresSchema
from services.InstituicaoEnsinoService import InstituicaoEnsinoService
from services.excecoes import NaoEncontradoError

indicadoresQuerySchema = IndicadoresQuerySchema()
indicadoresSchema = IndicadoresSchema()


class IndicadoresResource(Resource):
    def get(self):
        try:
            params = indicadoresQuerySchema.load(request.args)
            indicadores = InstituicaoEnsinoService().get_indicadores(params["co_uf"])
            return indicadoresSchema.dump(indicadores), 200
        except ValidationError as err:
            return {"erro": "Parâmetros inválidos", "campos": err.messages}, 400
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except DatabaseError:
            logger.exception("Erro ao consultar indicadores")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500
