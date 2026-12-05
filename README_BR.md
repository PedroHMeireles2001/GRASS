# GRASS - RPG de Texto Potenciado por IA 🐉🤖

O **GRASS** é um jogo de RPG de texto inovador construído em Python. Utiliza a biblioteca **Pygame** para a interface gráfica e integra Inteligência Artificial (Modelos de Linguagem - LLMs) para gerar dinamicamente a narrativa, interagir com o jogador e gerir os eventos do mundo.

## 🤖 Uso de IA

Antes de 3 de dezembro de 2026, eu usava IA no desenvolvimento do GRASS apenas para criar arte e me ajudar na programação, principalmente com código repetitivo (*boilerplate*) e correção de bugs. Eu definia e conduzia cada tarefa. A IA não tinha autonomia.

Depois dessa data, passei a dar à IA mais autonomia para implementar o que planejo para o jogo. Com o pouco tempo livre que tenho para desenvolver o GRASS, levar o projeto adiante seria inviável sem essa ajuda.

**As decisões de game design e de arquitetura de código continuam sendo minhas.** Sou eu quem define como o jogo deve funcionar, como o código deve ser organizado e o que entra na versão final. Vou usar minha experiência como desenvolvedor de jogos para avaliar o que a IA produz e descartar o que não serve ao GRASS. É assim que vou impedir que o projeto vire *AI slop*.

## ✨ Funcionalidades

* **Narrativa Dinâmica:** O mundo reage às suas ações com textos gerados por IA em tempo real.
* **Criação de Personagens:** Escolha atributos, classes e raças para moldar a sua jornada (`CharacterCreator.py`).
* **Sistema de Combate:** Lute contra entidades e monstros num sistema que mistura mecânicas clássicas de RPG com consequências narrativas (`CombatScene.py`, `combat.py`).
* **Interface Gráfica Personalizada:** Elementos de UI construídos de raiz sobre o Pygame, incluindo botões, barras de vida, caixas de texto e imagens estáticas.
* **Gestão de Inventário:** Colete, utilize e venda itens (`Item.py`, `player.py`).

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.12–3.14
* **Motor Gráfico/UI:** Pygame
* **Integração IA:** OpenAI API (ou compatível, dependendo da configuração no motor de IA)

## 📁 Estrutura do Projeto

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
│   └── constants.py        # Variáveis e configurações globais
├── build_windows.sh        # Script de compilação/empacotamento para Windows
└── requirements.txt        # Dependências do projeto

```

## 🚀 Como Executar Localmente

### Pré-requisitos

1. Ter o **Python 3.12–3.14** instalado.
2. Uma chave de API válida para o modelo de linguagem (ex: OpenAI API Key).

### Instalação

1. Clone este repositório:

```bash
git clone https://github.com/pedrohmeireles2001/grass.git
cd grass

```

2. Crie e ative um ambiente virtual (recomendado):

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate

```

3. Instale as dependências listadas no ficheiro `requirements.txt`:

```bash
pip install -r requirements.txt

```

### Configuração da API Key

O jogo necessita de uma variável de ambiente configurada para autenticar os pedidos à IA. Defina a sua chave antes de iniciar o jogo:

**No Windows (PowerShell):**

```powershell
$env:OPENAI_API_KEY="SUA_CHAVE_API_AQUI"

```

**No Linux/macOS:**

```bash
export OPENAI_API_KEY="SUA_CHAVE_API_AQUI"

```


### Iniciar o Jogo

Com as dependências instaladas e a chave configurada, execute o script principal:

```bash
python grass/src/main.py

```

## 🎮 Contribuição e Expansão

Sendo o código modular, é fácil adicionar novos conteúdos:

* Adicione novos monstros em `src/model/monster.py`.
* Crie novas raças ou classes explorando `src/model/race.py` e `classes.py`.
* Expanda os utilitários de interface dentro de `src/engine/ui/`.

## Recursos de sessão

Use **Save** no chat e **Continue** no menu para salvar e retomar a ficha, o cenário e a conversa. Os arquivos ficam em `saves/` e o histórico diário em `backups/`, relativos ao diretório de execução.

Em **Options**, ajuste o volume, ative os dados físicos ou abra o assistente de mundos. O assistente cria cenários JSON com `system_prompt` e `initial_message`. Você pode aplicar o cenário à sessão ou exportá-lo em `worldgen/`.

O Mestre aceita OpenAI, OpenRouter, Ollama e Gemini. Configure o provedor em **Options**. Para Gemini, use a variável de ambiente `GEMINI_API_KEY`. As preferências salvas pela interface ficam em `grass/src/options.local.json`.

## Contribuintes

**[Lincoln Costa (@Lincao-3D)](https://github.com/Lincao-3D)** desenvolveu o assistente de criação de mundos, o sistema de salvamento e retomada de partidas, os backups de conversa, o modo de dados físicos e melhorias na interface e no áudio do GRASS. Sua contribuição original está no [PR #4](https://github.com/PedroHMeireles2001/GRASS/pull/4) e foi integrada à `main` pelo [PR #5](https://github.com/PedroHMeireles2001/GRASS/pull/5).
