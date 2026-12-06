# Development

Run the tests with `uv run pytest`.
Run every lint and format check with `uvx pre-commit run --all-files`, or install the hooks once with `uvx pre-commit install` so they run on each commit.
The coding, prose, and commit conventions are documented in [dev-standards](https://github.com/Lempki/dev-standards).

## Project structure

These are the core files that every bot shares with the template.
A bot adds its own cogs, its texts in `localization.py`, and its services in `compose.stack.yml`.

```
├── bot.py                  # Entry point.
├── config.py               # Reads settings and api-* service URLs from the environment.
├── localization.py         # This bot's own messages and translations, layered on the core ones.
├── cogs/
│   ├── help.py             # /help, a paged guide to the bot's features and commands, and /about.
│   ├── template.py         # Template cog. Use this as a starting point for new features.
│   ├── voice.py            # /voice join, leave, and stop. The bot leaves on its own when alone or idle.
│   ├── media.py            # /play, /music, and /queue, with a per-server queue and the now-playing panel.
│   ├── info.py             # /info server, member, and avatar.
│   ├── admin.py            # /admin command group, including /admin automod.
│   ├── moderation.py       # /warn, /warnings, /timeout, /untimeout, /kick, /ban, /purge, the right-click Warn and Report, and AutoMod escalation.
│   └── events.py           # The auto-role and welcome message on join, and the goodbye message on leave.
├── utils/
│   ├── audio.py            # MediaAPIClient, URL helpers, and audio sources for files, bytes, and streams.
│   ├── about.py            # Reads the bot's name, version, and repository link from pyproject.toml.
│   ├── automod.py          # Creates and edits the AutoMod rules that the bot owns.
│   ├── checks.py           # Command checks such as in_bot_channel(), and guild_of().
│   ├── database.py         # Versioned SQLite schema, per-guild settings, and warnings.
│   ├── heartbeat.py        # Reports to a heartbeat service while the bot is online.
│   ├── i18n.py             # Picks each user's language and translates command descriptions.
│   ├── moderation.py       # issue_warning(), shared by /warn and AutoMod escalation.
│   ├── replies.py          # respond() and finish(), which never leave a command "thinking".
│   ├── request_ids.py      # Request IDs that the log lines and the api-* calls of a command share.
│   ├── strings.py          # Every core message and command translation, in English and Finnish.
│   └── voice.py            # Joins, plays in, and leaves voice channels for every cog.
├── assets/
│   ├── audio/              # Audio files.
│   ├── images/             # Image files.
│   └── videos/             # Video files.
├── docs/                   # The guides that the README links to.
├── tests/                  # Pytest suite, including the setup and run scripts' tests.
├── .env.template           # Template for environment variables.
├── pyproject.toml          # Project metadata and dependencies.
├── uv.lock                 # Locked dependency versions.
├── ruff.toml               # Lint and format settings on top of the shared baseline.
├── setup.bat               # Windows setup script.
├── setup.sh                # macOS and Linux setup script.
├── scripts/
│   ├── bootstrap.py        # The steps that both setup scripts run.
│   └── run.py              # The actions that both run scripts take.
├── run.bat                 # Windows run script.
├── run.sh                  # macOS and Linux run script.
├── Dockerfile
├── docker-compose.yml      # Runs the bot alone, with its database on a volume.
├── compose.stack.yml       # Runs the bot together with the api-* services it uses.
├── .dockerignore
└── .github/                # CI and release workflows, Dependabot, and the Idea issue form.
```

## Adding a new cog

1. Copy `cogs/template.py` to a new file such as `cogs/my_feature.py`.
2. Rename the class, the cog's name, and the command group, such as `/example`, so the copy does not clash with the template cog.
3. Implement your commands or event listeners. Add every message to `Strings` in `localization.py` with text in every language, a `guide_<cog>` text that introduces the feature on its `/help` page, and a `help_cmd_<command>` text that explains each command there, such as `help_cmd_music_seek`.
4. Add each command and option description, exactly as written in English, to `BOT_COMMAND_TEXT` in `localization.py`, with its translation in every other language.
5. Add the module name to the `COGS_TO_LOAD` variable in your `.env` file.
6. Run `uv run pytest`, which fails while a language misses a message or a translation.

Keep each asset file under 1 MB, because a pre-commit hook rejects larger ones.
Send images and videos to Discord as `discord.File` attachments. `utils/audio.py` and `VoicePresence.play()` are audio-only.

## Localization

The core cogs' messages and command translations live in `utils/strings.py`, in English and Finnish.
A bot adds its own messages in `localization.py`, and it may override any core text to give itself a personality.
The bot's status reads "/help shows what I can do", or "🎵 Playing music" while music plays, and a bot gives itself a status of its own with `status_idle`.
To add a language, add its Discord locale code, such as `de` or `sv-SE`, to `BOT_TEXT` and `BOT_COMMAND_TEXT` in `localization.py`.
The core texts exist only in English and Finnish, so a new language also needs every core message in `BOT_TEXT` and every core command text in `BOT_COMMAND_TEXT`.

The tests list every message or command text a language is missing, and they fail on command texts longer than Discord's 100-character limit.
[Languages](configuration.md#languages) explains how the bot picks a language.

## API services

A cog that needs an HTTP API service reads it with `bot.config.service("<name>")`, which takes its URL and secret from `API_<NAME>_URL` and `API_<NAME>_SECRET`.
No change to `config.py` is needed.
The media cog's client, `MediaAPIClient` in `utils/audio.py`, shows the endpoints that the cog calls, so a service of your own can implement them, starting from [api-template](https://github.com/Lempki/api-template).

## Staying in sync with the template

A bot made from [discord-bot-template](https://github.com/Lempki/discord-bot-template) keeps no Git link to it.
Instead, the template's `.template-manifest.toml` lists the core files that every bot keeps identical to it, including the guides in `docs/`.
With the bot, the template, and [dev-standards](https://github.com/Lempki/dev-standards) cloned side by side, run this from the bot's folder to see which core files have drifted:

```bash
uvx --from ../dev-standards dev-standards template-check --template ../discord-bot-template --diff
```

Add `--apply` to copy the template's version over every drifted file, then review the result with `git diff` before committing.
Keep bot-specific changes in files outside the manifest, such as the README, `localization.py`, `compose.stack.yml`, and the bot's own cogs.

Every Monday, `.github/workflows/template-sync.yml` runs the same check on GitHub and opens a pull request from the branch `template-sync` when core files differ.
It needs **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests** turned on in the repository.
GitHub does not let that pull request change workflow files, so its description lists any that still need a local `--apply`.
`.github/workflows/cleanup.yml` deletes old versions of the image from the GitHub Container Registry once a month, and keeps the 10 newest releases.
