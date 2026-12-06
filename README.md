# discord-bot-template

A modular Python Discord bot template built with [discord.py](https://discordpy.readthedocs.io/), the starting point for custom bots.
It comes with music, moderation, a paged `/help`, English and Finnish texts, and scripts that set a bot up, run it in Docker, back it up, and update it every night.

## Quickstart

1. Create an application and its bot in the [Discord Developer Portal](https://discord.com/developers/applications), copy its token, and invite it to your server, as [Setting up the Discord application](docs/discord-setup.md) explains.
2. Download the newest release, unzip it, and run `setup.bat` on Windows or `./setup.sh` elsewhere. It installs what is missing, asks for the token, and offers to start the bot.
3. Type `/help` in Discord, which explains every command you can use.

From then on, `run.bat` or `./run.sh` starts the bot, and [Running the bot](docs/running.md) lists everything else it does.

## What it does

* Plays music from YouTube, SoundCloud, and Spotify, with a shared queue, a now-playing panel with buttons, and an optional DJ role. See [Music](docs/music.md).
* Warns, times out, kicks, and bans members, and manages Discord's own AutoMod, whose blocked messages can count as warnings. See [Moderation and AutoMod](docs/moderation.md).
* Gives new members a role, welcomes them, and says goodbye when they leave.
* Explains every command in `/help`, a paged guide that only the member who opened it sees, and shows the bot's version and response time with `/about`.
* Follows each member's Discord language, in English and Finnish, and keeps public replies muted until you pick a language.
* Gives commands that start work, such as `/play`, a per-member cooldown, so one member cannot flood a channel.
* Runs in Docker, updates itself every night, puts the previous version back when an update fails, backs up its database, and can tell you when it goes offline.

## Commands

Commands are grouped by feature, so each name says what it acts on, and Discord's `/` menu lists each group together.

| Command | What it does |
|---|---|
| `/play` | Plays a link or search result, or adds it to the queue. |
| `/music pause`, `stop`, `skip`, `previous`, `seek`, `loop`, `volume`, `lyrics` | Controls the music that plays now. |
| `/queue show`, `remove`, `move`, `shuffle`, `clear`, `skipto` | Shows and changes the songs waiting in the queue. |
| `/voice join`, `leave`, `stop` | Brings the bot into a voice channel, sends it out, or stops what it plays. |
| `/warn`, `/timeout`, `/untimeout`, `/kick`, `/ban` | Moderates a member. |
| `/purge` | Deletes up to 100 recent messages in the channel, optionally only one member's. |
| Right-click a member, then **Apps**, then **Warn** | Warns the member after asking for a reason. |
| Right-click a message, then **Apps**, then **Report to moderators** | Sends the message privately to the moderators. |
| `/warnings list`, `remove`, `clear` | Shows and removes the warnings of members. |
| `/admin …` | Sets the bot up for the server, including AutoMod under `/admin automod`. |
| `/info server`, `member`, `avatar` | Shows the server's age, size, and boosts, a member's join date and roles, or an avatar in full size, only to you. |
| `/help`, `/about` | Shows a paged guide that explains every command, and the bot's version and response time. |
| `/example hello` | The template cog's example command, the starting point for new features. |

## Common tasks

| I want to… | Do this |
|---|---|
| …limit music and voice commands to one channel. | Run `/admin channel`. The bot also welcomes new members there. |
| …let only some members control the music. | Pick a DJ role with `/admin djrole`. [Controls](docs/music.md#controls) lists what it covers. |
| …hear public replies, not only private ones. | Set `LOCALE` in `.env` to `en` or `fi`. See [Languages](docs/configuration.md#languages). |
| …use the bot in DMs or in servers without adding it. | Install it to user accounts, as [Installing to user accounts](docs/discord-setup.md#installing-to-user-accounts) explains. |
| …install updates every night. | Run `run.bat schedule` or `./run.sh schedule`. See [Updates](docs/running.md#updates). |
| …hear in Discord when an update installs or fails. | Set `UPDATE_WEBHOOK_URL` in `.env`. See [Updates](docs/running.md#updates). |
| …be told when the bot goes offline. | Set up a heartbeat, as [Offline alerts](docs/running.md#offline-alerts) explains. |
| …keep backups somewhere safe, or move the bot to another computer. | Set `BACKUP_COPY_FOLDER` in `.env`, and use the `restore` action. See [Backups](docs/running.md#backups). |
| …add a feature of my own. | Copy the template cog, as [Adding a new cog](docs/development.md#adding-a-new-cog) explains. |

## Documentation

* [Setting up the Discord application](docs/discord-setup.md): the token, intents, permissions, and user installs.
* [Running the bot](docs/running.md): setup, the run script, updates, backups, offline alerts, and Docker.
* [Configuration](docs/configuration.md): every setting in `.env`, and how the bot picks a language.
* [Music](docs/music.md): playing, the now-playing panel, the queue, and its controls.
* [Moderation and AutoMod](docs/moderation.md): warnings, timeouts, and AutoMod rules.
* [Development](docs/development.md): the project's structure, adding a cog, localization, and staying in sync with the template.

## Making a bot from this template

1. Use the GitHub template button to create a new repository based on this project.
2. Add the bot's own cogs to `cogs/`, as [Adding a new cog](docs/development.md#adding-a-new-cog) explains, and replace or remove `cogs/template.py` once it is no longer needed.
3. Add the bot's own messages, and any core texts it overrides to give itself a personality, to `localization.py`.
4. Connect an api-* service of its own by setting `API_<NAME>_URL` and `API_<NAME>_SECRET`, and add the service to `compose.stack.yml`.
5. Rewrite this README for the bot: what it does, its commands, and the settings and permissions that its own features add. Keep the links to `docs/`, whose pages stay identical to the template's.

The files that `.template-manifest.toml` lists, `docs/` included, are changed here first and carried over to each bot, as [Staying in sync with the template](docs/development.md#staying-in-sync-with-the-template) explains.

## License

This project is licensed under the [MIT License](LICENSE).
You may use, change, and share it, as long as every copy keeps the copyright notice and the license text.
