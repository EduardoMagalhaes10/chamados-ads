from pathlib import Path

from flask import Flask, request
from flasgger import Swagger

from db import get_db, init_app
from validacao_dados import (
    CAMPOS_CADASTRO,
    CAMPOS_EDICAO,
    PRIORIDADES,
    STATUS,
    validar_dados,
)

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
swagger = Swagger(
    app,
    template={
        "swagger": "2.0",
        "info": {
            "title": "API de Chamados",
            "version": "3.0.0",
            "description": "API de chamados de suporte com SQLite e validação de entradas (ADS0021).",
        },
        "definitions": {
            "Chamado": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "example": 1},
                    "titulo": {"type": "string", "example": "Computador não liga"},
                    "descricao": {"type": "string", "example": "O computador da sala 3 não liga."},
                    "solicitante": {"type": "string", "example": "Maria Silva"},
                    "prioridade": {"type": "string", "enum": list(PRIORIDADES), "example": PRIORIDADES[2]},
                    "status": {"type": "string", "enum": list(STATUS), "example": STATUS[0]},
                },
            },
            "Cadastro": {
                "type": "object",
                "required": list(CAMPOS_CADASTRO),
                "additionalProperties": False,
                "properties": {
                    "titulo": {"type": "string", "minLength": 1, "example": "Computador não liga"},
                    "descricao": {"type": "string", "minLength": 1, "example": "O computador da sala 3 não liga após queda de energia."},
                    "solicitante": {"type": "string", "minLength": 1, "example": "Maria Silva"},
                    "prioridade": {"type": "string", "enum": list(PRIORIDADES), "example": PRIORIDADES[2]},
                },
            },
            "Atualizacao": {
                "type": "object",
                "required": list(CAMPOS_EDICAO),
                "additionalProperties": False,
                "properties": {
                    "titulo": {"type": "string", "minLength": 1, "example": "Computador não liga (atualizado)"},
                    "descricao": {"type": "string", "minLength": 1, "example": "Fonte de alimentação com defeito."},
                    "solicitante": {"type": "string", "minLength": 1, "example": "Maria Silva"},
                    "prioridade": {"type": "string", "enum": list(PRIORIDADES), "example": PRIORIDADES[1]},
                    "status": {"type": "string", "enum": list(STATUS), "example": STATUS[1]},
                },
            },
            "ErroValidacao": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "Dados inválidos."},
                    "errors": {
                        "type": "object",
                        "additionalProperties": {"type": "string"},
                        "example": {
                            "titulo": "Campo obrigatório",
                            "prioridade": "Use um dos seguintes valores: baixa, media, alta.",
                        },
                    },
                },
            },
            "ErroNaoEncontrado": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "Chamado não encontrado"},
                },
            },
        },
    },
)

COLUNAS = "id, titulo, descricao, solicitante, prioridade, status"


# ---------- Funções auxiliares ----------
def buscar_chamado(chamado_id):
    linha = get_db().execute(
        f"SELECT {COLUNAS} FROM chamados WHERE id = ?", (chamado_id,)
    ).fetchone()
    return dict(linha) if linha else None


def resposta_nao_encontrado():
    return {"message": "Chamado não encontrado"}, 404


def resposta_dados_invalidos(erros):
    return {"message": "Dados inválidos.", "errors": erros}, 400


# ---------- Rotas ----------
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
    Grava o chamado no banco com status inicial "aberto". O cliente não envia id nem status.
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
          $ref: '#/definitions/Cadastro'
    responses:
      201:
        description: Chamado criado com sucesso
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: Dados inválidos (campo ausente, nulo, de tipo incorreto, vazio, não permitido ou com valor fora da lista)
        schema:
          $ref: '#/definitions/ErroValidacao'
    """
    dados = request.get_json(silent=True)
    erros = validar_dados(dados, CAMPOS_CADASTRO)
    if erros:
        return resposta_dados_invalidos(erros)

    db = get_db()
    with db:  # confirma (commit) ao sair sem erro; desfaz (rollback) em caso de exceção
        cursor = db.execute(
            "INSERT INTO chamados (titulo, descricao, solicitante, prioridade) "
            "VALUES (?, ?, ?, ?)",
            (
                dados["titulo"].strip(),
                dados["descricao"].strip(),
                dados["solicitante"].strip(),
                dados["prioridade"],
            ),
        )
    return buscar_chamado(cursor.lastrowid), 201


@app.get("/chamados")
def get_chamados():
    """Listar todos os chamados
    Consulta o banco e retorna um array com os chamados. Sem registros, retorna [].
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
    linhas = get_db().execute(f"SELECT {COLUNAS} FROM chamados ORDER BY id").fetchall()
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
          $ref: '#/definitions/ErroNaoEncontrado'
    """
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return resposta_nao_encontrado()
    return chamado, 200


@app.put("/chamados/<int:chamado_id>")
def update_chamado(chamado_id):
    """Atualizar um chamado
    Atualiza titulo, descricao, solicitante, prioridade e status, preservando o ID.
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
          $ref: '#/definitions/Atualizacao'
    responses:
      200:
        description: Chamado atualizado com sucesso
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: Dados inválidos (campo ausente, nulo, de tipo incorreto, vazio, não permitido ou com valor fora da lista)
        schema:
          $ref: '#/definitions/ErroValidacao'
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/ErroNaoEncontrado'
    """
    if buscar_chamado(chamado_id) is None:
        return resposta_nao_encontrado()

    dados = request.get_json(silent=True)
    erros = validar_dados(dados, CAMPOS_EDICAO)
    if erros:
        return resposta_dados_invalidos(erros)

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
                dados["prioridade"],
                dados["status"],
                chamado_id,
            ),
        )
    return buscar_chamado(chamado_id), 200


@app.delete("/chamados/<int:chamado_id>")
def delete_chamado(chamado_id):
    """Excluir um chamado
    Remove o chamado do banco. Retorna 204 sem corpo.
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
          $ref: '#/definitions/ErroNaoEncontrado'
    """
    if buscar_chamado(chamado_id) is None:
        return resposta_nao_encontrado()

    db = get_db()
    with db:
        db.execute("DELETE FROM chamados WHERE id = ?", (chamado_id,))

    return "", 204
