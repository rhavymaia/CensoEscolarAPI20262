from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from typing import List
from sqlalchemy import Integer, String, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# create the app
app = Flask(__name__)
db = SQLAlchemy(model_class=Base)

# configure the SQLite database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
# app.config['SQLALCHEMY_DATABASE_URI'] = f'postgresql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}'
# initialize the app with the extension
db.init_app(app)


class User(db.Model):

    __tablename__ = "tb_user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column("no_email", String(), nullable=False)

    addresses: Mapped[List["Address"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def __init__(self, username, email, id=None):
        super().__init__()


class Address(db.Model):
    __tablename__ = "tb_address"

    id: Mapped[int] = mapped_column(primary_key=True)
    email_address: Mapped[str]
    user_id: Mapped[int] = mapped_column(ForeignKey("tb_user.id"))

    user: Mapped["User"] = relationship(back_populates="addresses")


class InstituicaoEnsino(db.Model):
    __tablename__ = "tb_instituicao_ensino"

    id: Mapped[int] = mapped_column(primary_key=True)

    codigo_inep: Mapped[int] = mapped_column(Integer)

    nome: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    cursos: Mapped[list["InstituicaoCurso"]] = relationship(
        back_populates="instituicao"
    )


class CursoTecnico(db.Model):
    __tablename__ = "tb_curso_tecnico"

    id: Mapped[int] = mapped_column(primary_key=True)

    co_curso: Mapped[int] = mapped_column()

    nome: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    codigo_area: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    nome_area: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True
    )

    instituicoes: Mapped[list["InstituicaoCurso"]] = relationship(
        back_populates="curso"
    )


class InstituicaoCurso(db.Model):
    __tablename__ = "tb_instituicao_curso"

    id: Mapped[int] = mapped_column(primary_key=True)

    instituicao_ensino_id: Mapped[int] = mapped_column(
        ForeignKey("tb_instituicao_ensino.id"),
        nullable=False
    )

    curso_id: Mapped[int] = mapped_column(
        ForeignKey("tb_curso_tecnico.id"),
        nullable=False
    )

    ano_censo: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    quantidade_cursos: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    quantidade_matriculas: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    instituicao: Mapped["InstituicaoEnsino"] = relationship(
        back_populates="cursos"
    )

    curso: Mapped["CursoTecnico"] = relationship(
        back_populates="instituicoes"
    )


with app.app_context():
    db.create_all()


def listar_cursos_por_instituicao_query(codigo_inep: int):
    return db.session.query(CursoTecnico).join(
        InstituicaoCurso,
        InstituicaoCurso.codigo_curso == CursoTecnico.codigo
    ).filter(
        InstituicaoCurso.codigo_instituicao == codigo_inep,
        InstituicaoCurso.ano_censo == 2025
    ).all()


def listar_cursos_por_instituicao_stmt(codigo_inep: int, id: int):
    stmt = (
        select(CursoTecnico)
        .join(CursoTecnico.instituicoes)
        .join(InstituicaoCurso.instituicao)
        .where(InstituicaoEnsino.codigo_inep == codigo_inep)
        .where(InstituicaoEnsino.id == id)
        .where(InstituicaoCurso.ano_censo == 2025)
    )
    cursos = db.session.scalars(stmt).all()
    return cursos


def listar_cursos_por_instituicao_stmt(codigo_inep: int):
    stmt = (
        select(CursoTecnico)  # select * from tb_curso_tecnico
        .where(
            CursoTecnico.co_curso == 1010
        )  # select * from tb_curso_tecnico where co_curso = 1010
    )


@app.get("/")
def index():
    return "{co_entidade: '20'}", 200


app.run(debug=True)
