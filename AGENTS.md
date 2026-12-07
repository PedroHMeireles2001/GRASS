# Instruções para agentes

## Resumo do projeto

O GRASS é um RPG de desktop feito com Pygame. O loop do jogo, a camada de cenas/UI, o modelo de domínio e o agente narrativo baseado em LangChain ficam em `grass/src`. Os módulos Python usam o namespace de importação `src.*`; execute e edite o código considerando essa organização.

A metadata do projeto exige Python `>=3.12,<3.15`; use Python 3.12 ou 3.13 quando possível. As dependências estão declaradas em `pyproject.toml`, e o arquivo de lock do Poetry é `poetry.lock`. `.vscode/settings.json` seleciona Poetry como gerenciador de ambiente e pacotes.

## Configuração e execução

Instale as dependências com Poetry a partir da raiz do repositório:

```powershell
poetry install
```

Também é possível instalá-las com pip:

```powershell
python -m pip install -r requirements.txt
```

Execute o jogo a partir do diretório que contém o pacote `src`:

```powershell
cd grass/src
poetry run python main.py
```

Esse caminho mantém a resolução de assets e os imports `src.*` alinhados com a implementação. A aplicação abre em tela cheia e pode ser fechada com Escape ou pelo controle de fechar da janela.

O jogo lê `options.json` a partir do diretório atual. Ao executar em `grass/src`, ele usa `grass/src/options.json`. As configurações de provedor/modelo são `llm_provider`, `model_name`, `openai_api_key`, `openrouter_api_key` e `ollama_base_url`. O fallback legado `debug_api_key` só é usado quando não existe arquivo de opções.

Configure credenciais dos provedores por variáveis de ambiente ou pela tela Options, em vez de adicioná-las ao código ou ao JSON versionado:

```powershell
$env:OPENAI_API_KEY="..."
$env:OPENROUTER_API_KEY="..."
$env:GRASS_DEBUG="1"
```

Não faça commit de API keys. `GRASS_DEBUG=1` ativa comportamentos de depuração e mensagens no console.

## Validação

Execute a suíte pytest a partir da raiz do repositório:

```powershell
poetry run pytest
```

Para executar um único teste, use `poetry run pytest tests/test_character.py::test_fill_missing_attribs_preserves_chosen_scores`. A verificação de sintaxe continua disponível com `python -m compileall -q grass/src`.

SEMPRE Crie testes em `grass/tests` depois de adicionar uma feature.

## Estrutura do Projeto

A arquitetura do projeto está dividida entre o Motor do Jogo (Engine) e o Modelo de Domínio (Model), garantindo uma boa organização:

```text
GRASS/
├── assets/                 # Imagens, sons e tipos de letra (fonts)
├── src/
│   ├── engine/             # Lógica de interface, cenas, loop principal e integração com IA
│   │   ├── ai/             # Scripts para comunicação e gestão de streaming de tokens da IA
│   │   ├── scene/          # Gestor de Cenas (Menu, Combate, Chat, etc.)
│   │   └── ui/             # Componentes de interface (Botões, Textos, Barras)
│   ├── model/              # Regras de negócio e domínio do RPG (Player, Monsters, Itens, Classes)
│   ├── main.py             # Ponto de entrada da aplicação
│   ├── utils.py            # Repositório de funções utilitárias
│   └── constants.py        # Variáveis e configurações globais
├── build_windows.sh        # Script de compilação/empacotamento para Windows
└── requirements.txt        # Dependências do projeto

```

## Convenções importantes

- Os imports do código executável usam nomes com raiz em `src` (por exemplo, `from src.model.player import Player`), pois `main.py` é executado como `grass/src/main.py`. Preserve esse estilo, salvo migração deliberada da organização dos pacotes. Existem alguns imports mistos com `grass.src.*`; não copie esses caminhos cegamente entre módulos.
- Os assets são resolvidos por `grass/src/utils.py` através de `get_assets_path()`, `get_default_font()` e `get_image()`. Novos assets ficam em `grass/assets`, e novos carregadores devem usar os helpers existentes em vez de assumir o diretório de trabalho.
- Cenas recebem `(screen, game)` e mantêm referências ao estado atual do jogo. Construa a UI em `build_scene`; coloque comportamento de eventos e callbacks na cena ou no widget correspondente.
- Transições de cena são controladas por `Game.change_scene(new_scene)` e `Game.back_scene()`. A transição e a conclusão de combate são stateful; preserve `previous_scene` e `eminent_combat` ao alterar o fluxo entre combate e chat.
- Estado de combate e turnos pertence a `model/combat.py`: ações temporizadas ficam em `action_queue`, o turno do jogador é representado por `is_player_turn`, e `_next_turn()` avança a iniciativa. A UI deve chamar métodos de combate em vez de resolver turnos independentemente.
- Definições de domínio usam registries/factories de módulo. Adicione ou atualize habilidades, monstros, efeitos e provedores LLM nos módulos de factory/registry existentes, em vez de criar tabelas de consulta paralelas.
- Modelos Pydantic definem os formatos enviados às ferramentas LangChain e os resultados de combate. Mantenha os schemas de argumentos das ferramentas em `tools.py` sincronizados com suas implementações e tipos Enum.
- `Combat`, `Entity`, `Player` e os métodos do toolkit alteram diretamente o estado de Pydantic/domínio. Ao adicionar comportamento threaded ao Chat, comunique-se por `token_queue` e preserve a verificação que impede submissões simultâneas.
- SEMPRE use type hints.
- A Cada nova feature: fazer em branch separada, MERGE FEITO POR HUMANOS.
- Use snake_case para nomear atributos, métodos, variáveis, arquivos e parâmetros, e em nome de classes use PascalCase.
- Use Enums ao invés de apenas string.
- Siga a definição PEP8
- Aplique os princípios do SOLID
- Evite números mágicos, crie constantes ao invés disto.
- Nomes de variáveis, funções e classes devem deixar claro o que representam ou fazem, evitando abreviações confusas ou nomes genéricos.
- DRY (Don't Repeat Yourself): evite duplicar a mesma regra ou lógica em vários lugares; se mudar, você só altera em um ponto.
- Menos comentários óbvios, mais clareza.
- Nomes de variáveis, funções e classes devem ser em inglês.
- Comentários em português.
