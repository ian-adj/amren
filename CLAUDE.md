# CLAUDE.md — Amren Discord Bot Framework

This file provides guidance for AI assistants working on the Amren codebase.

## Project Overview

**Amren** is a lightweight Python framework for building Discord bots using slash commands. It provides a thin abstraction layer over [discord.py](https://discordpy.readthedocs.io/) with dynamic module loading, environment management, and a flexible command registration API.

**License**: Proprietary — non-commercial, personal use only (see `license.txt`).

---

## Repository Structure

```
amren/
├── main.py                  # Entry point: instantiate and run the bot
├── requirements.txt         # Python dependencies (discord.py, python-dotenv)
├── classes/
│   ├── __init__.py
│   ├── amren.py             # Core Amren bot class (orchestration, env setup, module loading)
│   └── command_module.py    # CommandModule Cog abstraction (wraps callbacks as slash commands)
├── modules/
│   └── sample.py            # Example module — reference for creating new commands
├── license.txt              # Proprietary license
├── terms.txt                # Terms of Service
└── README.md                # Currently empty
```

---

## Key Classes and Their Responsibilities

### `classes/amren.py` — `Amren`

The top-level orchestrator. Responsible for:

- Validating/prompting for the `DISCORD_TOKEN` environment variable
- Configuring Discord intents (defaults: `message_content`, `guilds`; extendable via `additional_intents`)
- Discovering and loading all modules from the `modules/` directory at startup
- Syncing slash commands with Discord on `on_ready`
- Accepting bot-wide flags: `debug` (bool), `verbose` (bool)

**Run the bot:**
```python
from classes.amren import Amren

amren = Amren(debug=False, verbose=False, additional_intents=[])
amren.run()
```

### `classes/command_module.py` — `CommandModule`

A factory/wrapper that converts an async callback function into a Discord slash command Cog.

- Wraps any `async def callback(ctx, ...)` as a `discord.app_commands.command`
- Provides a `_CtxShim` for backward-compatible context object signatures
- Responses are **ephemeral by default**
- Supports enable/disable at runtime
- Per-command flags: `enabled` (bool), `verbose` (bool), `debug` (bool), `hidden` (bool)

**Creating a command:**
```python
from classes.command_module import CommandModule

async def my_callback(ctx):
    await ctx.send("Hello!")

module = CommandModule(name="hello", description="Say hello", callback=my_callback)
```

### `modules/sample.py` — Module Template

Every file in `modules/` must expose an `async def setup(bot)` function. This is the discord.py extension contract.

```python
from discord.ext import commands
from classes.command_module import CommandModule

class SampleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

async def my_callback(ctx):
    print("Command invoked")
    await ctx.send("Response text")

async def setup(bot):
    cog = SampleCog(bot)
    cmd = CommandModule(name="sample", description="A sample command", callback=my_callback)
    await bot.add_cog(cmd)
```

---

## Development Workflow

### Setup

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env      # If available; otherwise create manually
# Add: DISCORD_TOKEN=your_token_here
```

If `DISCORD_TOKEN` is not in `.env`, the bot will prompt for it interactively at startup and save it.

### Running

```bash
python main.py
```

### Adding a New Command Module

1. Create a new file in `modules/`, e.g. `modules/mycommand.py`
2. Define your async callback function
3. Create a `CommandModule` instance
4. Export `async def setup(bot)` that calls `await bot.add_cog(cmd)`
5. Restart the bot — modules are loaded automatically via filesystem discovery

### No Build Step

There is no compilation, bundling, or build process. This is a pure Python project run directly.

---

## Conventions

### Python Style

- **Classes**: PascalCase (`Amren`, `CommandModule`, `SampleCog`)
- **Methods/functions**: snake_case (`run_bot`, `load_modules`, `setup_env`)
- **Private members**: leading underscore (`_callback`, `_slash_entry`, `_CtxShim`)
- **Async everywhere**: All Discord interactions and module setup functions must be `async`

### Discord.py Patterns

- Use **slash commands only** — no prefix (`!`) commands
- Commands registered via `bot.tree.add_command()` (handled internally by `CommandModule`)
- All commands go through `CommandModule` for consistency
- Responses default to **ephemeral** (only visible to the invoking user)

### Module Structure

- Each module = one `.py` file in `modules/`
- One `commands.Cog` subclass per module
- One `async def setup(bot)` per module (required by discord.py loader)
- Keep modules focused: one logical feature per module

### Environment Variables

- Sensitive config (e.g. `DISCORD_TOKEN`) lives in `.env` (never commit this)
- `.env` is loaded automatically by the `Amren` class via `python-dotenv`

---

## Testing

There is currently no test suite. When adding tests:

- Use `pytest` (add to `requirements.txt`)
- Place tests in a `tests/` directory
- Mock Discord API interactions — do not make live API calls in tests

---

## Dependencies

| Package | Purpose |
|---|---|
| `discord.py` | Discord API client and Cog/command framework |
| `python-dotenv` | Load environment variables from `.env` |

---

## What Not to Do

- Do not commit `.env` files or tokens
- Do not use prefix-based commands (only slash commands)
- Do not add blocking (non-async) code in command callbacks
- Do not modify `requirements.txt` without updating the venv
- Do not push to `master` directly — use feature branches
