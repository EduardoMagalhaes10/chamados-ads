# Testes manuais — Atividade 5: validação de entradas e respostas de erro

- **Data da execução:** 15/12/2026 (horários do cabeçalho `date`, em GMT)
- **Ambiente:** GitHub Codespaces, Swagger UI em `/apidocs/`
- **Preparação:** banco limpo antes da sequência

```bash
rm -f instance/chamados.sqlite
uv run flask --app app init-db
uv run flask --app app run --host=0.0.0.0 --port=5000
```

- **ID usado nos testes:** `ID_A = 1` (ID devolvido pela API no teste 1)
- **ID inexistente:** `999999`

## Resumo

| # | Requisição | Esperado | Observado | Resultado |
|---|------------|----------|-----------|-----------|
| 1 | POST /chamados (válido) | 201, ID gerado, status `aberto` | 201, `id: 1`, `status: aberto` | Sucesso |
| 2 | POST sem `titulo` | 400, `titulo: Campo obrigatório` | 400, `titulo: Campo obrigatório` | Sucesso |
| 3 | POST com `titulo: null` | 400, `titulo: O valor não pode ser nulo` | 400, igual ao esperado | Sucesso |
| 4 | POST com `titulo: 123` | 400, `titulo: O campo deve ser do tipo string` | 400, igual ao esperado | Sucesso |
| 5 | POST com `descricao` só com espaços | 400, `descricao: O campo não pode estar vazio` | 400, igual ao esperado | Sucesso |
| 6 | POST com `id` extra | 400, `id: Campo não permitido nesta operação` | 400, igual ao esperado | Sucesso |
| 7 | POST com `prioridade: urgente` | 400, erro de prioridade | 400, igual ao esperado | Sucesso |
| 8 | POST com `prioridade: Alta` | 400, erro de prioridade | 400, igual ao esperado | Sucesso |
| 9 | POST com vários erros | 400, erros em 5 campos | 400, erros nos 5 campos | Sucesso |
| 10 | GET /chamados | 200, só o chamado 1 | 200, só o chamado 1 | Sucesso |
| 11 | PUT /chamados/1 (válido) | 200, mesmo ID, dados novos | 200, `id: 1`, dados novos | Sucesso |
| 12 | PUT /chamados/1 com `status: resolvido` | 400, erro de status | 400, igual ao esperado | Sucesso |
| 13 | PUT /chamados/1 sem `status` | 400, `status: Campo obrigatório` | 400, igual ao esperado | Sucesso |
| 14 | PUT /chamados/1 com vários erros | 400, erros em 4 campos | 400, erros nos 4 campos | Sucesso |
| 15 | GET /chamados/1 | 200, dados do teste 11 | 200, dados do teste 11 | Sucesso |
| 16 | GET /chamados/999999 | 404, `message: Chamado não encontrado` | 404, `message: Chamado não encontrado` | Sucesso |
| 17 | PUT /chamados/999999 | 404, `message: Chamado não encontrado` | 404, `message: Chamado não encontrado` | Sucesso |
| 18 | DELETE /chamados/999999 | 404, `message: Chamado não encontrado` | 404, `message: Chamado não encontrado` | Sucesso |
| 19 | DELETE /chamados/1 | 204, sem corpo | 204, sem corpo | Sucesso |
| 20 | GET /chamados/1 | 404, `message: Chamado não encontrado` | 404, `message: Chamado não encontrado` | Sucesso |

## Detalhamento

### Parte 1 — Cadastro (POST /chamados)

#### Teste 1 — Cadastro válido (12:01:57)

```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

- **Esperado:** 201, ID gerado pelo banco e `status` `aberto`.
- **Observado:** 201

```json
{
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "id": 1,
  "prioridade": "alta",
  "solicitante": "Maria Silva",
  "status": "aberto",
  "titulo": "Computador não liga"
}
```

- **Resultado:** Sucesso

#### Teste 2 — Campo obrigatório ausente (12:02:52)

```json
{
  "descricao": "O computador da sala 3 não liga.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

- **Esperado:** 400, erro em `titulo`.
- **Observado:** 400

```json
{
  "errors": { "titulo": "Campo obrigatório" },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 3 — Campo nulo (12:03:15)

```json
{
  "titulo": null,
  "descricao": "O computador da sala 3 não liga.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

- **Esperado:** 400, erro de valor nulo em `titulo`.
- **Observado:** 400

```json
{
  "errors": { "titulo": "O valor não pode ser nulo" },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 4 — Tipo incorreto (12:03:38)

```json
{
  "titulo": 123,
  "descricao": "O computador da sala 3 não liga.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

- **Esperado:** 400, erro de tipo em `titulo`.
- **Observado:** 400

```json
{
  "errors": { "titulo": "O campo deve ser do tipo string" },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 5 — Texto só com espaços (12:06:22)

```json
{
  "titulo": "Computador não liga",
  "descricao": "   ",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

- **Esperado:** 400, erro de texto vazio em `descricao`.
- **Observado:** 400

```json
{
  "errors": { "descricao": "O campo não pode estar vazio" },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 6 — Campo extra `id` (12:06:40)

```json
{
  "id": 99,
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

- **Esperado:** 400, `id` recusado.
- **Observado:** 400

```json
{
  "errors": { "id": "Campo não permitido nesta operação" },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 7 — Prioridade inválida (12:06:59)

```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga.",
  "solicitante": "Maria Silva",
  "prioridade": "urgente"
}
```

- **Esperado:** 400, erro em `prioridade`.
- **Observado:** 400

```json
{
  "errors": { "prioridade": "Use um dos seguintes valores: baixa, media, alta." },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 8 — Prioridade com grafia errada (12:07:24)

Mesmo JSON do teste 7, com `"prioridade": "Alta"`.

- **Esperado:** 400, erro em `prioridade` (maiúscula recusada).
- **Observado:** 400

```json
{
  "errors": { "prioridade": "Use um dos seguintes valores: baixa, media, alta." },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 9 — Vários erros ao mesmo tempo (12:07:44)

```json
{
  "titulo": "",
  "solicitante": 5,
  "prioridade": "urgente",
  "status": "aberto"
}
```

- **Esperado:** 400, erros em `descricao`, `titulo`, `solicitante`, `prioridade` e `status`.
- **Observado:** 400

```json
{
  "errors": {
    "descricao": "Campo obrigatório",
    "prioridade": "Use um dos seguintes valores: baixa, media, alta.",
    "solicitante": "O campo deve ser do tipo string",
    "status": "Campo não permitido nesta operação",
    "titulo": "O campo não pode estar vazio"
  },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

### Parte 2 — Cadastros recusados não gravaram nada

#### Teste 10 — GET /chamados (12:08:10)

- **Esperado:** 200, somente o chamado do teste 1.
- **Observado:** 200

```json
[
  {
    "descricao": "O computador da sala 3 não liga após queda de energia.",
    "id": 1,
    "prioridade": "alta",
    "solicitante": "Maria Silva",
    "status": "aberto",
    "titulo": "Computador não liga"
  }
]
```

- **Resultado:** Sucesso. Os POST recusados (testes 2 a 9) não criaram registros.

### Parte 3 — Atualização (PUT /chamados/1)

#### Teste 11 — Atualização válida (12:08:48)

```json
{
  "titulo": "Computador não liga (atualizado)",
  "descricao": "Fonte de alimentação com defeito.",
  "solicitante": "Maria Silva",
  "prioridade": "media",
  "status": "em_andamento"
}
```

- **Esperado:** 200, mesmo ID e dados atualizados.
- **Observado:** 200

```json
{
  "descricao": "Fonte de alimentação com defeito.",
  "id": 1,
  "prioridade": "media",
  "solicitante": "Maria Silva",
  "status": "em_andamento",
  "titulo": "Computador não liga (atualizado)"
}
```

- **Resultado:** Sucesso

#### Teste 12 — Status inválido (12:09:15)

Mesmo JSON do teste 11, com `"status": "resolvido"`.

- **Esperado:** 400, erro em `status`.
- **Observado:** 400

```json
{
  "errors": { "status": "Use um dos seguintes valores: aberto, em_andamento, fechado." },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 13 — Sem o campo `status` (12:09:43)

```json
{
  "titulo": "Computador não liga (atualizado)",
  "descricao": "Fonte de alimentação com defeito.",
  "solicitante": "Maria Silva",
  "prioridade": "media"
}
```

- **Esperado:** 400, `status` obrigatório.
- **Observado:** 400

```json
{
  "errors": { "status": "Campo obrigatório" },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

#### Teste 14 — Vários erros (12:10:02)

```json
{
  "titulo": null,
  "descricao": "",
  "solicitante": "Maria Silva",
  "prioridade": "Baixa",
  "status": "resolvido"
}
```

- **Esperado:** 400, erros em `titulo`, `descricao`, `prioridade` e `status` (sem `solicitante`).
- **Observado:** 400

```json
{
  "errors": {
    "descricao": "O campo não pode estar vazio",
    "prioridade": "Use um dos seguintes valores: baixa, media, alta.",
    "status": "Use um dos seguintes valores: aberto, em_andamento, fechado.",
    "titulo": "O valor não pode ser nulo"
  },
  "message": "Dados inválidos."
}
```

- **Resultado:** Sucesso

### Parte 4 — PUT recusado não alterou o registro

#### Teste 15 — GET /chamados/1 (12:10:26)

- **Esperado:** 200, com os dados do teste 11.
- **Observado:** 200

```json
{
  "descricao": "Fonte de alimentação com defeito.",
  "id": 1,
  "prioridade": "media",
  "solicitante": "Maria Silva",
  "status": "em_andamento",
  "titulo": "Computador não liga (atualizado)"
}
```

- **Resultado:** Sucesso. Os PUT recusados (testes 12 a 14) não alteraram o chamado.

### Parte 5 — ID inexistente (999999)

#### Teste 16 — GET /chamados/999999 (12:11:12)

- **Esperado:** 404, `{"message": "Chamado não encontrado"}`.
- **Observado:** 404

```json
{ "message": "Chamado não encontrado" }
```

- **Resultado:** Sucesso

#### Teste 17 — PUT /chamados/999999 (12:11:35)

JSON enviado: o mesmo do teste 11.

- **Esperado:** 404, `{"message": "Chamado não encontrado"}`.
- **Observado:** 404

```json
{ "message": "Chamado não encontrado" }
```

- **Resultado:** Sucesso

#### Teste 18 — DELETE /chamados/999999 (12:12:25)

- **Esperado:** 404, `{"message": "Chamado não encontrado"}`.
- **Observado:** 404

```json
{ "message": "Chamado não encontrado" }
```

- **Resultado:** Sucesso

### Parte 6 — Exclusão

#### Teste 19 — DELETE /chamados/1 (12:18:04)

- **Esperado:** 204, sem corpo.
- **Observado:** 204, sem Response body
- **Resultado:** Sucesso

#### Teste 20 — GET /chamados/1 (12:18:46)

- **Esperado:** 404, `{"message": "Chamado não encontrado"}`.
- **Observado:** 404

```json
{ "message": "Chamado não encontrado" }
```

- **Resultado:** Sucesso. A exclusão do teste 19 foi gravada no banco.

## Falhas e correções

Nenhuma. Os 20 testes passaram na primeira execução.
