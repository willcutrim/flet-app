---
name: flet-screen-builder
description: Criar ou alterar telas Flet no padrao deste sistema de vendas/PDV. Use quando Codex precisar implementar screens em src/screens, montar layouts com AppShell/PageHeader/SectionCard, reutilizar components existentes, integrar state/services sem quebrar a arquitetura, ou criar novas paginas internas do projeto.
---

# Flet Screen Builder

Use esta skill para criar ou ajustar telas em `src/screens/`.

## Fluxo

1. Ler `AGENTS.md`.
2. Verificar telas parecidas em `src/screens/<dominio>/`.
3. Verificar componentes reutilizaveis em `src/components/`.
4. Verificar state, services, models e rotas existentes antes de criar novos arquivos.
5. Implementar a tela com o menor escopo possivel.

## Padrao De Tela

- Usar `ft.*` e componentes locais Flet.
- Usar `AppShell` para telas autenticadas quando a rota precisar do shell principal.
- Usar `PageHeader` para titulo, subtitulo e acoes.
- Usar `SectionCard` para blocos de conteudo.
- Usar `PrimaryButton`, botoes locais, fields, dialogs, feedback e tables existentes quando aplicavel.
- Usar constantes de `core.theme` para cor, spacing, radius e texto.
- Usar `core.routes.navigate` e constantes de rota existentes para navegacao.

## Responsabilidades

- Screen monta layout e conecta eventos de UI.
- State concentra dados, mutacoes e comportamento.
- Service concentra API ou acesso externo.
- Component recebe dados e callbacks; nao decide regra de negocio.

## Regras

- Nao fazer chamadas HTTP dentro de screens.
- Nao duplicar componentes ja existentes.
- Nao criar um componente novo sem procurar antes em `src/components/`.
- Nao criar state/service/model sem responsabilidade clara.
- Manter layout limpo com `ft.Row`, `ft.Column` e `ft.Container`.
- Evitar telas enormes; extrair apenas quando houver reutilizacao real ou clareza significativa.

## Validacao

- Conferir imports no padrao atual do projeto.
- Conferir se a tela nao mistura UI com API.
- Conferir se o tema centralizado foi usado.
- Rodar teste ou checagem disponivel quando aplicavel.
