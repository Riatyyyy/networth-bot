"""python -m networth_bot.cli <spieler> [profil] — the same calculation in the terminal, without Discord."""

import asyncio
import sys

import aiohttp

from . import fmt
from .config import load
from .errors import UserFacingError
from .bot import make_prices
from .hypixel import Hypixel
from .networth import BAZAAR, compute


async def run(name: str, profile: str = None) -> int:
    cfg = load(require_discord=False)
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as session:
        hypixel = Hypixel(session, cfg.hypixel_key)
        prices = make_prices(session, cfg)
        try:
            nw = await compute(name, profile, hypixel, prices)
        except UserFacingError as e:
            print(f"Fehler: {e}", file=sys.stderr)
            return 1
    print(f"{nw.player} · Profil {nw.profile}{f' ({nw.game_mode})' if nw.game_mode else ''}")
    print(f"  Networth  {fmt.coins(nw.total):>7}")
    print(f"  Purse     {fmt.coins(nw.purse):>7}")
    print(f"  Bank      {fmt.coins(nw.bank):>7}")
    for cat, value, n in nw.categories():
        print(f"  {cat.label:<11} {fmt.coins(value):>7}  ({fmt.items(n)})")
    print("Wertvollste Items:")
    for item in nw.top(10):
        print(f"  {fmt.coins(item.value):>7}  {item.display}" + ("  (Bazaar)" if item.source == BAZAAR else ""))
    if nw.unpriced:
        print(f"{nw.unpriced} Items ohne Preis")
    return 0


def main() -> None:
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Aufruf: python -m networth_bot.cli <spieler> [profil]")
    raise SystemExit(asyncio.run(run(*sys.argv[1:])))


if __name__ == "__main__":
    main()
