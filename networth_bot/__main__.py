"""python -m networth_bot — starts the Discord bot."""

import logging

from .bot import NetworthBot
from .config import load


def main() -> None:
    cfg = load()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(name)s: %(message)s")
    NetworthBot(cfg).run(cfg.discord_token, log_handler=None)


if __name__ == "__main__":
    main()
