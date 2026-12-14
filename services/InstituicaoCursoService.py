from helpers.logger import logger

from repositories.InstituicaoEnsinoRepository import InstituicaoEnsinoRepository
from repositories.InstituicaoCursoRepository import InstituicaoCursoRepository
from services.excecoes import NaoEncontradoError, ConflitoError


class InstituicaoCursoService():
    def __init__(self):
        self.instituicaoEnsinoRepository = InstituicaoEnsinoRepository()
        self.instituicaoCursoRepository = InstituicaoCursoRepository()

    def _validar_instituicao(self, instituicao_id):
        if self.instituicaoEnsinoRepository.getInstituicao(instituicao_id) is None:
            raise NaoEncontradoError("Instituição de ensino não encontrada")

    def _get_vinculo(self, instituicao_id, vinculo_id):
        self._validar_instituicao(instituicao_id)
        vinculo = self.instituicaoCursoRepository.getVinculo(instituicao_id, vinculo_id)
        if vinculo is None:
            raise NaoEncontradoError("Curso não encontrado na instituição de ensino")
        return vinculo

    def get_all(self, instituicao_id):
        self._validar_instituicao(instituicao_id)
        logger.info(f"Listando cursos da instituição {instituicao_id}")
        return self.instituicaoCursoRepository.getCursosByInstituicao(instituicao_id)

    def get_by_id(self, instituicao_id, vinculo_id):
        return self._get_vinculo(instituicao_id, vinculo_id)

    def create(self, instituicao_id, data):
        self._validar_instituicao(instituicao_id)

        curso = self.instituicaoCursoRepository.getCursoByCodigo(data["co_curso"])
        if curso is None:
            raise NaoEncontradoError(f"Curso {data['co_curso']} não encontrado")

        if self.instituicaoCursoRepository.existeVinculo(
                instituicao_id, curso.id, data["ano_censo"]):
            raise ConflitoError("Curso já cadastrado na instituição para o ano informado")

        logger.info(f"Cadastrando curso {curso.co_curso} na instituição {instituicao_id}")
        return self.instituicaoCursoRepository.inserirVinculo(instituicao_id, curso, data)

    def update(self, instituicao_id, vinculo_id, data):
        vinculo = self._get_vinculo(instituicao_id, vinculo_id)
        logger.info(f"Atualizando curso {vinculo_id} da instituição {instituicao_id}")
        return self.instituicaoCursoRepository.atualizarVinculo(vinculo, data)

    def delete(self, instituicao_id, vinculo_id):
        vinculo = self._get_vinculo(instituicao_id, vinculo_id)
        logger.info(f"Removendo curso {vinculo_id} da instituição {instituicao_id}")
        self.instituicaoCursoRepository.removerVinculo(vinculo)
