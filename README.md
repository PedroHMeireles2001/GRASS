# GRASS – An AI-Powered Text RPG 🐉🤖

[Leia em português (Brasil)](README_BR.md)

**GRASS** is a text-based role-playing game built with Python. It uses **Pygame** for its graphical interface and large language models (LLMs) to tell the story as it unfolds, interact with the player, and manage events in the game world.

## 🤖 How I Use AI

Before December 3, 2026, I used AI only to create artwork and help me write code, mainly for boilerplate and bug fixes. I defined each task and guided it from start to finish. The AI had no autonomy.

After that date, I started giving AI more autonomy to implement my plans for the game. With the little free time I have to develop GRASS, I couldn't keep the project going without that help.

**Game design and code architecture decisions are still mine.** I decide how the game plays, how the code is organized, and what makes it into the final release. I'll draw on my experience as a game developer to judge what the AI produces and discard anything that doesn't serve GRASS. That's how I'll keep this project from turning into *AI slop*.

## ✨ Features

* **Dynamic storytelling.** The world responds to your actions through AI-generated text in real time.
* **Character creation.** Choose your attributes, class, and race to shape your journey (`CharacterCreator.py`).
* **Combat.** Battle creatures and monsters in a system that combines classic RPG mechanics with consequences for the story (`CombatScene.py`, `combat.py`).
* **Custom interface.** The UI is built from scratch with Pygame and includes buttons, health bars, text boxes, and static images.
* **Inventory management.** Collect, use, and sell items (`Item.py`, `player.py`).

## 🛠️ Technology

* **Language** — Python 3.12–3.14
* **Graphics and UI** — Pygame
* **AI integration** — The OpenAI API or a compatible API, depending on how the AI engine is configured

## 📁 Project Structure

The project is organized into two parts. The game engine handles the interface and game loop, while the domain model defines the RPG rules.

```text
GRASS/
├── assets/                 # Images, sounds, and fonts
├── src/
│   ├── engine/             # UI logic, scenes, main loop, and AI integration
│   │   ├── ai/             # AI communication and token streaming
│   │   ├── scene/          # Scene management (menu, combat, chat, etc.)
│   │   └── ui/             # UI components (buttons, text, and bars)
│   ├── model/              # RPG rules and domain objects (players, monsters, items, and classes)
│   ├── main.py             # Application entry point
│   └── constants.py        # Global variables and settings
├── build_windows.sh        # Windows build and packaging script
└── requirements.txt        # Project dependencies
```

## 🚀 Running the Game Locally

### Prerequisites

1. **Python 3.12–3.14**
2. A valid API key for your language model, such as an OpenAI API key

### Installation

1. Clone the repository.

   ```bash
   git clone https://github.com/pedrohmeireles2001/grass.git
   cd grass
   ```

2. Create and activate a virtual environment (recommended).

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies listed in `requirements.txt`.

   ```bash
   pip install -r requirements.txt
   ```

### API Key Setup

The game uses an environment variable to authenticate requests to the language model. Set your key before starting the game.

**Windows (PowerShell)**

```powershell
$env:OPENAI_API_KEY="YOUR_API_KEY_HERE"
```

**Linux/macOS**

```bash
export OPENAI_API_KEY="YOUR_API_KEY_HERE"
```


### Starting the Game

Once you've installed the dependencies and set your API key, run the main script.

```bash
python grass/src/main.py
```

## 🎮 Contributing and Extending the Game

The modular code makes it easy to add new content.

* Add monsters in `src/model/monster.py`.
* Create races or classes in `src/model/race.py` and `classes.py`.
* Extend the UI components in `src/engine/ui/`.

## Sessions and world building

Use **Save** in chat and **Continue** on the main menu to resume a character, scenario and conversation. Saves go in `saves/` and daily chat backups in `backups/`. In **Options**, you can enable physical dice, adjust audio or create a JSON scenario with the world builder.

The narrator supports OpenAI, OpenRouter, Ollama and Gemini. To use Gemini, set `GEMINI_API_KEY`. The Options screen saves preferences in `grass/src/options.local.json`.

<a id="contribuintes"></a>

## Contributors

**[Lincoln Costa (@Lincao-3D)](https://github.com/Lincao-3D)** contributed the world builder, session saving and loading, chat backups, physical dice and UI and audio improvements. His original contribution was [PR #4](https://github.com/PedroHMeireles2001/GRASS/pull/4), integrated through [PR #5](https://github.com/PedroHMeireles2001/GRASS/pull/5).
