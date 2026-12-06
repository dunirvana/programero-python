# programero-python

Projetos de exemplo em Python dos posts do blog [PROGRAMERO](https://programero.blogspot.com).

Cada pasta é um projeto independente, ligado a um post. Para rodar qualquer um deles basta ter o Docker instalado:

```bash
cd <pasta-do-projeto>
docker compose up --build
```

E para rodar os testes:

```bash
docker compose run --rm tests
```

## Projetos

| Projeto | Post |
|---|---|
| [2026-11-cache-aside-fastapi-redis](2026-11-cache-aside-fastapi-redis) | [Cache-aside com FastAPI e Redis](https://programero.blogspot.com/2026/11/cache-aside-fastapi-redis.html) |
| [2026-11-concurrent-calls-asyncio-taskgroup](2026-11-concurrent-calls-asyncio-taskgroup) | [Chamadas concorrentes com asyncio, timeout e degradação graciosa](https://programero.blogspot.com/2026/11/concurrent-calls-asyncio-taskgroup.html) |
| [2026-12-keyset-pagination-fastapi-sqlalchemy](2026-12-keyset-pagination-fastapi-sqlalchemy) | [Paginação por cursor com FastAPI e SQLAlchemy](https://programero.blogspot.com/2026/12/keyset-pagination-fastapi-sqlalchemy.html) |

## Problema e solução

| Projeto | Problema | Post |
|---|---|---|
| [2026-12-duplicate-webhook-idempotent-consumer](2026-12-duplicate-webhook-idempotent-consumer) | Webhook de pagamento entregue duas vezes credita o cliente em dobro | [Webhook duplicado, cliente pago duas vezes: o consumidor idempotente](https://programero.blogspot.com/2026/12/duplicate-webhook-idempotent-consumer.html) |
