from helpers.logger import logger

from repositories.InstituicaoEnsinoRepository import InstituicaoEnsinoRepository
from repositories.LocalidadeRepository import LocalidadeRepository
from services.excecoes import NaoEncontradoError


class MunicipioService():
    def __init__(self):
        self.localidadeRepository = LocalidadeRepository()
        self.instituicaoEnsinoRepository = InstituicaoEnsinoRepository()

    def get_resumo(self, id):
        municipio = self.localidadeRepository.getMunicipio(id)
        if municipio is None:
            raise NaoEncontradoError(f"Município {id} não encontrado")

        logger.info(
            f"Resumo do município {municipio.no_municipio} ({municipio.co_municipio})")
        return self.instituicaoEnsinoRepository.getResumoPorMunicipio(
            municipio.co_municipio)
