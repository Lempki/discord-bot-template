# Configuration

All configuration is read from environment variables or from a `.env` file in the project's folder.
`.env.template` lists every setting with a comment, and the setup script copies it to `.env`.
A bot's README lists the settings that its own features add.

| Variable | Required | Default | Description |
|---|---|---|---|
| `DISCORD_TOKEN` | Yes | None | The Discord bot token used to authenticate with the API. |
| `COGS_TO_LOAD` | No | `help` | A comma-separated list of cog module names to load at startup. The core cogs are `help`, `template`, `voice`, `media`, `info`, `admin`, `moderation`, and `events`, and a bot's README names its own. |
| `LOCALE` | No | `silent` | The fallback language for users whose Discord language the bot does not speak. Built-in values are `en` and `fi`. `silent` mutes public replies to commands. Private replies, such as `/help`, admin and moderator replies, and error messages, are still sent because only the person who ran the command sees them. The music panel, the welcome, and the goodbye are not replies, so they post as well. |
| `DATABASE_PATH` | No | `data/bot.db` | The SQLite file for per-guild settings and moderation data. The directory is created if needed. The Docker image uses `/app/data/bot.db`. |
| `FFMPEG_PATH` | No | `ffmpeg` | The FFmpeg executable. Leave it unset to use FFmpeg from the system PATH. |
| `DEV_GUILD_ID` | No | None | A server ID for development. Commands sync to that server instantly instead of globally. It needs `servers` in `INSTALL_TO`. |
| `INSTALL_TO` | No | `servers` | Where people can install the bot: `servers`, `users`, or `servers,users`. See [Installing to user accounts](discord-setup.md#installing-to-user-accounts). |
| `HEARTBEAT_URL` | No | None | The ping URL of a heartbeat service, such as healthchecks.io, which alerts you when the bot stops reporting that it is online. See [Offline alerts](running.md#offline-alerts). |
| `MEDIA_COOKIES_DIR` | No | `../api-media/cookies` | The folder that the stack mounts as api-media's `cookies` folder, for a YouTube cookies file. A downloaded release uses `./cookies`. |
| `MAX_QUEUE_LENGTH` | No | `500` | How many songs may wait in a server's music queue. A playlist that does not fit adds the songs that fit. |
| `BACKUP_COPY_FOLDER` | No | None | A folder that receives a copy of each backup, such as one that syncs to the cloud. See [Backups](running.md#backups). |
| `UPDATE_WEBHOOK_URL` | No | None | A Discord webhook that hears when a nightly update installs a new release or fails. See [Updates](running.md#updates). It works like a password. |
| `DISPLAY_NAME` | No | The bot's name after `discord-bot-`, with a capital first letter | The name that update notices in Discord call the project by, such as `OSRS Market Bot`. |
| `API_<NAME>_URL` | No | None | The base URL of an api-* service, for example `API_MEDIA_URL`. |
| `API_<NAME>_SECRET` | No | None | The bearer token of that service. It must match `API_SECRET` in the service's own configuration. |

A cog that needs a service asks for it by name. If the URL or the secret is missing, the bot stops at startup with an error that names both variables.
The `media` cog needs `API_MEDIA_URL` and `API_MEDIA_SECRET`.

## Commands in Discord

Commands are synced to Discord once each time the bot starts.
With `DEV_GUILD_ID` set, they appear in that server immediately.
Commands synced globally earlier stay visible there as well, so a development server may show each command twice until the global ones are removed.

## Languages

Replies follow the Discord language of the user who ran the command.
A user whose language the bot does not speak gets the `LOCALE` language, and English after that.
With the default `LOCALE=silent`, public replies to commands stay muted for everyone, so set `LOCALE` to turn them on.
Messages without an interaction, such as the music panel, the join welcome, and the goodbye, use the server's preferred language, and they post under every setting, because someone turned them on.

Command descriptions, option descriptions, and choice names are localized natively, so each user's Discord client shows them in their own language.
Command and option names always stay English, so everyone types the same commands.
