# Importa os models mapeados para que os relacionamentos declarados por nome
# (strings) sejam resolvidos pelo SQLAlchemy, sem import circular.
from models.instituicaoensino import InstituicaoEnsino  # noqa: F401
from models.curso import CursoTecnico  # noqa: F401
from models.instituicaocurso import InstituicaoCurso  # noqa: F401
from models.localidade import Uf, Municipio  # noqa: F401
