# Registro de testes — Atividade 4 (CRUD persistido em SQLite)

- **Ferramenta:** Swagger UI (`/apidocs/`)
- **Ambiente:** GitHub Codespaces (URL encaminhada da porta 5000)
- **Data:** 11/12/2026 (horários em GMT, conforme o cabeçalho `date` das respostas)
- **Inicialização do banco:** `uv run flask --app app init-db` → "Banco de dados inicializado."
- **Execução da API:** `uv run flask --app app run --host=0.0.0.0 --port=5000`
- **Reiniciar a API** = parar o servidor com `Ctrl+C` e executar de novo o comando acima.

> Os IDs abaixo são os devolvidos pela API (não se presumiu que a numeração começa em 1).
> Chamado A = ID **1**. Chamado B = ID **2**. Chamado C = ID **3** (criado para registrar o 204 do DELETE).

## Resumo

| # | Operação | Esperado | Observado | Resultado |
|---|----------|----------|-----------|-----------|
| 1 | GET /chamados (início) | 200, `[]` | 200, `[]` | Sucesso |
| 2 | POST /chamados (chamado A) | 201, ID gerado, status `aberto` | 201, id 1, status `aberto` | Sucesso |
| 3 | POST /chamados (chamado B) | 201, ID diferente do A | 201, id 2, status `aberto` | Sucesso |
| 4 | **Reiniciar API** → GET /chamados/1 | 200, dados do A | 200, dados do A | Sucesso |
| 5 | PUT /chamados/1 | 200, mesmo ID, campos novos | 200, id 1, campos atualizados | Sucesso |
| 6 | **Reiniciar API** → GET /chamados/1 | 200, dados atualizados | 200, status `em andamento` | Sucesso |
| 7 | GET /chamados/2 | 200, B sem alteração | 200, B igual ao cadastro | Sucesso |
| 8 | DELETE /chamados/1 e DELETE /chamados/3 | 204, sem corpo | 204, sem corpo | Sucesso |
| 9 | **Reiniciar API** → GET /chamados/1 | 404, `Chamado não encontrado` | 404, `Chamado não encontrado` | Sucesso |
| 10 | GET /chamados | 200, só o B | 200, só o id 2 | Sucesso |
| 11 | GET /chamados/999999 | 404 | 404 | Sucesso |
| 12 | PUT /chamados/999999 | 404 | 404 | Sucesso |
| 13 | DELETE /chamados/999999 | 404 | 404 | Sucesso |
| 14 | POST /chamados com título vazio | 400 | 400 | Sucesso |

## Detalhamento

### 1. Listar no início — 18:42:31
- **Requisição:** `GET /chamados`
- **Esperado:** 200 com `[]` (banco recém-criado)
- **Observado:** 200 — `[]`
- **Resultado:** Sucesso

### 2. Cadastrar chamado A — 18:44:19
- **Requisição:** `POST /chamados`
```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```
- **Esperado:** 201, ID gerado pelo banco, `status: "aberto"`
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

### 3. Cadastrar chamado B — 18:45:34
- **Requisição:** `POST /chamados`
```json
{
  "titulo": "Impressora sem toner",
  "descricao": "A impressora do setor financeiro está sem toner.",
  "solicitante": "João Pereira",
  "prioridade": "média"
}
```
- **Esperado:** 201, ID diferente do chamado A
- **Observado:** 201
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
- **Resultado:** Sucesso

### 4. Persistência do cadastro — 18:47:13
- **Ação:** API reiniciada (`Ctrl+C` e novo `flask run`), depois `GET /chamados/1`
- **Esperado:** 200 com os dados cadastrados no passo 2
- **Observado:** 200 — mesmos dados do passo 2 (id 1, "Computador não liga", status `aberto`)
- **Resultado:** Sucesso

### 5. Atualizar chamado A — 18:48:01
- **Requisição:** `PUT /chamados/1`
```json
{
  "titulo": "Computador não liga (atualizado)",
  "descricao": "Fonte de alimentação com defeito.",
  "solicitante": "Maria Silva",
  "prioridade": "média",
  "status": "em andamento"
}
```
- **Esperado:** 200, mesmo ID, campos atualizados
- **Observado:** 200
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
- **Resultado:** Sucesso

### 6. Persistência da atualização — 18:55:10
- **Ação:** API reiniciada, depois `GET /chamados/1`
- **Esperado:** 200 com os dados do passo 5
- **Observado:** 200 — título "Computador não liga (atualizado)", status `em andamento`, prioridade `média`
- **Resultado:** Sucesso

### 7. Outro registro não foi alterado — 18:55:31
- **Requisição:** `GET /chamados/2`
- **Esperado:** 200 com os mesmos dados do passo 3
- **Observado:** 200 — "Impressora sem toner", status `aberto`, idêntico ao cadastro
- **Resultado:** Sucesso

### 8. Excluir chamados
- **8a.** `DELETE /chamados/1` — exclusão executada; a resposta não ficou registrada na tela porque a página foi recarregada para o passo 9. A exclusão está comprovada pelo 404 do passo 9.
- **8b.** Para registrar a resposta do DELETE, foi cadastrado o chamado C e excluído em seguida:
  - `POST /chamados` — 19:01:27 → 201, **id 3** (o banco não reaproveitou o id 1 excluído, efeito do `AUTOINCREMENT`)
```json
{
  "titulo": "Teclado com defeito",
  "descricao": "Teclas do teclado da recepção não respondem.",
  "solicitante": "Ana Souza",
  "prioridade": "baixa"
}
```
  - `DELETE /chamados/3` — 19:02:01 → **204, sem corpo**
- **Resultado:** Sucesso

### 9. Persistência da exclusão — 18:58:43
- **Ação:** API reiniciada, depois `GET /chamados/1`
- **Esperado:** 404 com `{"mensagem": "Chamado não encontrado"}`
- **Observado:** 404 — `{"mensagem": "Chamado não encontrado"}`
- **Resultado:** Sucesso

### 10. Exclusão não afetou os demais — 19:03:04
- **Requisição:** `GET /chamados`
- **Esperado:** 200, apenas o chamado B, sem alteração
- **Observado:** 200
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
- **Resultado:** Sucesso

### 11. Consultar ID inexistente — 19:04:02
- **Requisição:** `GET /chamados/999999`
- **Observado:** 404 — `{"mensagem": "Chamado não encontrado"}`
- **Resultado:** Sucesso

### 12. Atualizar ID inexistente — 19:06:05
- **Requisição:** `PUT /chamados/999999` (mesmo JSON do passo 5)
- **Observado:** 404 — `{"mensagem": "Chamado não encontrado"}`
- **Resultado:** Sucesso

### 13. Excluir ID inexistente — 19:07:11
- **Requisição:** `DELETE /chamados/999999`
- **Observado:** 404 — `{"mensagem": "Chamado não encontrado"}`
- **Resultado:** Sucesso

### 14. Validação de campo vazio — 19:07:40
- **Requisição:** `POST /chamados`
```json
{
  "titulo": "",
  "descricao": "Teste de validação",
  "solicitante": "Maria Silva",
  "prioridade": "baixa"
}
```
- **Esperado:** 400 indicando o campo vazio
- **Observado:** 400 — `{"mensagem": "Campos obrigatórios ausentes ou vazios: titulo"}`
- **Resultado:** Sucesso

## Falhas e observações

- Nenhuma falha da API.
- Às 18:41:17 a primeira requisição retornou **401** sem corpo. O erro veio do encaminhamento de porta do Codespaces (cabeçalhos `server: Kestrel` / `tunnels-prod`), não do Flask: a sessão do navegador não estava autenticada no túnel. Após recarregar a página, a mesma requisição retornou 200 (passo 1).
- Às 18:54:30 o `PUT /chamados/1` foi executado novamente por engano, com o mesmo JSON do passo 5; a resposta foi idêntica (200). Isso não alterou os dados, e a persistência foi verificada em seguida com `GET` (passo 6).
