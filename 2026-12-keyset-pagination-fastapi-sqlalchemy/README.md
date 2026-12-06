# Paginação por cursor com FastAPI e SQLAlchemy

API de eventos paginada por cursor (keyset) em vez de `OFFSET`. O cursor carrega `(created_at, id)` do último item da página, e a próxima consulta usa `WHERE (created_at, id) < (:created_at, :id)` com `ORDER BY created_at DESC, id DESC`. Assim o banco vai direto ao ponto certo pelo índice, o custo não cresce com a profundidade da página e inserções durante a navegação não repetem nem pulam itens.

## Rodando

```bash
docker compose up --build
curl "localhost:8000/events?limit=5"
curl "localhost:8000/events?limit=5&cursor=<next_cursor da resposta anterior>"
```

O serviço `seed` popula 200 mil eventos no PostgreSQL antes de a API subir (ajuste `SEED_ROWS` no `docker-compose.yml`). Vários eventos compartilham o mesmo segundo de propósito, para o `id` fazer o desempate.

## Testes

```bash
docker compose run --rm tests
```

Os testes usam SQLite em arquivo temporário, então não precisam do PostgreSQL.

Post: https://programero.blogspot.com/2026/12/keyset-pagination-fastapi-sqlalchemy.html
