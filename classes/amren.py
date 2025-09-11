import os
import asyncio
import inspect
from dotenv import load_dotenv, dotenv_values
import discord
from discord.ext import commands

class Amren():

    def __init__(self, **kwargs):
        self.bot = None
        self.token = None
        self.additional_intents = kwargs.get("additional_intents", discord.Intents.none())
        self.botflags = {
            "debug": kwargs.get("debug", False),
            "verbose": kwargs.get("verbose", False)
        }
    
    def run(self):
        self.validate_env()
        self.setup_env()
        self.setup_bot()
        self.load_modules()
        self.run_bot()

    def setup_env(self):
        load_dotenv()
        self.token = os.getenv("DISCORD_TOKEN")

    def validate_env(self):
        # create .env if it doesn't exist
        if not os.path.exists(".env"):
            response = input("'.env' file not found. Would you like to create it now? (y/n): ").strip().lower()
            if response == 'y':
                with open(".env", "w") as f:
                    f.write("DISCORD_TOKEN=\n")
            else:
                print("'.env' file not found. Exiting.")
                exit(1)
        # prompt for DISCORD_TOKEN if not set
        config = dotenv_values(".env")
        token = config.get("DISCORD_TOKEN", "")
        if not token or token.strip() == "":
            response = input("'DISCORD_TOKEN' not found or empty in .env. Would you like to add it now? (y/n): ").strip().lower()
            if response == 'y':
                new_token = input("Enter your DISCORD_TOKEN: ").strip()
                # Rewrite .env ensuring only one DISCORD_TOKEN entry
                lines = []
                if os.path.exists(".env"):
                    with open(".env", "r") as f:
                        for line in f:
                            if line.lstrip().startswith("DISCORD_TOKEN="):
                                continue  # remove any existing entries
                            lines.append(line)
                    lines.append(f"DISCORD_TOKEN={new_token}\n")
                    with open(".env", "w") as f:
                        f.writelines(lines)
            else:
                print("'DISCORD_TOKEN' is required. Exiting.")
                exit(1)
        print("Environment variables are set up.")

    def setup_bot(self):
        # Setup default intents
        default_intents = discord.Intents.default()
        default_intents.message_content = True
        default_intents.guilds = True

        # Merge default intents with any additional intents
        intents = default_intents | self.additional_intents

        # Initialize bot with merged intents
        self.bot = commands.Bot(command_prefix="/", intents=intents)

        # Add custom flags to the bot instance
        self.bot.debugflag = self.botflags["debug"]
        self.bot.verboseflag = self.botflags["verbose"]

        @self.bot.event
        async def on_ready():
            print(f'Logged in as {self.bot.user} (ID: {self.bot.user.id})')
            print('------')
            print("Guilds:", [g.name for g in self.bot.guilds])
            print('------')
            try:
                synced = await self.bot.tree.sync()
                print(f"Synced {len(synced)} command(s)")
            except Exception as e:
                print(e)

    def load_modules(self):
        for filename in os.listdir('./modules'):
            if filename.endswith('.py'):
                module_name = f'modules.{filename[:-3]}'
                try:
                    result = self.bot.load_extension(module_name)
                    # In newer discord.py versions, load_extension is a coroutine
                    if inspect.iscoroutine(result):
                        asyncio.run(result)
                    if self.botflags["verbose"]:
                        print(f"Loaded module: {module_name}")
                except Exception as e:
                    print(f"Failed to load module {module_name}: {e}")

    def run_bot(self):
        self.bot.run(self.token)
