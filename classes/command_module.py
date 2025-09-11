import discord
from discord.ext import commands
from discord import app_commands
from typing import Callable, Awaitable, Any
import inspect

class CommandModule(commands.Cog):

    def __init__(self, bot, commandName: str, callback: Callable[..., Awaitable[Any]], **kwargs):
        # Initial
        self.bot = bot
        self.commandName = commandName
        # store the callback and validate it's async
        if not inspect.iscoroutinefunction(callback):
            raise TypeError("callback must be an async function (use 'async def')")
        self._callback = callback
        self.kwargs = kwargs

        # set flags for commands, inherit from bot flags, override with kwargs
        self.flags = {
            "enabled": True,
            # verbose status logging
            "verbose": kwargs.get("verbose", False) or getattr(bot, "verboseflag", False),
            # allow debugging output and behavior
            "debug": kwargs.get("debug", False) or getattr(bot, "debugflag", False),
            # hide command from help output (not used by slash but kept for parity)
            "hidden": kwargs.get("hidden", False),
        }

        # Slash command configuration
        self.description = kwargs.get("description", f"/{self.commandName}")
        self.ephemeral_default = kwargs.get("ephemeral", True)

        # Remove any existing slash command with the same name to avoid duplicates on reload
        try:
            self.bot.tree.remove_command(self.commandName, type=app_commands.Command)
        except Exception:
            pass

        async def _slash_entry(interaction: discord.Interaction):
            if not self.flags["enabled"]:
                if not interaction.response.is_done():
                    await interaction.response.send_message(
                        f"The command `{self.commandName}` is currently disabled.", ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f"The command `{self.commandName}` is currently disabled.", ephemeral=True
                    )
                return

            # Provide a ctx-like shim to keep callback compatibility
            class _CtxShim:
                def __init__(self, inter: discord.Interaction, ephemeral_default: bool):
                    self.interaction = inter
                    self._responded = False
                    self._ephemeral_default = ephemeral_default
                    # common attrs some callbacks may use
                    self.author = inter.user
                    self.user = inter.user
                    self.channel = inter.channel
                    self.guild = inter.guild
                    self.bot = inter.client

                async def send(self, content: str | None = None, **kwargs):
                    ephemeral = kwargs.pop("ephemeral", self._ephemeral_default)
                    if not self._responded and not self.interaction.response.is_done():
                        self._responded = True
                        await self.interaction.response.send_message(content or "", ephemeral=ephemeral, **kwargs)
                    else:
                        await self.interaction.followup.send(content or "", ephemeral=ephemeral, **kwargs)

            # Prefer passing Interaction directly if the callback expects it
            try:
                params = list(inspect.signature(self._callback).parameters.values())
                if params and (params[0].annotation is discord.Interaction or params[0].name in {"interaction", "inter"}):
                    await self._callback(interaction)
                else:
                    ctx = _CtxShim(interaction, self.ephemeral_default)
                    await self._callback(ctx)
            except Exception as e:
                if self.flags["debug"]:
                    print(f"Error in /{self.commandName}: {e}")
                raise

        # Create and add the slash command
        self._slash_command = app_commands.Command(
            name=self.commandName,
            description=self.description,
            callback=_slash_entry,
        )
        self.bot.tree.add_command(self._slash_command)

    # Prefix command path removed; CommandFossil now registers true slash commands.

    def cog_unload(self):
        # remove the dynamically added slash command when the cog unloads
        try:
            self.bot.tree.remove_command(self.commandName, type=app_commands.Command)
        except Exception:
            pass

    @commands.Cog.listener()
    async def on_ready(self):
        if self.flags["verbose"]:
            print(f'Cog {self.commandName} is ready.')
