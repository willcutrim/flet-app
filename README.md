# Sistema de Vendas PDV

Frontend em Python com Flet para um sistema de vendas, com foco em PDV, produtos, clientes, vendas e usuarios por loja. A integracao com API externa sera feita futuramente por uma API Django.

Este documento serve como guia de arquitetura e padrao de desenvolvimento para pessoas desenvolvedoras e para agentes de IA trabalhando no projeto.

## Estrutura do Projeto

```text
flet_app/
├── src/
│   ├── app.py
│   ├── main.py
│   ├── core/
│   ├── screens/
│   ├── components/
│   ├── services/
│   ├── state/
│   ├── models/
│   ├── dto/
│   ├── theme/
│   └── assets/
├── tests/
├── pyproject.toml
└── README.md
```

### `src/app.py`

Inicializacao principal da aplicacao Flet. Deve configurar tema, janela, rotas iniciais e comportamento base do app.

### `src/main.py`

Ponto de entrada do projeto Flet quando usado pela configuracao padrao do framework.

### `src/core/`

Base tecnica do sistema. Centraliza configuracoes, constantes, rotas, sessao, storage e utilitarios gerais.

Use esta pasta para codigo compartilhado que nao pertence a uma tela, componente, service ou estado especifico.

### `src/screens/`

Telas da aplicacao separadas por dominio.

Exemplos:

- `login/`
- `dashboard/`
- `products/`
- `customers/`
- `sales/`
- `settings/`

Screens montam a interface da pagina e coordenam eventos de tela. Elas nao devem conter regra de negocio pesada nem fazer requisicoes HTTP diretas.

### `src/components/`

Componentes visuais reutilizaveis, separados por tipo.

Exemplos:

- `layout/`: shell, sidebar, header e containers estruturais
- `buttons/`: botoes reutilizaveis
- `fields/`: campos de formulario
- `dialogs/`: modais e confirmacoes
- `tables/`: tabelas reutilizaveis
- `cards/`: cards de produto, cliente, metricas e resumo
- `feedback/`: loading, empty state e mensagens

Components devem ser simples, reutilizaveis e sem regra de negocio.

### `src/services/`

Camada responsavel pela comunicacao com a API externa.

Cada dominio deve ter seu proprio service, por exemplo:

- `auth_service.py`
- `product_service.py`
- `customer_service.py`
- `sale_service.py`

Services devem usar o `api_client.py` para centralizar a comunicacao HTTP.

### `src/state/`

Gerenciamento de estado da aplicacao.

Exemplos:

- `app_state.py`
- `auth_state.py`
- `cart_state.py`
- `product_state.py`
- `customer_state.py`
- `sale_state.py`

Use esta camada para estado global, estado de autenticacao, carrinho do PDV e dados compartilhados entre telas.

### `src/models/`

Objetos de dados usados no frontend.

Exemplos:

- `user.py`
- `store.py`
- `product.py`
- `customer.py`
- `sale.py`
- `sale_item.py`
- `cart_item.py`

Models representam entidades usadas pela interface e pelo fluxo do frontend.

### `src/dto/`

Objetos de transferencia de dados entre frontend e API.

Use DTOs quando a estrutura recebida ou enviada para a API nao for exatamente igual ao model usado internamente na interface.

### `src/theme/`

Definicoes visuais compartilhadas, como cores, tipografia, espacamentos e tema do app.

### `src/assets/`

Arquivos estaticos usados pelo Flet, como imagens, icones e fontes.

### `tests/`

Testes automatizados do projeto, organizados por camada.

## Regras de Arquitetura

- Screens nao fazem requisicao HTTP direta.
- Services centralizam chamadas de API.
- `api_client.py` centraliza a configuracao e execucao de requisicoes HTTP.
- Components sao reutilizaveis e nao devem conter logica de negocio.
- State gerencia estado global e dados compartilhados entre telas.
- Core centraliza configuracoes, rotas, constantes, sessao e utilitarios.
- Models representam dados usados no frontend.
- DTOs representam dados enviados para ou recebidos da API.
- Cada dominio deve ficar isolado sempre que possivel.

## Padroes de Nomenclatura

### Telas

Use nomes claros com sufixo `_screen.py`.

Exemplos:

- `login_screen.py`
- `dashboard_screen.py`
- `list_screen.py`
- `form_screen.py`
- `detail_screen.py`
- `pos_screen.py`
- `checkout_screen.py`

### Services

Use o nome do dominio com sufixo `_service.py`.

Exemplos:

- `auth_service.py`
- `product_service.py`
- `customer_service.py`
- `sale_service.py`
- `store_service.py`
- `user_service.py`

### State

Use o nome do dominio com sufixo `_state.py`.

Exemplos:

- `app_state.py`
- `auth_state.py`
- `cart_state.py`
- `product_state.py`
- `customer_state.py`
- `sale_state.py`

### Components

Use nomes objetivos indicando o papel visual do componente.

Exemplos:

- `app_shell.py`
- `sidebar.py`
- `header.py`
- `primary_button.py`
- `search_field.py`
- `confirm_dialog.py`
- `product_table.py`
- `metric_card.py`
- `loading_view.py`

## Fluxo da Aplicacao

O fluxo padrao entre interface e API deve ser:

```text
Screen -> Service -> API Client -> API externa
```

Responsabilidades:

- Screen: monta tela, recebe eventos do usuario e chama services ou state.
- Service: executa operacoes do dominio e usa o API Client.
- API Client: centraliza detalhes de comunicacao HTTP.
- API externa: backend Django futuro.

Quando houver estado compartilhado:

```text
Screen -> State -> Service -> API Client -> API externa
```

## Regras de Desenvolvimento

- Escreva codigo simples e organizado.
- Evite duplicacao de codigo.
- Respeite a separacao de responsabilidades.
- Nao coloque regra de negocio dentro de components.
- Nao espalhe chamadas HTTP pelas screens.
- Nao misture configuracoes globais com codigo de tela.
- Prefira nomes explicitos em vez de nomes genericos.
- Mantenha arquivos pequenos e focados em uma responsabilidade.
- Antes de criar uma nova pasta ou abstracao, verifique se ela realmente simplifica o projeto.

## Tecnologias Utilizadas

- Python
- Flet
- Django como API externa futura

## Diretriz Geral

Este projeto deve crescer de forma simples. A arquitetura existe para manter clareza, facilitar manutencao e permitir evolucao do PDV sem acoplar interface, estado e comunicacao com API.
