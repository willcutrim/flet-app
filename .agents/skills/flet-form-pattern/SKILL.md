---
name: flet-form-pattern
description: Criar ou melhorar formularios Flet consistentes neste projeto. Use quando Codex precisar implementar telas de cadastro/edicao, organizar campos com PageHeader e SectionCard, aplicar validacao basica, botoes Salvar/Cancelar, feedback visual e navegacao no padrao de src/screens/*/form_screen.py.
---

# Flet Form Pattern

Use esta skill para formularios de cadastro, edicao e configuracao.

## Fluxo

1. Ler `AGENTS.md`.
2. Procurar formulario parecido em `src/screens/products/form_screen.py`, `src/screens/customers/form_screen.py` ou `src/screens/users/form_screen.py`.
3. Reutilizar fields em `src/components/fields/` e botoes em `src/components/buttons/`.
4. Delegar persistencia para state ou service apropriado.

## Estrutura Recomendada

- `PageHeader` no topo, com titulo claro e subtitulo curto.
- `SectionCard` para agrupar os campos.
- Campos organizados em `ft.Row` com containers expansivos quando houver pares de campos.
- Campos longos em linha propria.
- Texto de status ou toast para feedback.
- Acoes no final com Cancelar e Salvar.

## Regras De Campos

- Usar componentes existentes como `TextField`, `MoneyField`, `QuantityField`, `SelectField` ou wrappers locais antes de criar novos.
- Usar constantes de `core.theme` para borda, cor, radius e foco.
- Validar obrigatorios antes de salvar.
- Validar formato basico de numero, dinheiro, quantidade ou selecao quando aplicavel.
- Exibir mensagens simples e acionaveis.

## Regras De Acoes

- Botao principal salva.
- Botao secundario cancela e navega de volta.
- Usar `PrimaryButton` para acao principal quando aplicavel.
- Usar `core.routes.navigate` para voltar a lista ou detalhe.

## Limites

- Nao chamar API diretamente no formulario.
- Nao salvar dados em componente visual.
- Nao duplicar mascara ou parse se ja existir helper no arquivo ou camada adequada.
- Nao criar abstracao generica de formulario sem repeticao real.
