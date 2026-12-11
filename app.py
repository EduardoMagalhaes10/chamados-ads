from pathlib import Path

from flask import Flask, request
from flasgger import Swagger

from db import get_db, init_app

# criando a aplicação flask, ou seja, nossa API
app = Flask(__name__)
app.json.ensure_ascii = False  # acentos corretos no JSON

# criar uma pasta para salvar o banco de dados
Path(app.instance_path).mkdir(parents=True, exist_ok=True)
# colocar o nome dessa pasta + arquivo de bd no config["DATABASE"]
app.config["DATABASE"] = str(Path(app.instance_path) / "chamados.sqlite")
# iniciar a nossa aplicação registrando o banco de dados
init_app(app)

# criar a interface da documentação da nossa API
template = {
    "swagger": "2.0",
    "info": {
        "title": "API de Chamados",
        "description": "API de chamados de suporte com persistência em SQLite.",
        "version": "2.0.0",
    },
    "definitions": {
        "Chamado": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "titulo": {"type": "string", "example": "Computador não liga"},
                "descricao": {"type": "string", "example": "O computador da sala 3 não liga."},
                "solicitante": {"type": "string", "example": "Maria Silva"},
                "prioridade": {"type": "string", "example": "alta"},
                "status": {"type": "string", "example": "aberto"},
            },
        },
        "Erro": {
            "type": "object",
            "properties": {
                "mensagem": {"type": "string", "example": "Chamado não encontrado"}
            },
        },
    },
}

swagger = Swagger(app, template=template)  # /apidocs/ e /apispec_1.json

CAMPOS_CADASTRO = ("titulo", "descricao", "solicitante", "prioridade")
CAMPOS_ATUALIZACAO = ("titulo", "descricao", "solicitante", "prioridade", "status")


def validar_dados(dados, campos):
    """Retorna uma mensagem de erro ou None se os dados forem válidos."""
    if not isinstance(dados, dict):
        return "Envie um JSON válido no corpo da requisição"
    faltando = [
        campo for campo in campos
        if not isinstance(dados.get(campo), str) or not dados.get(campo).strip()
    ]
    if faltando:
        return "Campos obrigatórios ausentes ou vazios: " + ", ".join(faltando)
    return None


def buscar_chamado(chamado_id):
    """Consulta um chamado no banco pelo ID (retorna None se não existir)."""
    db = get_db()
    return db.execute(
        "SELECT * FROM chamados WHERE id = ?",
        (chamado_id,),
    ).fetchone()


@app.get("/")
def inicio():
    """Rota inicial da aplicação
    Verifica se a API está em funcionamento.
    ---
    tags:
      - Geral
    responses:
      200:
        description: API em funcionamento
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: API de chamados em funcionamento
    """
    return {"mensagem": "API de chamados em funcionamento"}


@app.post("/chamados")
def create_chamado():
    """Cadastrar um chamado
    Grava um novo chamado no SQLite. O ID é gerado pelo banco e o status inicial é "aberto".
    ---
    tags:
      - Chamados
    consumes:
      - application/json
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - titulo
            - descricao
            - solicitante
            - prioridade
          properties:
            titulo:
              type: string
              example: Computador não liga
            descricao:
              type: string
              example: O computador da sala 3 não liga após queda de energia.
            solicitante:
              type: string
              example: Maria Silva
            prioridade:
              type: string
              example: alta
    responses:
      201:
        description: Chamado criado com sucesso
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: JSON inválido ou campos obrigatórios ausentes/vazios
        schema:
          $ref: '#/definitions/Erro'
    """
    dados = request.get_json(silent=True)
    erro = validar_dados(dados, CAMPOS_CADASTRO)
    if erro:
        return {"mensagem": erro}, 400

    db = get_db()
    with db:  # confirma (commit) ao sair sem erro; desfaz (rollback) em caso de exceção
        cursor = db.execute(
            "INSERT INTO chamados (titulo, descricao, solicitante, prioridade) "
            "VALUES (?, ?, ?, ?)",
            (
                dados["titulo"].strip(),
                dados["descricao"].strip(),
                dados["solicitante"].strip(),
                dados["prioridade"].strip(),
            ),
        )

    chamado = buscar_chamado(cursor.lastrowid)
    return dict(chamado), 201


@app.get("/chamados")
def get_chamados():
    """Listar todos os chamados
    Consulta o banco e retorna um array com os chamados, ordenados pelo ID. Sem registros, retorna [].
    ---
    tags:
      - Chamados
    responses:
      200:
        description: Lista de chamados (pode ser vazia)
        schema:
          type: array
          items:
            $ref: '#/definitions/Chamado'
    """
    db = get_db()
    linhas = db.execute("SELECT * FROM chamados ORDER BY id").fetchall()
    return [dict(linha) for linha in linhas], 200


@app.get("/chamados/<int:chamado_id>")
def get_chamado_by_id(chamado_id):
    """Consultar um chamado pelo ID
    Retorna o chamado correspondente ao ID informado.
    ---
    tags:
      - Chamados
    parameters:
      - name: chamado_id
        in: path
        type: integer
        required: true
        description: ID do chamado
        example: 1
    responses:
      200:
        description: Chamado encontrado
        schema:
          $ref: '#/definitions/Chamado'
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return {"mensagem": "Chamado não encontrado"}, 404
    return dict(chamado), 200


@app.put("/chamados/<int:chamado_id>")
def update_chamado(chamado_id):
    """Atualizar um chamado
    Atualiza título, descrição, solicitante, prioridade e status no banco, preservando o ID.
    ---
    tags:
      - Chamados
    consumes:
      - application/json
    parameters:
      - name: chamado_id
        in: path
        type: integer
        required: true
        description: ID do chamado
        example: 1
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - titulo
            - descricao
            - solicitante
            - prioridade
            - status
          properties:
            titulo:
              type: string
              example: Computador não liga (atualizado)
            descricao:
              type: string
              example: Fonte de alimentação com defeito.
            solicitante:
              type: string
              example: Maria Silva
            prioridade:
              type: string
              example: média
            status:
              type: string
              example: em andamento
    responses:
      200:
        description: Chamado atualizado com sucesso
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: JSON inválido ou campos obrigatórios ausentes/vazios
        schema:
          $ref: '#/definitions/Erro'
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    # 1 - Localizar o chamado que o cliente quer editar
    if buscar_chamado(chamado_id) is None:
        return {"mensagem": "Chamado não encontrado"}, 404

    # 2 - Validar os dados enviados pelo cliente
    dados = request.get_json(silent=True)
    erro = validar_dados(dados, CAMPOS_ATUALIZACAO)
    if erro:
        return {"mensagem": erro}, 400

    # 3 - Atualizar no banco somente o chamado do ID informado (o id nunca muda)
    db = get_db()
    with db:
        db.execute(
            "UPDATE chamados "
            "SET titulo = ?, descricao = ?, solicitante = ?, prioridade = ?, status = ? "
            "WHERE id = ?",
            (
                dados["titulo"].strip(),
                dados["descricao"].strip(),
                dados["solicitante"].strip(),
                dados["prioridade"].strip(),
                dados["status"].strip(),
                chamado_id,
            ),
        )

    # 4 - Retornar o chamado atualizado
    return dict(buscar_chamado(chamado_id)), 200


@app.delete("/chamados/<int:chamado_id>")
def delete_chamado(chamado_id):
    """Excluir um chamado
    Remove do banco o chamado correspondente ao ID informado. Não retorna corpo.
    ---
    tags:
      - Chamados
    parameters:
      - name: chamado_id
        in: path
        type: integer
        required: true
        description: ID do chamado
        example: 1
    responses:
      204:
        description: Chamado excluído com sucesso (sem corpo)
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    if buscar_chamado(chamado_id) is None:
        return {"mensagem": "Chamado não encontrado"}, 404

    db = get_db()
    with db:
        db.execute("DELETE FROM chamados WHERE id = ?", (chamado_id,))

    return "", 204
