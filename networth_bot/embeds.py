"""Discord embeds of a networth: the overview and one embed per category."""

from typing import List, Optional

import discord
from discord.utils import escape_markdown

from . import fmt
from .networth import BAZAAR, CATEGORY, Networth, PricedItem

ACCENT = 0xF0B232  # coin gold
ERROR = 0xED4245
BLANK = "​"
TOP_OVERVIEW = 6
TOP_CATEGORY = 15


def _author(nw: Networth) -> str:
    return f"{nw.player} · Profil {nw.profile}"


def _footer(nw: Networth, items: int, unpriced: int) -> str:
    parts = [f"{fmt.items(items)} bewertet"]
    if unpriced:
        parts.append(f"{unpriced} ohne Preis")
    return " · ".join(parts)


def _lines(rows: List[PricedItem]) -> List[str]:
    """`  968M` Name — values right-aligned in a code span, bazaar fallbacks marked"""
    width = max((len(fmt.coins(r.value)) for r in rows), default=0)
    out = []
    for r in rows:
        mark = " *(Bazaar)*" if r.source == BAZAAR else ""
        out.append(f"`{fmt.coins(r.value):>{width}}` {escape_markdown(r.display)}{mark}")
    return out


def overview(nw: Networth, avatar: Optional[str] = None) -> discord.Embed:
    lines = [f"📦 Items **{fmt.coins(nw.items_value)}** · 🪙 Coins **{fmt.coins(nw.purse + nw.bank)}**"]
    if nw.game_mode:
        lines.append(f"♻️ {nw.game_mode}-Profil")
    if not nw.api_inventory:
        lines.append("⚠️ Die Inventar-API ist ausgeschaltet: nur Coins, Pets und Säcke sind sichtbar.")
    e = discord.Embed(title=f"💰 {fmt.coins(nw.total)} Networth", description="\n".join(lines), color=ACCENT, timestamp=nw.priced_at)
    e.set_author(name=_author(nw))
    if avatar:
        e.set_thumbnail(url=avatar)

    fields = [("👛 Purse", fmt.coins(nw.purse), None), ("🏦 Bank", fmt.coins(nw.bank), None)]
    fields += [(f"{c.emoji} {c.label}", fmt.coins(value), n) for c, value, n in nw.categories()]
    for name, value, n in fields:
        e.add_field(name=name, value=f"**{value}**" + (f"\n{fmt.items(n)}" if n is not None else "\nCoins"), inline=True)
    for _ in range(-len(fields) % 3):  # fill the last row, so the top list starts on its own line
        e.add_field(name=BLANK, value=BLANK, inline=True)

    top = nw.top(TOP_OVERVIEW)
    if top:
        e.add_field(name="🏆 Wertvollste Items", value="\n".join(_lines(top)), inline=False)
    e.set_footer(text=_footer(nw, len(nw.items), nw.unpriced))
    return e


def category(nw: Networth, key: str, avatar: Optional[str] = None) -> discord.Embed:
    cat = CATEGORY[key]
    rows = [i for i in nw.items if i.category == key]
    value = sum(i.value for i in rows)
    top = nw.top(TOP_CATEGORY, key)
    lines = _lines(top)
    rest = [i for i in rows if i.value > 0][len(top):]
    if rest:
        lines.append(f"… und {len(rest)} weitere · **{fmt.coins(sum(i.value for i in rest))}**")
    if not lines:
        lines.append("Hier ist nichts mit Preis.")
    e = discord.Embed(title=f"{cat.emoji} {cat.label} · {fmt.coins(value)}", description="\n".join(lines), color=ACCENT, timestamp=nw.priced_at)
    e.set_author(name=_author(nw))
    if avatar:
        e.set_thumbnail(url=avatar)
    e.set_footer(text=_footer(nw, len(rows), sum(1 for i in rows if i.value <= 0)))
    return e


def error(message: str) -> discord.Embed:
    return discord.Embed(description=f"❌ {message}", color=ERROR)


def category_options(nw: Networth) -> List[discord.SelectOption]:
    return [
        discord.SelectOption(label=c.label, value=c.key, emoji=c.emoji, description=f"{fmt.coins(value)} · {fmt.items(n)}")
        for c, value, n in nw.categories()
    ]
