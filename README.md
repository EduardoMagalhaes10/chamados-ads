# API de Chamados — ADS0021

**Aluno:** Eduardo Magalhães

API REST em Flask para cadastro de chamados de suporte, com persistência em **SQLite**, **validação das entradas** e documentação **Swagger (Flasgger)**.

## Requisitos

- Python 3.14 ou superior (conforme `pyproject.toml`)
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
  "prioridade": "media",
  "status": "em_andamento"
}
```

## Regras de validação

As regras estão no módulo `validacao_dados.py`, reutilizado pelo POST e pelo PUT.

| Operação | Campos obrigatórios (únicos aceitos) |
|----------|--------------------------------------|
| `POST /chamados` | `titulo`, `descricao`, `solicitante`, `prioridade` |
| `PUT /chamados/<id>` | `titulo`, `descricao`, `solicitante`, `prioridade`, `status` |

Cada campo é recusado quando está:

- ausente (`Campo obrigatório`);
- nulo (`O valor não pode ser nulo`);
- com tipo diferente de texto (`O campo deve ser do tipo string`);
- vazio ou só com espaços (`O campo não pode estar vazio`);
- não permitido na operação, como `id` e `status` no cadastro (`Campo não permitido nesta operação`).

Valores permitidos (grafia exata, em minúsculas):

| Campo | Valores |
|-------|---------|
| `prioridade` | `baixa`, `media`, `alta` |
| `status` | `aberto`, `em_andamento`, `fechado` |

O ID é gerado pelo banco e informado no caminho da atualização. No cadastro, o status inicial é sempre `aberto`. Não há restrição de transição entre os status permitidos.

### Respostas de erro

Dados inválidos no POST ou no PUT retornam **400** e não alteram o banco:

```json
{
  "message": "Dados inválidos.",
  "errors": {
    "titulo": "Campo obrigatório",
    "prioridade": "Use um dos seguintes valores: baixa, media, alta."
  }
}
```

Consulta, atualização ou exclusão de um chamado inexistente retornam **404**:

```json
{
  "message": "Chamado não encontrado"
}
```

## Estrutura do projeto

```
chamados-ads/
├── app.py          # rotas da API e documentação Flasgger
├── validacao_dados.py  # regras de validação dos dados de entrada
├── db.py           # conexão com o SQLite e comando init-db
├── schema.sql      # estrutura da tabela chamados
├── pyproject.toml
├── uv.lock
├── README.md
├── TESTES.md       # registro dos testes da atividade 5
├── TESTES_atividade_3.md
├── TESTES_atividade_4.md
└── instance/       # banco local (fora do Git, no .gitignore)
```
