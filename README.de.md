<p align="center">
  <img src="docs/banner.png" alt="SkyBlock Networth Bot" width="100%">
</p>

<p align="center">
  <a href="README.md">🇬🇧 English</a> · <b>🇩🇪 Deutsch</b>
</p>

<p align="center">
  <a href="https://github.com/Riatyyyy/networth-bot/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/Riatyyyy/networth-bot/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="discord.py 2.x" src="https://img.shields.io/badge/discord.py-2.x-5865F2?logo=discord&logoColor=white">
  <img alt="Hypixel API v2" src="https://img.shields.io/badge/Hypixel%20API-v2-F0B232">
  <img alt="MIT-Lizenz" src="https://img.shields.io/badge/license-MIT-2ea44f">
</p>

Ein kleiner, selbst gehosteter Discord-Bot. `/networth` zeigt, was ein Hypixel-SkyBlock-Profil wert ist: Coins, jedes
Item in den Inventaren, Pets und Säcke. Die Antwort ist nach Kategorien aufgeteilt, die wertvollsten Items stehen oben.

<p align="center">
  <img src="docs/overview.png" alt="Antwort auf /networth in Discord" width="680">
</p>

## Funktionen

- **Ein Befehl:** `/networth spieler:<name>` für das zuletzt gespielte Profil, `profil:<name>` für jedes andere.
- **Jedes Item zählt:** Inventar, Rüstung, Equipment, Garderobe, Ender Chest, Rucksäcke, Accessoire-Tasche, Tresor,
  Pets und Säcke, dazu Purse, Coop-Bank und private Bank.
- **Kategorie-Menü:** Ein Menü unter der Antwort öffnet jede Kategorie mit ihren 15 wertvollsten Items. Das sieht nur,
  wer geklickt hat, der Channel bleibt also sauber.
- **Schont die APIs:** Profile werden 60 s gecacht, Bazaar-Preise 5 min und Item-Preise 10 min. Preis-Anfragen gehen
  einzeln raus, und jeder Nutzer hat 15 s Cooldown.
- **Leichtgewichtig:** drei Abhängigkeiten, keine Datenbank, keine privilegierten Intents.

<table>
  <tr>
    <td align="center"><img src="docs/categories.png" alt="Kategorie-Menü" width="400"><br><sub>Kategorie-Menü</sub></td>
    <td align="center"><img src="docs/pets.png" alt="Detailansicht" width="400"><br><sub>Details, nur für dich sichtbar</sub></td>
  </tr>
</table>

<sub>Die Screenshots zeigen ein erfundenes Demo-Profil.</sub>

## So funktioniert es

1. **Name → UUID** über die Mojang-API.
2. **Profil** über die Hypixel-API (`GET /v2/skyblock/profiles`). Der Bot nimmt das angegebene Profil, sonst das
   zuletzt gespielte.
3. **Items:** Jedes Inventar kommt als komprimiertes NBT. Der Bot zerlegt es in einzelne Items. Pets kommen aus der
   Pet-Liste des Profils.
4. **Werte:** Jedes Item wird von einer Preis-API bewertet, die du einstellst (`PRICE_API_URL`). Items ohne Preis dort
   und alles in den Säcken bekommen den Bazaar-Sofortverkaufspreis. Diese Items sind mit *(Bazaar)* markiert.

> [!NOTE]
> Die Preis-API ist nicht Teil dieses Repositorys. Ohne sie läuft der Bot trotzdem und bewertet nur Bazaar-Waren.

### Nutzung der Hypixel-API

| Anfrage | Wann | Cache |
| --- | --- | --- |
| `GET /v2/skyblock/profiles?uuid=…` | einmal pro `/networth` | 60 s pro Spieler |
| `GET /v2/skyblock/bazaar` | höchstens alle 5 min, für alle Nutzer zusammen | 5 min |

Der Key bleibt auf dem Server und wird Nutzern nie angezeigt. Der Bot liest nur öffentliche Profildaten und speichert
nichts dauerhaft. Alles liegt höchstens ein paar Minuten im Arbeitsspeicher.

## Einrichtung

Du brauchst Python 3.10 oder neuer, einen Discord-Bot-Token und einen Hypixel-API-Key.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
```

Dann `.env` ausfüllen:

| Variable | Pflicht | Bedeutung |
| --- | :---: | --- |
| `DISCORD_TOKEN` | ✅ | Bot-Token aus dem Discord Developer Portal |
| `HYPIXEL_API_KEY` | ✅ | Hypixel-API-Key von [developer.hypixel.net](https://developer.hypixel.net) |
| `PRICE_API_URL` | | Vollständige URL deiner Item-Preis-API. Leer heißt nur Bazaar-Preise. |
| `PRICE_API_KEY` | | Geht als Header `x-api-key` an die Preis-API |
| `PRICE_API_CONCURRENCY` | | Parallele Preis-Anfragen (Standard 1) |
| `GUILD_ID` | | `/networth` nur auf diesem Server registrieren; dort ist der Befehl sofort da |
| `AVATAR_URL` | | Spielerkopf in der Antwort, `{uuid}` wird ersetzt. Leer heißt kein Bild. |

Lade den Bot mit den Scopes `bot` und `applications.commands` ein. Er braucht keine besonderen Rechte.
Ein passendes Profilbild liegt in [`docs/avatar.png`](docs/avatar.png).

```bash
python -m networth_bot                         # Bot starten
python -m networth_bot.cli <spieler> [profil]  # dieselbe Rechnung im Terminal, ohne Discord
```

## Tests

```bash
python -m unittest discover -s tests -t .
```

Die Tests laufen offline. Sie prüfen das NBT-Zerlegen, Pets, die Profil-Auswahl, den Bazaar-Fallback, die
Discord-Embed-Limits und den Preis-Client (Retry, Cache, Fehler) gegen einen lokalen Test-Server.

## Aufbau

```
networth_bot/
  bot.py        Discord: /networth, Kategorie-Menü, Fehlerbehandlung
  networth.py   Profil wählen, Items sammeln, bewerten, summieren
  items.py      Inventar-NBT → einzelne Items, Pets
  pricing.py    Client für die Preis-API (einzeln, Backoff, Cache)
  hypixel.py    Mojang, Hypixel-Profile, Bazaar
  embeds.py     die Discord-Embeds
  fmt.py        1.23M / 4.56B
  cli.py        Terminal-Variante
tests/          Offline-Tests und das Demo-Profil
docs/           Bilder für dieses README
```

## Lizenz

[MIT](LICENSE). Dieses Projekt steht in keiner Verbindung zu Hypixel Inc., Mojang Studios oder Microsoft.
