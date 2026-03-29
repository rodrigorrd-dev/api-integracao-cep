# API CRUD de Clientes com Python e MySQL

Projeto em Python com Flask que faz CRUD de clientes e integra com a API publica ViaCEP para preencher endereco, cidade e estado a partir do CEP.

A documentacao Swagger fica disponivel em `/apidocs` depois que a aplicacao sobe.

## Requisitos

- Python 3.11+
- MySQL rodando em `localhost:3307`
- Usuario MySQL com acesso para criar banco de dados

## Configuracao usada

- Porta MySQL: `3307`
- Senha MySQL padrao: `shadows2511`
- Banco criado automaticamente: `ecommerce_clientes`

Se precisar, altere as variaveis de ambiente abaixo:

- `MYSQL_HOST`
- `MYSQL_PORT`
- `MYSQL_USER`
- `MYSQL_PASSWORD`
- `MYSQL_DATABASE`

## Como executar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Endpoints

## Swagger

Abra no navegador:

```http
GET /apidocs
```

### Health check

```http
GET /health
```

### Consultar CEP

```http
GET /ceps/{cep}
```

### Listar clientes

```http
GET /clientes
```

### Buscar cliente por ID

```http
GET /clientes/{id}
```

### Criar cliente

```http
POST /clientes
Content-Type: application/json

{
  "nome": "Maria Souza",
  "email": "maria@email.com",
  "cep": "01001000"
}
```

### Atualizar cliente

```http
PUT /clientes/{id}
Content-Type: application/json

{
  "nome": "Maria da Silva",
  "cep": "30140071"
}
```

### Remover cliente

```http
DELETE /clientes/{id}
```

## Tratamento de erros implementado

- CEP invalido ou nao encontrado: resposta `400`
- API de CEP indisponivel: resposta `503`
- Email duplicado: resposta `409`
- Cliente nao encontrado: resposta `404`

## Exemplo de resposta ao criar cliente

```json
{
  "id": 1,
  "nome": "Maria Souza",
  "email": "maria@email.com",
  "cep": "01001000",
  "endereco": "Praca da Se",
  "cidade": "Sao Paulo",
  "estado": "SP",
  "cep_consultado_em": "2026-03-26T18:30:00",
  "created_at": "2026-03-26T18:30:00",
  "updated_at": "2026-03-26T18:30:00"
}
```

## Novos campos no objeto cliente

- `cep_consultado_em`: data e hora da ultima consulta de CEP feita para o cliente
- `created_at`: data e hora de criacao do registro
- `updated_at`: data e hora da ultima atualizacao do registro