<p align="center">
  <img src="docs/banner.png" alt="SkyBlock Networth Bot" width="100%">
</p>

<p align="center">
  <b>🇬🇧 English</b> · <a href="README.de.md">🇩🇪 Deutsch</a>
</p>

<p align="center">
  <a href="https://github.com/Riatyyyy/networth-bot/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/Riatyyyy/networth-bot/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="discord.py 2.x" src="https://img.shields.io/badge/discord.py-2.x-5865F2?logo=discord&logoColor=white">
  <img alt="Hypixel API v2" src="https://img.shields.io/badge/Hypixel%20API-v2-F0B232">
  <img alt="MIT license" src="https://img.shields.io/badge/license-MIT-2ea44f">
</p>

A small, self-hosted Discord bot. `/networth` shows what a Hypixel SkyBlock profile is worth: coins, every item in the
inventories, pets and sacks. The answer is split into categories, with the most valuable items on top.

<p align="center">
  <img src="docs/overview.png" alt="/networth answer in Discord" width="680">
</p>

## Features

- **One command:** `/networth spieler:<name>` for the last played profile, `profil:<name>` for any other one.
- **Every item counts:** inventory, armor, equipment, wardrobe, ender chest, backpacks, accessory bag, personal vault,
  pets and sacks, plus purse, coop bank and personal bank.
- **Category menu:** a menu under the answer opens any category with its 15 most valuable items. Only the person who
  clicked sees it, so the channel stays clean.
- **Gentle on the APIs:** profiles are cached for 60 s, bazaar prices for 5 min and item prices for 10 min. Price
  requests go out one at a time, and every user has a 15 s cooldown.
- **Lightweight:** three dependencies, no database, no privileged intents.

<table>
  <tr>
    <td align="center"><img src="docs/categories.png" alt="Category menu" width="400"><br><sub>Category menu</sub></td>
    <td align="center"><img src="docs/pets.png" alt="Category details" width="400"><br><sub>Details, visible only to you</sub></td>
  </tr>
</table>

<sub>The screenshots show a fictional demo profile.</sub>

## How it works

1. **Name → UUID** via the Mojang API.
2. **Profile** via the Hypixel API (`GET /v2/skyblock/profiles`). The bot takes the profile you name, or else the one
   played last.
3. **Items:** each inventory arrives as compressed NBT. The bot splits it into single items. Pets are read from the
   profile's pet list.
4. **Values:** each item is valued by a price API that you configure (`PRICE_API_URL`). Items the price API has no
   price for, and everything in the sacks, use the bazaar's instant-sell price. These items are marked *(Bazaar)*.

> [!NOTE]
> The price API is not part of this repository. Without it, the bot still runs and values bazaar goods only.

### Hypixel API usage

| Request | When | Cache |
| --- | --- | --- |
| `GET /v2/skyblock/profiles?uuid=…` | once per `/networth` | 60 s per player |
| `GET /v2/skyblock/bazaar` | at most every 5 min, shared by all users | 5 min |

The key stays on the server and is never shown to users. The bot only reads public profile data and stores nothing
permanently. Everything lives in memory for a few minutes at most.

## Setup

You need Python 3.10 or newer, a Discord bot token and a Hypixel API key.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
```

Then fill in `.env`:

| Variable | Required | Meaning |
| --- | :---: | --- |
| `DISCORD_TOKEN` | ✅ | Bot token from the Discord Developer Portal |
| `HYPIXEL_API_KEY` | ✅ | Hypixel API key from [developer.hypixel.net](https://developer.hypixel.net) |
| `PRICE_API_URL` | | Full URL of your item price API. Empty means bazaar prices only. |
| `PRICE_API_KEY` | | Sent to the price API as the `x-api-key` header |
| `PRICE_API_CONCURRENCY` | | Parallel price requests (default 1) |
| `GUILD_ID` | | Register `/networth` on this server only; it shows up at once there |
| `AVATAR_URL` | | Player head in the answer, `{uuid}` is replaced. Empty means no picture. |

Invite the bot with the scopes `bot` and `applications.commands`. It needs no special permissions.
A matching profile picture is in [`docs/avatar.png`](docs/avatar.png).

```bash
python -m networth_bot                       # start the bot
python -m networth_bot.cli <player> [profile]  # same calculation in the terminal, without Discord
```

The bot answers in German.

## Tests

```bash
python -m unittest discover -s tests -t .
```

The tests run offline. They cover NBT parsing, pets, profile selection, the bazaar fallback, Discord embed limits and
the price client (retry, cache, errors) against a local test server.

## Project layout

```
networth_bot/
  bot.py        Discord: /networth, category menu, error handling
  networth.py   pick the profile, collect items, value them, add up
  items.py      inventory NBT → single items, pets
  pricing.py    client for the price API (one request at a time, backoff, cache)
  hypixel.py    Mojang, Hypixel profiles, bazaar
  embeds.py     the Discord embeds
  fmt.py        1.23M / 4.56B
  cli.py        terminal version
tests/          offline tests and the demo profile
docs/           images for this README
```

## License

[MIT](LICENSE). This project is not affiliated with Hypixel Inc., Mojang Studios or Microsoft.
