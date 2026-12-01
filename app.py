from flask import Flask, request
from flasgger import Swagger

app = Flask(__name__)

template = {
    "swagger": "2.0",
    "info": {
        "title": "API de Chamados",
        "description": "API de chamados de suporte com dados em memória.",
        "version": "1.0.0",
    },
    "definitions": {
        "Chamado": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "titulo": {"type": "string", "example": "Computador não liga"},
                "descricao": {"type": "string", "example": "O computador da sala 3 não liga."},
                "solicitante": {"type": "string", "example": "Maria Silva"},
                "status": {"type": "string", "example": "aberto"},
                "prioridade": {"type": "string", "example": "alta"},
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

# Armazenamento temporário em memória
chamados = []
proximo_id = 1


def buscar_chamado(chamado_id):
    for chamado in chamados:
        if chamado["id"] == chamado_id:
            return chamado
    return None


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
def create_chamados():
    """Cadastrar um chamado
    Cria um novo chamado com status inicial "aberto" e retorna o chamado criado.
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
        description: JSON inválido no corpo da requisição
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: Envie um JSON válido no corpo da requisição
    """
    global proximo_id

    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"mensagem": "Envie um JSON válido no corpo da requisição"}, 400

    chamado = {
        "id": proximo_id,
        "titulo": dados.get("titulo"),
        "descricao": dados.get("descricao"),
        "solicitante": dados.get("solicitante"),
        "prioridade": dados.get("prioridade"),
        "status": "aberto",
    }
    chamados.append(chamado)
    proximo_id += 1

    return chamado, 201


@app.get("/chamados")
def get_chamados():
    """Listar todos os chamados
    Retorna um array com todos os chamados cadastrados. Sem registros, retorna [].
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
    return chamados, 200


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
    return chamado, 200


@app.put("/chamados/<int:chamado_id>")
def update_chamado(chamado_id):
    """Atualizar um chamado
    Atualiza os campos editáveis do chamado, preservando o ID, e retorna o chamado atualizado.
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
            - status
            - prioridade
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
            status:
              type: string
              example: em andamento
            prioridade:
              type: string
              example: média
    responses:
      200:
        description: Chamado atualizado com sucesso
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: JSON inválido no corpo da requisição
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: Envie um JSON válido no corpo da requisição
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    # 1 - Localizar o chamado que o cliente quer editar
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return {"mensagem": "Chamado não encontrado"}, 404

    # 2 - Obter os dados enviados pelo cliente
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"mensagem": "Envie um JSON válido no corpo da requisição"}, 400

    # 3 - Atualizar somente os campos editáveis (o id nunca muda)
    for campo in ("titulo", "descricao", "solicitante", "status", "prioridade"):
        if campo in dados:
            chamado[campo] = dados[campo]

    # 4 - Retornar o chamado atualizado
    return chamado, 200


@app.delete("/chamados/<int:chamado_id>")
def delete_chamado(chamado_id):
    """Excluir um chamado
    Remove o chamado correspondente ao ID informado. Não retorna corpo.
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
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return {"mensagem": "Chamado não encontrado"}, 404

    chamados.remove(chamado)
    return "", 204