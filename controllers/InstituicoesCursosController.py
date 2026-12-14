from flask import request
from flask_restful import Resource
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError as DatabaseError

from helpers.logger import logger
from models.instituicaocurso import (
    InstituicaoCursoSchema, InstituicaoCursoCreateSchema, InstituicaoCursoUpdateSchema)
from services.InstituicaoCursoService import InstituicaoCursoService
from services.excecoes import NaoEncontradoError, ConflitoError

cursoSchema = InstituicaoCursoSchema()
cursosSchema = InstituicaoCursoSchema(many=True)
cursoCreateSchema = InstituicaoCursoCreateSchema()
cursoUpdateSchema = InstituicaoCursoUpdateSchema()


class InstituicoesCursosController(Resource):
    def get(self, id):
        try:
            cursos = InstituicaoCursoService().get_all(id)
            return cursosSchema.dump(cursos), 200
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except DatabaseError:
            logger.exception("Erro ao listar cursos")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500

    def post(self, id):
        try:
            data = cursoCreateSchema.load(request.get_json(silent=True) or {})
            vinculo = InstituicaoCursoService().create(id, data)
            return cursoSchema.dump(vinculo), 201
        except ValidationError as err:
            return {"erro": "Dados inválidos", "campos": err.messages}, 400
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except ConflitoError as err:
            return {"mensagem": str(err)}, 409
        except DatabaseError:
            logger.exception("Erro ao cadastrar curso")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500


class InstituicaoCursoController(Resource):
    def get(self, id, curso_id):
        try:
            vinculo = InstituicaoCursoService().get_by_id(id, curso_id)
            return cursoSchema.dump(vinculo), 200
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except DatabaseError:
            logger.exception("Erro ao consultar curso")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500

    def put(self, id, curso_id):
        try:
            data = cursoUpdateSchema.load(request.get_json(silent=True) or {})
            vinculo = InstituicaoCursoService().update(id, curso_id, data)
            return cursoSchema.dump(vinculo), 200
        except ValidationError as err:
            return {"erro": "Dados inválidos", "campos": err.messages}, 400
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except DatabaseError:
            logger.exception("Erro ao atualizar curso")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500

    def delete(self, id, curso_id):
        try:
            InstituicaoCursoService().delete(id, curso_id)
            return "", 204
        except NaoEncontradoError as err:
            return {"mensagem": str(err)}, 404
        except DatabaseError:
            logger.exception("Erro ao remover curso")
            return {"mensagem": "Problema ao estabelecer a conexão"}, 500
