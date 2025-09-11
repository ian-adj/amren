import discord
from classes.amren import Amren
from discord.ext import commands

# Initialize Amren with optional arguments such as additional intents, debug, and verbose flags
args = {}

if __name__ == "__main__":
    amren = Amren(**args)
    amren.run()
