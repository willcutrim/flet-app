# AGENTS.md

Este arquivo define as instrucoes padrao para agentes Codex trabalhando neste projeto.
Antes de alterar qualquer codigo, leia este arquivo e respeite a arquitetura existente.

## Projeto

Sistema de vendas e PDV construido com Flet no frontend.
O backend sera integrado futuramente por uma API em Django.

O projeto atual concentra a interface, estados locais, servicos de acesso a dados e modelos em `src/`.
A evolucao deve preservar essa separacao para facilitar a integracao posterior com a API.

## Estrutura

`src/core/`
: Configuracoes centrais, rotas, tema, sessoes, permissoes, storage e utilitarios.
  Use este modulo para constantes globais, navegacao, configuracao de app e regras compartilhadas de infraestrutura.

`src/screens/`
: Telas do sistema organizadas por dominio, como `dashboard`, `products`, `customers`, `sales`, `cash_register`, `users`, `settings` e `login`.
  Screens montam UI e coordenam eventos de tela, mas nao devem concentrar regras de negocio nem chamadas HTTP diretas.

`src/components/`
: Componentes reutilizaveis de UI, separados por responsabilidade:
  `layout`, `buttons`, `cards`, `dialogs`, `feedback`, `fields` e `tables`.
  Components devem ser pequenos, previsiveis e sem regra de negocio.

`src/services/`
: Camada de comunicacao e acesso a dados.
  Centralize aqui chamadas de API, uso de `api_client.py` e operacoes futuras com o backend Django.

`src/state/`
: Estado e comportamento da aplicacao.
  Estados como `cart_state.py`, `product_state.py`, `sale_state.py` e `auth_state.py` controlam dados, mutacoes e regras de fluxo usadas pelas telas.

`src/models/`
: Modelos, entidades e dados mockados usados pelo app.
  Mantenha estruturas de dados e modelos de dominio aqui. DTOs tambem existem em `src/dto/` e `src/models/dto/`; siga o padrao ja usado antes de criar novos arquivos.

`src/theme/`
: Tokens e definicoes visuais complementares.
  Sempre confira tambem `src/core/theme.py`, que e usado diretamente por boa parte dos componentes atuais.

`tests/`
: Testes automatizados por camada, atualmente separados em `core`, `services` e `state`.

## Regras De Arquitetura

- Screens nao fazem chamadas HTTP diretas.
- Services centralizam comunicacao com API e acesso externo a dados.
- Components nao possuem regra de negocio.
- State controla dados, mutacoes e comportamento de dominio.
- Core contem configuracoes, rotas, tema central, permissoes, sessao, storage e utilitarios.
- Models e DTOs descrevem dados; nao devem acionar navegacao, UI ou chamadas HTTP.
- Navegacao deve usar `core.routes.navigate` e constantes de rota existentes.
- Regras de permissao devem ficar em `core.permissions` ou em state/service apropriado, nao espalhadas em componentes.

## Padroes Obrigatorios

- Use nomes especificos e consistentes:
  `product_service.py`, `cart_state.py`, `customer_table.py`, `product_dialog.py`, `list_screen.py`, `form_screen.py`.
- Evite nomes genericos como `helpers.py`, `manager.py`, `new_screen.py`, `utils2.py` ou `component.py`.
- Prefira editar arquivos existentes quando o comportamento pertencer a uma estrutura ja criada.
- Crie arquivos novos apenas quando houver uma responsabilidade clara e alinhada com a arquitetura.
- Mantenha codigo simples, direto e facil de ler.
- Nao introduza overengineering, frameworks extras ou abstracoes sem necessidade real.
- Evite duplicacao de UI e de regra de negocio.
- Preserve imports absolutos no padrao atual do projeto, como `from components...`, `from core...`, `from state...`.
- Mantenha o codigo em ASCII, salvo quando o arquivo existente ja usar caracteres acentuados.

## Regras Para O Codex

- Antes de criar codigo, analise a estrutura existente com `rg --files`, `find` ou leitura dos modulos relacionados.
- Nunca crie arquivos fora do padrao de pastas do projeto.
- Sempre reutilize components, state, services, models e rotas existentes quando aplicavel.
- Prefira alteracoes pequenas e localizadas.
- Nao refatore o projeto inteiro para resolver uma demanda pontual.
- Nao altere codigo funcional sem necessidade para a tarefa.
- Para mudancas grandes, primeiro apresente um plano objetivo e so depois implemente.
- Se encontrar desvio de arquitetura durante uma tarefa, corrija apenas o necessario para a entrega atual.
- Se uma decisao afetar varias camadas, explicite a responsabilidade de cada arquivo antes de editar.

## Regras Especificas Do Flet

- Use apenas componentes Flet (`ft.*`) e componentes locais baseados em Flet.
- Nao use HTML, CSS, JavaScript ou templates web dentro das telas Flet.
- Monte layouts com `ft.Row`, `ft.Column`, `ft.Container`, `ft.Stack`, `ft.ResponsiveRow` e controles Flet equivalentes.
- Use `app_shell` para telas autenticadas com estrutura principal do app.
- Use `page_header` para cabecalhos de paginas internas.
- Use `section_card` para agrupar blocos de conteudo.
- Use botoes e campos existentes em `src/components/` antes de criar novos.
- Siga o tema centralizado em `src/core/theme.py` e, quando aplicavel, os tokens em `src/theme/`.
- Nao hardcode cores, espacamentos ou bordas quando ja houver constante no tema.
- Mantenha layouts limpos, responsivos e sem poluicao visual.

## Instrucoes Globais

- Sempre verificar se ja existe codigo antes de criar algo novo.
- Sempre seguir o padrao visual do projeto.
- Evitar duplicacao.
- Manter consistencia de naming.
- Priorizar simplicidade.
- Preservar a separacao entre UI, state, services, core e models.
- Validar mudancas com testes ou, quando nao houver teste aplicavel, com uma checagem estatica simples.

## Tarefas Grandes

Para tarefas com impacto em multiplas telas, estados, services ou componentes:

1. Mapear arquivos existentes relacionados.
2. Gerar um plano curto com escopo, arquivos provaveis e riscos.
3. Implementar em passos pequenos.
4. Reutilizar padroes visuais e arquiteturais existentes.
5. Verificar se nenhuma camada assumiu responsabilidade indevida.

## Skills Do Projeto

As skills locais ficam em `.agents/skills/`.

- `flet-screen-builder`: criar telas no padrao Flet do projeto.
- `flet-form-pattern`: criar formularios consistentes.
- `pdv-builder`: criar ou melhorar telas de PDV.
- `project-structure-guardian`: proteger a arquitetura e separacao de responsabilidades.

Use essas skills como guias reutilizaveis quando a tarefa corresponder ao escopo delas.
