---
name: project-structure-guardian
description: Garantir que alteracoes respeitem a arquitetura do projeto Flet de vendas/PDV. Use quando Codex precisar revisar, criar ou mover arquivos entre core, screens, components, services, state e models; corrigir mistura de responsabilidades; evitar arquivos fora do padrao; ou validar se uma mudanca esta alinhada com AGENTS.md.
---

# Project Structure Guardian

Use esta skill para proteger a arquitetura do projeto.

## Checklist Inicial

1. Ler `AGENTS.md`.
2. Mapear arquivos relacionados com `rg --files`.
3. Identificar a camada correta da mudanca.
4. Procurar implementacao existente antes de criar arquivo novo.
5. Corrigir desvios apenas dentro do escopo da tarefa.

## Separacao De Responsabilidades

- `screens/`: montagem de UI, callbacks de tela e navegacao.
- `components/`: UI reutilizavel sem regra de negocio.
- `state/`: dados, mutacoes e comportamento de dominio.
- `services/`: chamadas HTTP, API client e acesso externo.
- `core/`: rotas, tema, config, permissoes, sessao, storage e utilitarios.
- `models/`: entidades, DTOs e dados mockados.

## Regras

- Nunca criar pastas fora do padrao sem justificativa forte.
- Nunca misturar chamadas HTTP em screen/component.
- Nunca colocar regra de negocio em components.
- Nunca duplicar state ou service existente.
- Nunca criar arquivo generico quando ha dominio claro.
- Preferir evoluir arquivos existentes a criar paralelos.

## Naming

- Services: `<dominio>_service.py`.
- State: `<dominio>_state.py`.
- Screens: `list_screen.py`, `form_screen.py`, `detail_screen.py`, `screen.py` quando ja for padrao do dominio.
- Components: nome pelo papel visual, como `product_table.py`, `customer_dialog.py`, `section_card.py`.

## Correcao De Desvios

- Se uma screen chamar API, mover a chamada para service.
- Se um component tiver regra de negocio, mover para state ou callback da screen.
- Se uma regra de comportamento estiver duplicada, centralizar no state apropriado.
- Se uma constante visual estiver hardcoded, usar `core.theme` quando existir.
- Se a mudanca exigir refatoracao ampla, apresentar plano antes.

## Validacao

- Conferir que a mudanca respeita camadas.
- Conferir imports e nomes.
- Conferir que componentes existentes foram considerados.
- Conferir que o sistema continua simples e legivel.
