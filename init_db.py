import csv
import io
import os
import sys
import zipfile
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import insert, select, text

from helpers.application import app
from helpers.database import db
from helpers.file.json import read
from helpers.logger import logger
from models import InstituicaoEnsino, CursoTecnico, InstituicaoCurso

ANO_CENSO = 2025
TAMANHO_LOTE = 5000

# Nordeste e Sudeste
UFS_PERMITIDAS = {
    "MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA",
    "MG", "ES", "RJ", "SP",
}

ARQUIVO_ESCOLA = "Tabela_Escola_2025_V2.csv"
ARQUIVO_MATRICULA = "Tabela_Matricula_2025_V2.csv"
ARQUIVO_CURSO_TECNICO = "Tabela_Curso_Tecnico_2025_V2.csv"

# Tabela_Matricula -> tb_instituicao_ensino
COLUNAS_MATRICULA = {
    "NO_ENTIDADE": "no_entidade",
    "CO_ENTIDADE": "co_entidade",
    "NO_UF": "no_uf",
    "SG_UF": "sg_uf",
    "CO_UF": "co_uf",
    "NO_MUNICIPIO": "no_municipio",
    "CO_MUNICIPIO": "co_municipio",
    "NU_ANO_CENSO": "nu_ano_censo",
    "QT_MAT_BAS": "qt_mat_bas",
    "QT_MAT_INF": "qt_mat_inf",
    "QT_MAT_FUND": "qt_mat_fund",
    "QT_MAT_MED": "qt_mat_med",
    "QT_MAT_PROF": "qt_mat_prof",
    "QT_MAT_EJA": "qt_mat_eja",
    "QT_MAT_ESP": "qt_mat_esp",
}
COLUNAS_INTEIRAS = {"co_uf", "co_municipio", "nu_ano_censo"}

# Tabela_Escola -> indicadores de infraestrutura
COLUNAS_INFRAESTRUTURA = {
    "IN_INTERNET": "in_internet",
    "IN_BIBLIOTECA": "in_biblioteca",
    "IN_LABORATORIO_INFORMATICA": "in_laboratorio_informatica",
    "IN_QUADRA_ESPORTES": "in_quadra_esportes",
    "IN_ACESSIBILIDADE_INEXISTENTE": "in_acessibilidade_inexistente",
    "IN_AGUA_POTAVEL": "in_agua_potavel",
    "IN_ESGOTO_INEXISTENTE": "in_esgoto_inexistente",
}


def para_int(valor, padrao=None):
    valor = (valor or "").strip()
    return int(float(valor)) if valor else padrao


def para_bool(valor):
    valor = (valor or "").strip()
    if valor == "":
        return None
    return valor == "1"


class Microdados:
    def __init__(self, caminho):
        self.caminho = Path(caminho)
        self.zip = zipfile.ZipFile(
            self.caminho) if self.caminho.is_file() else None

    @contextmanager
    def abrir(self, nome_arquivo):
        if self.zip:
            membro = next((n for n in self.zip.namelist()
                           if n.endswith("/" + nome_arquivo)), None)
            if membro is None:
                raise FileNotFoundError(
                    f"{nome_arquivo} não encontrado em {self.caminho}")
            with self.zip.open(membro) as binario:
                yield io.TextIOWrapper(binario, encoding="latin1", newline="")
        else:
            with open(self.caminho / nome_arquivo, encoding="latin1", newline="") as arquivo:
                yield arquivo

    def linhas(self, nome_arquivo):
        """Linhas do CSV filtradas pelas UFs permitidas."""
        with self.abrir(nome_arquivo) as arquivo:
            for linha in csv.DictReader(arquivo, delimiter=";"):
                if linha["SG_UF"] in UFS_PERMITIDAS:
                    yield linha


def executar_script(caminho):
    conexao = db.engine.raw_connection()
    try:
        with conexao.cursor() as cursor, open(caminho, encoding="utf-8") as arquivo:
            cursor.execute(arquivo.read())
        conexao.commit()
    finally:
        conexao.close()


def recriar_tabelas():
    logger.info("Removendo tabelas existentes")
    with db.engine.begin() as conexao:
        conexao.execute(text("""
            DROP TABLE IF EXISTS tb_instituicao_curso;
            DROP TABLE IF EXISTS tb_curso_tecnico;
            DROP TABLE IF EXISTS tb_instituicao_ensino;
        """))

    logger.info("Criando tb_uf e tb_municipio (dataset/uf_municipio_ibge.sql)")
    executar_script("dataset/uf_municipio_ibge.sql")

    logger.info("Criando tabelas (schema.sql)")
    executar_script("schema.sql")


def inserir_em_lotes(tabela, registros):
    total = 0
    for inicio in range(0, len(registros), TAMANHO_LOTE):
        lote = registros[inicio:inicio + TAMANHO_LOTE]
        db.session.execute(insert(tabela), lote)
        total += len(lote)
    return total


# ---------------------------------------------------------------------------
# Carga dos microdados
# ---------------------------------------------------------------------------
def ler_infraestrutura(microdados):
    logger.info(f"Lendo {ARQUIVO_ESCOLA}")
    infraestrutura = {}
    for linha in microdados.linhas(ARQUIVO_ESCOLA):
        infraestrutura[linha["CO_ENTIDADE"]] = {
            destino: para_bool(linha[origem])
            for origem, destino in COLUNAS_INFRAESTRUTURA.items()
        }
    logger.info(f"{len(infraestrutura)} escolas com dados de infraestrutura")
    return infraestrutura


def carregar_instituicoes(microdados):
    infraestrutura = ler_infraestrutura(microdados)
    vazio = dict.fromkeys(COLUNAS_INFRAESTRUTURA.values())

    logger.info(f"Lendo {ARQUIVO_MATRICULA}")
    registros = []
    vistos = set()
    for linha in microdados.linhas(ARQUIVO_MATRICULA):
        co_entidade = linha["CO_ENTIDADE"]
        if co_entidade in vistos:
            logger.warning(f"CO_ENTIDADE {co_entidade} repetido - ignorado")
            continue
        vistos.add(co_entidade)

        registro = {}
        for origem, destino in COLUNAS_MATRICULA.items():
            valor = linha[origem]
            if destino.startswith("qt_"):
                valor = para_int(valor, 0)
            elif destino in COLUNAS_INTEIRAS:
                valor = para_int(valor)
            registro[destino] = valor
        registro.update(infraestrutura.get(co_entidade, vazio))
        registros.append(registro)

    total = inserir_em_lotes(InstituicaoEnsino.__table__, registros)
    logger.info(f"{total} instituições inseridas")


def carregar_cursos(microdados):
    ids_instituicao = dict(db.session.execute(
        select(InstituicaoEnsino.co_entidade, InstituicaoEnsino.id)).all())

    logger.info(f"Lendo {ARQUIVO_CURSO_TECNICO}")
    catalogo = {}
    vinculos = {}
    for linha in microdados.linhas(ARQUIVO_CURSO_TECNICO):
        co_curso = para_int(linha["CO_CURSO_EDUC_PROFISSIONAL"])
        if co_curso is None:
            continue
        catalogo.setdefault(co_curso, {
            "co_curso": co_curso,
            "nome": linha["NO_CURSO_EDUC_PROFISSIONAL"],
            "codigo_area": para_int(linha["ID_AREA_CURSO_PROFISSIONAL"]),
            "nome_area": linha["NO_AREA_CURSO_PROFISSIONAL"] or None,
        })

        instituicao_id = ids_instituicao.get(linha["CO_ENTIDADE"])
        if instituicao_id is None:
            continue
        chave = (instituicao_id, co_curso)
        qt_curso = para_int(linha["QT_CURSO_TEC"], 0)
        qt_mat = para_int(linha["QT_MAT_CURSO_TEC"], 0)
        if chave in vinculos:
            vinculos[chave][0] += qt_curso
            vinculos[chave][1] += qt_mat
        else:
            vinculos[chave] = [qt_curso, qt_mat]

    inserir_em_lotes(CursoTecnico.__table__, list(catalogo.values()))
    logger.info(f"{len(catalogo)} cursos técnicos inseridos")

    ids_curso = dict(db.session.execute(
        select(CursoTecnico.co_curso, CursoTecnico.id)).all())
    registros = [
        {
            "instituicao_ensino_id": instituicao_id,
            "curso_id": ids_curso[co_curso],
            "ano_censo": ANO_CENSO,
            "quantidade_cursos": qt_curso,
            "quantidade_matriculas": qt_mat,
        }
        for (instituicao_id, co_curso), (qt_curso, qt_mat) in vinculos.items()
    ]
    total = inserir_em_lotes(InstituicaoCurso.__table__, registros)
    logger.info(f"{total} vínculos instituição x curso inseridos")


# ---------------------------------------------------------------------------
# Seed de desenvolvimento (sem microdados)
# ---------------------------------------------------------------------------
def carregar_seed_json():
    logger.warning("Microdados não informados - usando instituicoes.json")
    instituicoes = read("instituicoes.json") or []
    registros = [
        {c: (str(i[c]) if c == "co_entidade" else i[c])
         for c in COLUNAS_MATRICULA.values()}
        for i in instituicoes
        if i.get("sg_uf") in UFS_PERMITIDAS
    ]
    total = inserir_em_lotes(InstituicaoEnsino.__table__, registros)
    logger.info(f"{total} instituições inseridas (seed)")


def main():
    caminho = sys.argv[1] if len(
        sys.argv) > 1 else os.environ.get("CENSO_DADOS")

    with app.app_context():
        recriar_tabelas()
        try:
            if caminho and Path(caminho).exists():
                microdados = Microdados(caminho)
                carregar_instituicoes(microdados)
                carregar_cursos(microdados)
            else:
                if caminho:
                    logger.warning(f"Caminho {caminho} não encontrado")
                carregar_seed_json()
            db.session.commit()
            logger.info("Carga concluída")
        except Exception:
            db.session.rollback()
            logger.exception("Falha na carga - alterações desfeitas")
            raise


if __name__ == "__main__":
    main()
