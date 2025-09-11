# Example subclass usage
from discord.ext import commands
from classes.command_module import CommandModule

async def sample_callback(ctx, *args, **kwargs):
    """A simple callback function for the sample command."""
    print("test successful")
    await ctx.send("test successful")

class SampleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Instantiate the CommandModule class to create a new command.
        self.sample_command = CommandModule(
            bot=bot,
            commandName='sample',
            callback=sample_callback,
            ephemeral=False,
        )

async def setup(bot):
    await bot.add_cog(SampleCog(bot))
