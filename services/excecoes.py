class NaoEncontradoError(Exception):
    """Recurso não encontrado (HTTP 404)."""


class ConflitoError(Exception):
    """Recurso já existente (HTTP 409)."""
