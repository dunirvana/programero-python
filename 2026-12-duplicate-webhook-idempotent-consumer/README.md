# Webhook duplicado e o consumidor idempotente

O provedor de pagamentos manda um webhook `payment.confirmed` e, se a sua API demora a responder, manda de novo. A versão ingênua (`app/before`) credita o saldo a cada entrega: o mesmo evento chegando duas vezes vira dinheiro em dobro na conta do cliente.

A versão corrigida (`app/after`) usa um consumidor idempotente: `IdempotentConsumer` grava o `event_id` na tabela `processed_events` (chave primária) e executa o handler de negócio na mesma transação. Se o evento já foi processado, o `INSERT` falha por violação de chave e a entrega é descartada como `duplicate`. Se o handler falhar, a transação inteira é desfeita e o evento pode ser reprocessado na próxima tentativa.

## Rodando

```bash
docker compose up --build
curl -X PUT localhost:8000/accounts/acc-1
curl -X POST localhost:8000/webhooks/payments -H "Content-Type: application/json" \
  -d '{"event_id": "evt-1", "account_id": "acc-1", "amount_cents": 5000}'
# repita o POST: a resposta vira {"status":"duplicate"}
curl localhost:8000/accounts/acc-1
```

## Testes

```bash
docker compose run --rm tests
```

`tests/test_before.py` mostra o crédito em dobro da versão ingênua. `tests/test_consumer.py` e `tests/test_api.py` cobrem a versão idempotente, inclusive o caso em que o handler falha e o evento precisa ser aceito na nova tentativa.

Post: https://programero.blogspot.com/2026/12/duplicate-webhook-idempotent-consumer.html
