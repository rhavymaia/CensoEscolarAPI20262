from flask_restful import Api

from controllers.IndexController import IndexResource, HealthResource
from controllers.IntituicaoEnsinoController import InstituicoesResource, InstituicaoResource
from controllers.InstituicoesCursosController import (
    InstituicoesCursosController, InstituicaoCursoController)
from controllers.IndicadoresController import IndicadoresResource
from controllers.MunicipioController import MunicipioResumoResource


api = Api(prefix='/v1')
api.add_resource(IndexResource, "/")
api.add_resource(HealthResource, "/health")

# RF01
api.add_resource(InstituicoesResource, "/instituicoesensino")
api.add_resource(InstituicaoResource, "/instituicoesensino/<int:id>")

# RF02
api.add_resource(InstituicoesCursosController,
                 "/instituicoesensino/<int:id>/cursos")
api.add_resource(InstituicaoCursoController,
                 "/instituicoesensino/<int:id>/cursos/<int:curso_id>")

# RF03
api.add_resource(IndicadoresResource, "/instituicoesensino/indicadores")

# RF04
api.add_resource(MunicipioResumoResource, "/municipios/<int:id>/resumo")
