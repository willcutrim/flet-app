---
name: pdv-builder
description: Criar ou melhorar telas de PDV, carrinho, checkout e fluxo de venda neste projeto Flet. Use quando Codex precisar alterar src/screens/sales/pdv_screen.py, pos_screen.py, checkout_screen.py, cart_state, sales_state, cash_register_state ou componentes relacionados a produtos, carrinho, totais e finalizacao de venda.
---

# PDV Builder

Use esta skill para telas e fluxos de ponto de venda.

## Fluxo

1. Ler `AGENTS.md`.
2. Verificar telas existentes em `src/screens/sales/`.
3. Verificar `cart_state`, `sales_state` e `cash_register_state`.
4. Reutilizar componentes de fields, cards, feedback e buttons.
5. Preservar usabilidade antes de adicionar recursos.

## Layout

- Usar layout dividido: produtos de um lado, carrinho do outro.
- Manter busca de produtos visivel e rapida.
- Manter carrinho legivel, com itens, quantidades e acoes claras.
- Destacar total da venda.
- Deixar finalizar venda e cancelar venda em area previsivel.
- Evitar poluicao visual e excesso de textos.

## Regras De Comportamento

- Adicionar, remover, incrementar e decrementar itens via `cart_state`.
- Registrar venda via state/service apropriado.
- Respeitar estado do caixa antes de finalizar venda.
- Validar forma de pagamento e itens do carrinho.
- Exibir feedback claro para erro, sucesso e aviso.

## Arquitetura

- Screen coordena UI e callbacks.
- `cart_state` controla itens e total.
- `sales_state` controla criacao/listagem local de vendas.
- `cash_register_state` controla abertura, fechamento e registro no caixa.
- Service deve ser usado quando houver integracao real com API.

## Limites

- Nao colocar regra complexa de venda dentro de componente visual.
- Nao chamar API direto da screen.
- Nao esconder total ou acoes principais.
- Nao adicionar etapas desnecessarias ao fluxo de venda.
- Nao criar novo fluxo de PDV se o existente puder ser evoluido.
