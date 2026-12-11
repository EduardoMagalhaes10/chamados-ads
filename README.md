# API de Chamados — ADS0021

**Aluno:** Eduardo Magalhães

API REST em Flask para cadastro de chamados de suporte, com persistência em **SQLite** e documentação **Swagger (Flasgger)**.

## Requisitos

- Python 3.12 ou superior
- [uv](https://docs.astral.sh/uv/)

## Instalação

```bash
git clone https://github.com/EduardoMagalhaes10/chamados-ads.git
cd chamados-ads
uv sync --locked
```

## Inicializar o banco de dados

```bash
uv run flask --app app init-db
```

O comando cria o arquivo `instance/chamados.sqlite` e a tabela `chamados` a partir do `schema.sql`.
Como o schema usa `CREATE TABLE IF NOT EXISTS`, rodar o comando de novo **não apaga** os registros existentes.

## Executar a API

```bash
uv run flask --app app run --host=0.0.0.0 --port=5000
```

A API fica disponível em `http://localhost:5000` (no Codespaces, use a URL encaminhada da porta 5000).

## Documentação

- Swagger UI: `http://localhost:5000/apidocs/`
- Especificação JSON: `http://localhost:5000/apispec_1.json`

## Endpoints

| Método | Rota | Descrição | Respostas |
|--------|------|-----------|-----------|
| GET | `/` | Verifica se a API está no ar | 200 |
| POST | `/chamados` | Cadastra um chamado (status inicial `aberto`) | 201, 400 |
| GET | `/chamados` | Lista todos os chamados (ou `[]`) | 200 |
| GET | `/chamados/<id>` | Consulta um chamado pelo ID | 200, 404 |
| PUT | `/chamados/<id>` | Atualiza título, descrição, solicitante, prioridade e status | 200, 400, 404 |
| DELETE | `/chamados/<id>` | Exclui um chamado (sem corpo na resposta) | 204, 404 |

## Exemplos de JSON

Cadastro (`POST /chamados`):

```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da sala 3 não liga após queda de energia.",
  "solicitante": "Maria Silva",
  "prioridade": "alta"
}
```

Atualização (`PUT /chamados/<id>`):

```json
{
  "titulo": "Computador não liga (atualizado)",
  "descricao": "Fonte de alimentação com defeito.",
  "solicitante": "Maria Silva",
  "prioridade": "média",
  "status": "em andamento"
}
```

Campos obrigatórios ausentes ou vazios retornam **400** com `{"mensagem": "..."}`.
IDs inexistentes retornam **404** com `{"mensagem": "Chamado não encontrado"}`.

## Estrutura do projeto

```
chamados-ads/
├── app.py          # rotas da API e documentação Flasgger
├── db.py           # conexão com o SQLite e comando init-db
├── schema.sql      # estrutura da tabela chamados
├── pyproject.toml
├── uv.lock
├── README.md
├── TESTES.md       # registro dos testes
└── instance/       # banco local (fora do Git, no .gitignore)
```
