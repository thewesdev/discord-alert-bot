from db.database import Database
from discord.ext import commands
from dotenv import load_dotenv
import asyncio
import discord
import os

class DiscordBot():
    def __init__(self, db : Database):
        self.db = db
        
        load_dotenv()
        self.TOKEN = os.getenv("TOKEN").strip()
        
        self.intents = discord.Intents.default()
        self.intents.message_content = True
        self.intents.guilds = True
        self.intents.messages = True

        self.bot = commands.Bot(command_prefix="/", intents=self.intents)

        self.bot.tree.command(
            name="set_channel",
            description="Set this channel for bot notifications."
        )(self.__set_channel)
        self.bot.tree.command(
            name="unset_channel",
            description="Remove this channel from the notification list."
        )(self.__unset_channel)

        @self.bot.event
        async def on_ready():
            print(f'\033[35m[DISCORD BOT]\033[0m Bot Started: {self.bot.user}')

            try:
                commands = await self.bot.tree.sync()
                for command in commands:
                    print(f'\033[35m[DISCORD BOT]\033[0m {command.name} Set')
            except Exception as e:
                print(f'\033[35m[DISCORD BOT]\033[0m Sync Commands Failed: {e}')
    
    async def __set_channel(self, interaction : discord.Interaction):
        if interaction.user.guild_permissions.administrator:
            guild_id = interaction.guild.id
            channel_id = interaction.channel.id
            self.db.add_channel(guild_id, channel_id)
            print('\033[35m[DISCORD BOT]\033[0m Channel Saved')
            await interaction.response.send_message(content="✅ Channel set!", ephemeral=True)
        else:
            await interaction.response.send_message(content="❌ Only administrators!", ephemeral=True)
    
    async def __unset_channel(self, interaction : discord.Interaction):
        if interaction.user.guild_permissions.administrator:
            guild_id = interaction.guild.id
            self.db.delete_channel(guild_id)
            print('\033[35m[DISCORD BOT]\033[0m Channel Deleted')
            await interaction.response.send_message(content="✅ Channel unset!", ephemeral=True)
        else:
            await interaction.response.send_message(content="❌ Only administrators!", ephemeral=True)
    
    async def __send_message_loop(self):
        await self.bot.wait_until_ready()

        while not self.bot.is_closed():
            while not self.db.has_any_product():
                print('\033[35m[DISCORD BOT]\033[0m Waiting For Products To Be Scraped And Saved...')
                await asyncio.sleep(60 * 20)
                continue
            
            channels = self.db.get_all_channels()

            for (CHANNEL_ID,) in channels:
                channel = self.bot.get_channel(CHANNEL_ID)

                if channel:
                    product : tuple[str, str, str, float, float, int, int] = self.db.get_random_product()

                    if not product:
                        print('\033[35m[DISCORD BOT]\033[0m No Products Found, Skipping Message Sending')
                        continue

                    embed = discord.Embed(
                        title=product[1],
                        url=product[0],
                        color=discord.Color.green()
                    )

                    embed.add_field(
                        name="💳 Preço no cartão a vista (1x)",
                        value=f"R$ {product[4]:.2f} ({product[5]}% de desconto aplicado)",
                        inline=False
                    )

                    embed.add_field(
                        name="💳 Preço no cartão parcelado",
                        value=f"R$ {product[4]:.2f} em até {product[6]}x de R$ {(product[4] / product[6]):.2f}",
                        inline=False
                    )

                    embed.add_field(
                        name="💸 Preço no Pix",
                        value=f"R$ {product[3]:.2f} ({round(((product[4] - product[3]) / product[4]) * 100)}% de desconto aplicado)",
                        inline=False
                    )

                    embed.set_image(url=product[2])

                    embed.set_footer(text="Kabum Ofertas 🔔")

                    self.db.mark_product_as_sent(product)
                    print(f'\033[35m[DISCORD BOT]\033[0m Product Marked As Sent: {product[1][:30]}...')

                    print('\033[35m[DISCORD BOT]\033[0m Sending Message...')
                    await channel.send(embed=embed)

            await asyncio.sleep(60 * 45)
    
    async def start_bot(self):
        asyncio.create_task(self.__send_message_loop())
        await self.bot.start(token=self.TOKEN, reconnect=True)
