"""The Discord side: one slash command /networth and a category menu under the answer."""

import logging
from typing import Optional

import aiohttp
import discord
from discord import app_commands

from . import __version__, embeds
from .config import Config
from .errors import UserFacingError
from .hypixel import Hypixel
from .networth import Networth, compute
from .pricing import NoPriceApi, PriceClient

log = logging.getLogger(__name__)

COOLDOWN_SECONDS = 15.0


def make_prices(session: aiohttp.ClientSession, cfg: Config):
    if not cfg.price_api_url:
        log.warning("PRICE_API_URL is not set: only bazaar goods get a price")
        return NoPriceApi()
    return PriceClient(session, cfg.price_api_url, cfg.price_api_key, cfg.price_concurrency)


class CategorySelect(discord.ui.Select):
    def __init__(self, nw: Networth, avatar: Optional[str]):
        super().__init__(placeholder="Kategorie ansehen …", options=embeds.category_options(nw), min_values=1, max_values=1)
        self.nw = nw
        self.avatar = avatar

    async def callback(self, interaction: discord.Interaction) -> None:
        # ephemeral: everyone in the channel can look into the categories without spamming it
        await interaction.response.send_message(embed=embeds.category(self.nw, self.values[0], self.avatar), ephemeral=True)


class NetworthView(discord.ui.View):
    def __init__(self, nw: Networth, avatar: Optional[str]):
        super().__init__(timeout=900)
        self.message: Optional[discord.Message] = None
        if nw.categories():
            self.add_item(CategorySelect(nw, avatar))

    async def on_timeout(self) -> None:
        if self.message is None:
            return
        for child in self.children:
            child.disabled = True
        try:
            await self.message.edit(view=self)
        except discord.HTTPException:
            pass


class NetworthBot(discord.Client):
    def __init__(self, cfg: Config):
        super().__init__(intents=discord.Intents.none())
        self.cfg = cfg
        self.tree = app_commands.CommandTree(self)
        self.tree.on_error = self.on_app_command_error
        self.session: Optional[aiohttp.ClientSession] = None
        self.hypixel: Optional[Hypixel] = None
        self.prices = None
        self.tree.add_command(self._networth_command())

    async def setup_hook(self) -> None:
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=20),
            headers={"User-Agent": f"networth-bot/{__version__}"},
        )
        self.hypixel = Hypixel(self.session, self.cfg.hypixel_key)
        self.prices = make_prices(self.session, self.cfg)
        if self.cfg.guild_id:  # guild commands show up at once, global ones can take a while
            guild = discord.Object(id=self.cfg.guild_id)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

    async def close(self) -> None:
        await super().close()
        if self.session:
            await self.session.close()

    async def on_ready(self) -> None:
        log.info("logged in as %s (%s)", self.user, self.user.id if self.user else "?")

    def _networth_command(self) -> app_commands.Command:
        @app_commands.command(name="networth", description="Networth eines SkyBlock-Spielers: Coins, Items, Pets und Säcke")
        @app_commands.describe(spieler="Minecraft-Name", profil="Profilname, z. B. Mango (Standard: zuletzt gespieltes Profil)")
        @app_commands.checks.cooldown(1, COOLDOWN_SECONDS, key=lambda i: i.user.id)
        async def networth(interaction: discord.Interaction, spieler: str, profil: Optional[str] = None) -> None:
            await interaction.response.defer(thinking=True)
            try:
                nw = await compute(spieler, profil, self.hypixel, self.prices)
            except UserFacingError as e:
                await interaction.followup.send(embed=embeds.error(str(e)))
                return
            avatar = self.cfg.avatar_url(nw.uuid)
            view = NetworthView(nw, avatar)
            view.message = await interaction.followup.send(embed=embeds.overview(nw, avatar), view=view, wait=True)
            log.info("networth %s/%s = %d (%d items, %d unpriced)", nw.player, nw.profile, nw.total, len(nw.items), nw.unpriced)

        return networth

    async def on_app_command_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
        if isinstance(error, app_commands.CommandOnCooldown):
            text = f"Bitte noch {error.retry_after:.0f} s warten."
        else:
            log.exception("command failed", exc_info=error)
            text = "Da ist etwas schiefgelaufen. Bitte später nochmal versuchen."
        if interaction.response.is_done():
            await interaction.followup.send(embed=embeds.error(text), ephemeral=True)
        else:
            await interaction.response.send_message(embed=embeds.error(text), ephemeral=True)
