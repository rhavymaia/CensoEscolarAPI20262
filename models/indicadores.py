from marshmallow import Schema, fields, EXCLUDE


class IndicadoresQuerySchema(Schema):
    class Meta:
        unknown = EXCLUDE

    co_uf = fields.Int(required=True)


class IndicadoresSchema(Schema):
    qt_instituicao_ensino = fields.Int()
    qt_internet = fields.Int()
    qt_biblioteca = fields.Int()
    qt_lab_informatica = fields.Int()
    qt_quadra_esportes = fields.Int()
    qt_acessibilidade = fields.Int()
    qt_agua_potavel = fields.Int()
    qt_esgoto = fields.Int()


class ResumoMunicipioSchema(Schema):
    qt_instituicao_ensino = fields.Int()
    qt_matricula = fields.Int()
