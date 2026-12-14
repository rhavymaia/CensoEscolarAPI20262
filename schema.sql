CREATE TABLE IF NOT EXISTS tb_instituicao_ensino (
    id SERIAL PRIMARY KEY,
    no_entidade VARCHAR(255) NOT NULL,
    co_entidade VARCHAR(20) NOT NULL,
    no_uf VARCHAR(255) NOT NULL,
    sg_uf CHAR(2) NOT NULL,
    co_uf INTEGER NOT NULL,
    no_municipio VARCHAR(255) NOT NULL,
    co_municipio INTEGER NOT NULL,
    nu_ano_censo INTEGER NOT NULL,
    qt_mat_bas INTEGER NOT NULL,
    qt_mat_inf INTEGER NOT NULL,
    qt_mat_fund INTEGER NOT NULL,
    qt_mat_med INTEGER NOT NULL,
    qt_mat_prof INTEGER NOT NULL,
    qt_mat_eja INTEGER NOT NULL,
    qt_mat_esp INTEGER NOT NULL,
    -- Indicadores de infraestrutura
    in_internet BOOLEAN NULL,
    in_biblioteca BOOLEAN NULL,
    in_laboratorio_informatica BOOLEAN NULL,
    in_quadra_esportes BOOLEAN NULL,
    in_acessibilidade_inexistente BOOLEAN NULL,
    in_agua_potavel BOOLEAN NULL,
    in_esgoto_inexistente BOOLEAN NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

CREATE INDEX IF NOT EXISTS ix_instituicao_ensino_co_uf ON tb_instituicao_ensino (co_uf);
CREATE INDEX IF NOT EXISTS ix_instituicao_ensino_co_municipio ON tb_instituicao_ensino (co_municipio);
CREATE INDEX IF NOT EXISTS ix_instituicao_ensino_co_entidade ON tb_instituicao_ensino (co_entidade);

CREATE TABLE IF NOT EXISTS tb_curso_tecnico (
    id SERIAL PRIMARY KEY,
    co_curso INTEGER NOT NULL,
    nome VARCHAR(200) NOT NULL,
    codigo_area INTEGER NULL,
    nome_area VARCHAR(200) NULL,
    CONSTRAINT uk_curso_tecnico_co_curso UNIQUE (co_curso)
);

CREATE TABLE IF NOT EXISTS tb_instituicao_curso (
    id SERIAL PRIMARY KEY,
    instituicao_ensino_id INTEGER NOT NULL REFERENCES tb_instituicao_ensino (id),
    curso_id INTEGER NOT NULL REFERENCES tb_curso_tecnico (id),
    ano_censo INTEGER NOT NULL,
    quantidade_cursos INTEGER NULL,
    quantidade_matriculas INTEGER NULL,
    CONSTRAINT uk_instituicao_curso_ano UNIQUE (instituicao_ensino_id, curso_id, ano_censo)
);

CREATE INDEX IF NOT EXISTS ix_instituicao_curso_instituicao ON tb_instituicao_curso (instituicao_ensino_id);

CREATE TABLE IF NOT EXISTS tb_usuario (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    cpf VARCHAR(11) NOT NULL UNIQUE,
    nascimento DATE,
    email VARCHAR(255)
);
