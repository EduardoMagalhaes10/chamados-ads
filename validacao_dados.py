"""Regras de validação dos dados de entrada de chamados."""

CAMPOS_CADASTRO = ("titulo", "descricao", "solicitante", "prioridade")
CAMPOS_EDICAO = CAMPOS_CADASTRO + ("status",)

# valores permitidos
PRIORIDADES = ("baixa", "media", "alta")
STATUS = ("aberto", "em_andamento", "fechado")


def validar_dados(dados, campos):
    """Valida o corpo da requisição.

    Retorna um dicionário {campo: mensagem de erro}.
    Dicionário vazio = dados válidos.
    """
    if not isinstance(dados, dict):
        return {"corpo": "Envie um objeto JSON."}

    erros = {}
    for campo in campos:
        # 1. se o campo foi preenchido
        if campo not in dados:
            erros[campo] = "Campo obrigatório"
        else:
            valor = dados.get(campo)
            # 2. se o valor do campo é None
            if valor is None:
                erros[campo] = "O valor não pode ser nulo"
            # 3. se é de tipo diferente de texto
            elif not isinstance(valor, str):
                erros[campo] = "O campo deve ser do tipo string"
            # 4. se é vazio ou só espaços
            elif not valor.strip():
                erros[campo] = "O campo não pode estar vazio"

    # 5. campos não permitidos na operação
    for campo in dados:
        if campo not in campos:
            erros[campo] = "Campo não permitido nesta operação"

    # 6. valida prioridade e status
    opcoes_por_campo = {
        "prioridade": PRIORIDADES,
        "status": STATUS,
    }
    for campo, opcoes in opcoes_por_campo.items():
        # campo da operação, sem erro anterior e com valor fora das opções válidas
        if campo in campos and campo not in erros and dados.get(campo) not in opcoes:
            erros[campo] = "Use um dos seguintes valores: " + ", ".join(opcoes) + "."

    return erros
