# Running the bot

A bot runs in Docker together with the api-* services it uses, which its `compose.stack.yml` lists.
A downloaded release runs the Docker images that GitHub publishes for every release, and a Git clone builds the images from its own files.

## Prerequisites

The setup scripts under [Setup](#setup) install uv and offer Docker and FFmpeg, so these steps are only needed for a manual setup.

* Python 3.14, which uv installs when it is missing.
* [Docker](https://docs.docker.com/get-started/get-docker/), for running the bot in containers, which is how a downloaded release runs.
* [uv](https://docs.astral.sh/uv/). On Windows, run `winget install --id astral-sh.uv`. On macOS or Linux, follow the uv installation guide.
* [FFmpeg](https://ffmpeg.org/) on your system PATH, for running the bot without Docker. You may alternatively define a custom path using the `FFMPEG_PATH` environment variable.

  * On Windows, install FFmpeg with the following command:

    ```
    winget install ffmpeg
    ```

  * On macOS, install FFmpeg with the following command:

    ```
    brew install ffmpeg
    ```

  * On Debian or Ubuntu, install FFmpeg with the following command:

    ```
    sudo apt install ffmpeg
    ```

## Setup

The setup script prepares the project in a single run, and it is safe to run again at any time.

On Windows, double-click `setup.bat` or run it from a terminal:

```
setup.bat
```

On macOS or Linux, run the following commands:

```
chmod +x setup.sh
./setup.sh
```

The script asks before it installs or starts anything, and it does the following:

1. It installs [uv](https://docs.astral.sh/uv/) when uv is missing. uv also provides Python 3.14 when the machine lacks it.
2. It offers to install Docker, and in a Git clone also the tools that the Docker image includes for running outside Docker, such as FFmpeg. It uses winget on Windows, Homebrew on macOS, and the system package manager on Linux. On Windows it also turns on WSL, which Docker Desktop needs, and says when Windows needs a restart or virtualization is turned off in the firmware. It shows the computer's RAM and offers to cap the memory of Docker Desktop's virtual machine, at a suggested or your own size.
3. In a Git clone, it runs `uv sync`, which installs the locked dependencies into `.venv`.
4. It copies `.env.template` to `.env` on the first run and asks for the bot token, which it reads without showing it. When `LOCALE` is not set, it explains that the default mutes public replies and asks for the bot's language.
5. It prepares `compose.stack.yml`. It fills each API secret that the stack needs and reuses the service's own `API_SECRET` when that service is already set up. A downloaded release runs the images that GitHub publishes, so it needs no other repository. In a Git clone, when an api-* repository that the stack builds is missing, it looks for a downloaded release of it, also inside the extra folder that Windows' Extract All creates, and moves it into place. Otherwise it clones the repository. It then starts Docker Desktop when it is not running, and offers to start the bot and its services in Docker.
6. In a downloaded release, it offers to install new releases automatically every night.

A step that fails says what went wrong, why it matters, and what to do next, and the summary at the end lists it again.
The steps live in `scripts/bootstrap.py`, which needs only the Python standard library.

If you prefer to perform the setup manually, clone the repository and follow these steps in its folder:

```bash
uv sync
cp .env.template .env
# Edit .env and set DISCORD_TOKEN and other values as needed.
uv run python bot.py
```

## Running

After setup has run once, the run script starts the bot.
Double-click `run.bat` on Windows, or run `./run.sh` on macOS and Linux.
It starts the bot and the api-* services in `compose.stack.yml` in Docker in the background.
It then waits until every service is ready and shows their status.
The containers then start again whenever Docker starts.

The script also takes an action, such as `run.bat stop` on Windows or `./run.sh stop` elsewhere:

| Action | What it does |
|---|---|
| `start` | Starts everything in Docker and waits until it is ready. It is the default. |
| `stop` | Stops the containers. They stay stopped until the next start. |
| `status` | Shows whether each container runs and is healthy, its version, and whether updates are automatic. |
| `logs` | Follows the logs. Press Ctrl+C to stop following. |
| `update` | Installs the newest release. In a Git clone, it pulls the latest code, rebuilds on fresh base images, and restarts, then deletes the build cache that no build used for a week. |
| `schedule` | Installs new releases automatically every night at 04:00. |
| `unschedule` | Stops installing new releases automatically. |
| `backup` | Copies the bot's database into the `backups` folder, and into `BACKUP_COPY_FOLDER` when it is set. The update of a downloaded release does it too. |
| `restore` | Puts a backup of the bot's database back. It asks which one and backs up the current database first. |
| `local` | Runs the project in the terminal without Docker. Press Ctrl+C to stop it. |

When a service crashes right after it starts, the script shows the end of its log and stops it, so it does not restart over and over.
In a Git clone, the `update` action also pulls the api-* repositories that the stack builds.
The `local` action runs only the bot, which reaches its services at the URLs in `.env`.

## Updates

A downloaded release runs the published images, such as `ghcr.io/lempki/<bot>` for the bot and one image for each api-* service in its stack.

In a downloaded release, the `update` action takes these steps:

1. It backs up the bot's database, as the `backup` action does.
2. It downloads the newest image of the bot and of each service in `compose.stack.yml`.
3. When the bot's image is new, it replaces the run, setup, and compose files, the README, and the `docs` folder with the ones from the new release. `.env` and the other settings stay as they are.
4. It restarts everything and waits until every service is ready.
5. When the new release fails to start, it puts the previous images and files back and starts them again. Later updates skip that release until a newer one appears.
6. It deletes the images that nothing uses anymore, such as the versions that the new release replaced.

A Git clone's update pulls and rebuilds instead, and it makes no backup, so run the `backup` action first when the database matters.

The `schedule` action runs this update every night at 04:00.
On Windows it adds a task to the Task Scheduler, which runs as soon as the computer is on again when it was off or asleep at that time.
On macOS and Linux it adds a line to your crontab.
Each scheduled update writes what it did into `update.log` in the project folder. With `UPDATE_WEBHOOK_URL` in `.env` set to a Discord webhook, an update that installs a new release or fails also posts a short message to that webhook's channel, naming the new versions or the problem. A night without a new release posts nothing. To get a webhook, open a channel's settings in Discord, choose Integrations, then Webhooks, then New Webhook, and copy its URL.

A private image needs a GitHub sign-in.
The first download asks for a [token with the `read:packages` scope](https://github.com/settings/tokens/new?scopes=read:packages&description=Docker+updates), which Docker then remembers.

## Backups

The bot keeps its settings and moderation warnings in a SQLite database on a Docker volume.
The update of a downloaded release copies it into the `backups` folder first, and the `backup` action does the same at any time.
The folder keeps the last 7 copies, named after the time they were taken, such as `bot-2026-10-11-040000.db`.

The `backups` folder sits on the same disk as the database, so a broken disk or a lost computer would take both.
Set `BACKUP_COPY_FOLDER` in `.env` to a folder that syncs to the cloud, such as one in OneDrive or Google Drive, and each backup is copied there as well, into a subfolder named after the bot.
That folder keeps the last 7 copies too, so several bots can share it.
A copy that fails leaves the backup in place, and the update's Discord message names the problem.

The `restore` action lists the copies in both folders and asks which one to put back.
It backs up the current database before it replaces it, so a restore can be undone with another restore.
To move the bot to another computer, copy the `backups` folder along with `.env` and run `restore` there.
With `BACKUP_COPY_FOLDER` set in the copied `.env`, the new computer finds the copies in that folder, so the `backups` folder can stay behind.

## Offline alerts

A heartbeat service can tell you when the bot goes offline, whether it crashed, lost its connection, or the computer shut down.
The bot reports to the service every 5 minutes while it is connected to Discord.
When the reports stop, the service sends you an email or a Discord message.
These steps use [healthchecks.io](https://healthchecks.io), which is free for a few bots.

1. Sign up at healthchecks.io and open your project.
2. Click **Add Check**. Name it after the bot, set **Period** to 5 minutes and **Grace Time** to 10 minutes, and save.
3. Copy the check's ping URL, such as `https://hc-ping.com/1f2e3d4c-...`. It works like a password, so keep it private.
4. Add it to `.env` as `HEARTBEAT_URL=` followed by the URL.
5. Run `run.bat` on Windows or `./run.sh` elsewhere, so the bot restarts with the setting.
6. On healthchecks.io, open **Integrations** to add a Discord channel or other ways to be told, next to the email that is on by default.

The check turns green within 5 minutes.
The service also alerts while the computer sleeps, because the bot is offline then too.

## Health check

While the bot is connected to Discord, it refreshes a small file every 30 seconds, and the Docker image's health check reads its age.
A bot that is stuck or lost its connection therefore shows as unhealthy in `run.bat status` and in Docker Desktop, not only one that crashed.
A new release that starts but never connects fails the update's check, so the update puts the previous version back.

## Docker without the run script

You can also run the bot alone as a Docker container.

1. Copy `.env.template` to `.env` and set `DISCORD_TOKEN`.
2. Build and start the container:

   ```
   docker compose up -d --build
   ```

The container restarts automatically unless you stop it.
The database lives on the `bot-data` volume, so settings and warnings survive rebuilds and `docker compose down`.
Only `docker compose down -v` deletes it.

To run the bot together with the api-* services it uses, clone those repositories next to this one and use the stack file instead:

```
docker compose -f compose.stack.yml up -d --build
```

The stack builds each service from its sibling folder and connects them on a private network.
It also names each service's published image, which a downloaded release runs instead of building it.
It passes each service's secret, such as `API_MEDIA_SECRET`, from this folder's `.env` to that service, so the two always agree.

Docker keeps at most two log files of 5 MB per container and overwrites the oldest.
The bot's container may use at most 512 MB of memory, and each api-* service in the stack 1 GB.
That is several times their normal use, so only a leak reaches it, and the container that leaks restarts on its own.
