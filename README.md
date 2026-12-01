# API de Chamados (chamados-ads)

**Estudante:** Eduardo Magalhães
**Disciplina:** Programação para WEB (ADS0021) — UFCA

## Objetivo

API REST de chamados de suporte desenvolvida com Python e Flask. Os dados ficam armazenados em memória (são perdidos ao reiniciar o servidor). A API oferece o CRUD completo de chamados e é documentada com Flasgger (Swagger 2.0).

## Instalação

Pré-requisito: [uv](https://docs.astral.sh/uv/) instalado.

```bash
git clone https://github.com/EduardoMagalhaes10/chamados-ads.git
cd chamados-ads
uv sync --locked
```

## Execução

```bash
uv run flask --app app run --host=0.0.0.0 --port=5000
```

A API fica disponível em `http://localhost:5000`. No GitHub Codespaces, abra a porta 5000 na aba **Portas** e use o endereço encaminhado.

## Endpoints

| Método | Rota | Descrição | Respostas |
|--------|------|-----------|-----------|
| GET | `/` | Rota inicial (verifica se a API está no ar) | 200 |
| POST | `/chamados` | Cadastra um chamado (status inicial `aberto`) | 201 |
| GET | `/chamados` | Lista todos os chamados (`[]` se vazio) | 200 |
| GET | `/chamados/{chamado_id}` | Consulta um chamado pelo ID | 200, 404 |
| PUT | `/chamados/{chamado_id}` | Atualiza os campos editáveis, preservando o ID | 200, 404 |
| DELETE | `/chamados/{chamado_id}` | Exclui o chamado (sem corpo na resposta) | 204, 404 |

### Exemplo de cadastro

```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

Resposta (201):

```json
{
  "id": 1,
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "solicitante": "Maria Silva",
  "status": "aberto",
  "prioridade": "alta"
}
```

### Exemplo de atualização (PUT)

```json
{
  "titulo": "Computador não liga (atualizado)",
  "descricao": "Fonte de alimentação com defeito.",
  "solicitante": "Maria Silva",
  "status": "em andamento",
  "prioridade": "média"
}
```

## Documentação da API

Com o servidor em execução:

- Swagger UI: `/apidocs/`
- Especificação JSON: `/apispec_1.json`

## Testes manuais

O roteiro de testes executado pela Swagger UI e seus resultados estão em [TESTES.md](TESTES.md).