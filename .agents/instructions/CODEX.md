# Instrucoes Padrao Do Codex

Use estas instrucoes junto com `AGENTS.md` para qualquer trabalho neste projeto.

## Fluxo Padrao

1. Verificar a estrutura existente antes de criar arquivos.
2. Identificar a camada correta da mudanca: screen, component, state, service, core ou model.
3. Reutilizar componentes, estados, services e constantes existentes.
4. Implementar a menor alteracao suficiente.
5. Validar que a mudanca nao mistura responsabilidades.

## Regras Globais

- Seguir o padrao visual atual do projeto.
- Evitar duplicacao de UI, estado e regra de negocio.
- Manter naming consistente com arquivos existentes.
- Priorizar simplicidade.
- Nao introduzir dependencias, frameworks ou abstracoes novas sem necessidade.
- Nao alterar codigo existente que nao participe da tarefa.

## Tarefas Grandes

Para mudancas grandes, primeiro gerar plano.
O plano deve informar objetivo, arquivos envolvidos, abordagem e validacao.
Depois implementar em etapas pequenas.

## Guardrails

- Screens montam telas e delegam comportamento para state/services.
- Services concentram acesso a API.
- State concentra dados e regras de comportamento.
- Components sao reutilizaveis e sem regra de negocio.
- Core concentra configuracao, tema, rotas e utilitarios.
