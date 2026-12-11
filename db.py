import sqlite3
from pathlib import Path

import click
from flask import current_app, g


# conectar ao banco de dados
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row  # para forçar o sqlite a retornar dicionários
    return g.db


# fechar o banco dados
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# executar as DDL
@click.command("init-db")
def init_db_command():
    # lê o conteúdo do schema.sql
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    # conecta no db
    db = get_db()
    # executa o conteúdo do schema.sql (CREATE TABLE IF NOT EXISTS: não apaga registros)
    db.executescript(schema)
    db.commit()
    click.echo("Banco de dados inicializado.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)  # adicionar um comando para que seja possível iniciar o bd pelo CLI
