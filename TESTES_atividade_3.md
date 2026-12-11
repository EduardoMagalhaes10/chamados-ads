# Testes da API de Chamados — Atividade 3

Testes executados manualmente pela Swagger UI (`/apidocs/`), com o servidor rodando no GitHub Codespaces.

- **Data:** 01/12/2026
- **Comando do servidor:** `uv run flask --app app run --host=0.0.0.0 --port=5000`
- **Estado inicial:** servidor reiniciado antes do Teste 1 (lista vazia)

## Resumo

| # | Operação | Esperado | Observado | Resultado |
|---|----------|----------|-----------|-----------|
| 1 | `GET /chamados` | 200 e `[]` | 200 e `[]` | ✅ Sucesso |
| 2 | `POST /chamados` (2x) | 201 nos dois, IDs distintos, status `aberto` | 201 / id 1 e 201 / id 2, status `aberto` | ✅ Sucesso |
| 3 | `GET /chamados` | 200 com os dois chamados | 200 com id 1 e id 2 | ✅ Sucesso |
| 4 | `GET /chamados/1` e `/chamados/2` | 200 com os dados de cada um | 200 nos dois, dados corretos | ✅ Sucesso |
| 5 | `PUT /chamados/1` | 200, mesmo ID, campos atualizados | 200, id 1, campos atualizados | ✅ Sucesso |
| 6 | `GET /chamados/1` e `/chamados/2` | 1 atualizado, 2 sem alteração | 1 atualizado, 2 sem alteração | ✅ Sucesso |
| 7 | `DELETE /chamados/1` | 204 sem corpo | 204 sem corpo | ✅ Sucesso |
| 8 | `GET /chamados/1` | 404 e mensagem de erro | 404 e `{"mensagem": "Chamado não encontrado"}` | ✅ Sucesso |
| 9 | `GET /chamados` | 200 só com o chamado 2 | 200 só com o chamado 2 | ✅ Sucesso |
| 10 | `PUT` e `DELETE /chamados/999` | 404 nos dois, registros sem alteração | 404 nos dois; lista inalterada | ✅ Sucesso |

## Detalhamento

### Teste 1 — Listar sem registros
- **Operação:** `GET /chamados`
- **Esperado:** status 200 e lista vazia
- **Observado:** status **200**
```json
[]
```
- **Resultado:** ✅ Sucesso

### Teste 2 — Cadastrar dois chamados
- **Operação:** `POST /chamados` (duas vezes)

**Primeiro cadastro — JSON enviado:**
```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```
**Observado:** status **201**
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

**Segundo cadastro — JSON enviado:**
```json
{
  "titulo": "Impressora sem toner",
  "descricao": "A impressora do setor financeiro está sem toner.",
  "solicitante": "João Pereira",
  "prioridade": "média"
}
```
**Observado:** status **201**
```json
{
  "descricao": "A impressora do setor financeiro está sem toner.",
  "id": 2,
  "prioridade": "média",
  "solicitante": "João Pereira",
  "status": "aberto",
  "titulo": "Impressora sem toner"
}
```
- **Esperado:** 201 nos dois, IDs distintos e status inicial `aberto`
- **Resultado:** ✅ Sucesso

### Teste 3 — Listar os chamados cadastrados
- **Operação:** `GET /chamados`
- **Esperado:** status 200 com os dois chamados
- **Observado:** status **200**
```json
[
  {
    "descricao": "O computador da sala 3 não liga após queda de energia.",
    "id": 1,
    "prioridade": "alta",
    "solicitante": "Maria Silva",
    "status": "aberto",
    "titulo": "Computador não liga"
  },
  {
    "descricao": "A impressora do setor financeiro está sem toner.",
    "id": 2,
    "prioridade": "média",
    "solicitante": "João Pereira",
    "status": "aberto",
    "titulo": "Impressora sem toner"
  }
]
```
- **Resultado:** ✅ Sucesso

### Teste 4 — Consultar cada chamado pelo ID
- **Operação:** `GET /chamados/1`
- **Observado:** status **200**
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
- **Operação:** `GET /chamados/2`
- **Observado:** status **200**
```json
{
  "descricao": "A impressora do setor financeiro está sem toner.",
  "id": 2,
  "prioridade": "média",
  "solicitante": "João Pereira",
  "status": "aberto",
  "titulo": "Impressora sem toner"
}
```
- **Esperado:** 200 e os dados correspondentes a cada ID
- **Resultado:** ✅ Sucesso

### Teste 5 — Atualizar o primeiro chamado
- **Operação:** `PUT /chamados/1`
- **JSON enviado:**
```json
{
  "titulo": "Computador não liga (atualizado)",
  "descricao": "Fonte de alimentação com defeito.",
  "solicitante": "Maria Silva",
  "status": "em andamento",
  "prioridade": "média"
}
```
- **Esperado:** status 200, mesmo ID e campos atualizados
- **Observado:** status **200**
```json
{
  "descricao": "Fonte de alimentação com defeito.",
  "id": 1,
  "prioridade": "média",
  "solicitante": "Maria Silva",
  "status": "em andamento",
  "titulo": "Computador não liga (atualizado)"
}
```
- **Resultado:** ✅ Sucesso

### Teste 6 — Consultar os dois chamados após a atualização
- **Operação:** `GET /chamados/1`
- **Observado:** status **200**, com os dados atualizados no Teste 5
```json
{
  "descricao": "Fonte de alimentação com defeito.",
  "id": 1,
  "prioridade": "média",
  "solicitante": "Maria Silva",
  "status": "em andamento",
  "titulo": "Computador não liga (atualizado)"
}
```
- **Operação:** `GET /chamados/2`
- **Observado:** status **200**, sem alteração
```json
{
  "descricao": "A impressora do setor financeiro está sem toner.",
  "id": 2,
  "prioridade": "média",
  "solicitante": "João Pereira",
  "status": "aberto",
  "titulo": "Impressora sem toner"
}
```
- **Esperado:** chamado 1 atualizado e chamado 2 inalterado
- **Resultado:** ✅ Sucesso

### Teste 7 — Excluir o primeiro chamado
- **Operação:** `DELETE /chamados/1`
- **Esperado:** status 204, sem corpo na resposta
- **Observado:** status **204**, sem Response body
- **Resultado:** ✅ Sucesso

### Teste 8 — Consultar o chamado excluído
- **Operação:** `GET /chamados/1`
- **Esperado:** status 404 e mensagem de erro
- **Observado:** status **404**
```json
{
  "mensagem": "Chamado não encontrado"
}
```
- **Resultado:** ✅ Sucesso

### Teste 9 — Listar após a exclusão
- **Operação:** `GET /chamados`
- **Esperado:** status 200 apenas com o chamado 2
- **Observado:** status **200**
```json
[
  {
    "descricao": "A impressora do setor financeiro está sem toner.",
    "id": 2,
    "prioridade": "média",
    "solicitante": "João Pereira",
    "status": "aberto",
    "titulo": "Impressora sem toner"
  }
]
```
- **Resultado:** ✅ Sucesso

### Teste 10 — Atualizar e excluir um ID inexistente
- **Operação:** `PUT /chamados/999` (com o mesmo JSON do Teste 5)
- **Observado:** status **404**
```json
{
  "mensagem": "Chamado não encontrado"
}
```
- **Operação:** `DELETE /chamados/999`
- **Observado:** status **404**
```json
{
  "mensagem": "Chamado não encontrado"
}
```
- **Conferência:** `GET /chamados` retornou status **200** apenas com o chamado 2, sem alteração.
- **Esperado:** 404 nas duas operações, sem alterar os registros existentes
- **Resultado:** ✅ Sucesso

## Falhas encontradas e correções

Na primeira execução, o primeiro `POST` do Teste 2 não chegou a ser enviado (faltou clicar em **Execute**), e o segundo chamado foi criado com `id` 1. A execução foi descartada.

Antes de repetir os testes, a documentação do código `400` no `POST` e no `PUT` foi corrigida: o exemplo mostrava `"Chamado não encontrado"` (mensagem do 404) e passou a mostrar `"Envie um JSON válido no corpo da requisição"`, que é a mensagem realmente devolvida pela API. O servidor foi reiniciado e os 10 testes foram refeitos do início, todos com sucesso.