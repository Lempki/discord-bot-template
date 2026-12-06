"""Starts this project, or runs another everyday action, once setup has run.

run.bat and run.sh run this script with uv.
Without an action it starts everything in Docker in the background.
It then waits until every service is ready and shows their status.
A bot starts together with the api-* services in its compose.stack.yml.

A downloaded release runs the images that GitHub publishes for every release.
Its update action downloads the newest images and the files that belong to them.
When the new version fails to start, the update puts the previous one back.
A Git clone builds its images from its own files instead, and its update pulls the code.

The script uses the standard library and the helpers in bootstrap.py, which it shares with setup.
It is identical in every bot and api-* repository.
"""

import argparse
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from bootstrap import (
    DOCKER,
    REPO,
    RUN_OUTPUT,
    UPDATE_HOUR,
    Problem,
    Report,
    ask,
    docker_info,
    ensure_docker_running,
    env_value,
    error_tail,
    fill_stack_secrets,
    image_id,
    is_installed,
    is_placeholder,
    missing_images,
    prepare_windows_virtualization,
    print_problems,
    project_name,
    pull_images,
    required_stack_secrets,
    run,
    schedule_updates,
    section,
    service_images,
    stack_siblings,
    unschedule_updates,
    updates_scheduled,
    uses_published_images,
)

# A Discord webhook in .env that hears about installed and failed updates.
NOTICE_KEY = "UPDATE_WEBHOOK_URL"
NOTICE_PREFIXES = (
    "https://discord.com/api/webhooks/",
    "https://discordapp.com/api/webhooks/",
)
# Discord asks for a User-Agent of the form "DiscordBot (URL, version)".
NOTICE_AGENT = "DiscordBot (https://github.com/Lempki, 1.0)"
NOTICE_TIMEOUT_SECONDS = 10
# A name in .env that the notice uses instead of the project's own, such as OSRS Market Bot.
DISPLAY_NAME_KEY = "DISPLAY_NAME"
BOT_PREFIX = "discord-bot-"
NOTICE_RETRY = (
    "To try again, run run.bat update, or ./run.sh update outside Windows, "
    "in the project's folder."
)
# Discord's limits on the parts of an embed, which it rejects whole when one is too long.
NOTICE_TITLE_LIMIT = 256
NOTICE_DESCRIPTION_LIMIT = 4096
NOTICE_FIELD_NAME_LIMIT = 256
NOTICE_FIELD_VALUE_LIMIT = 1024
NOTICE_FIELDS_LIMIT = 25
# The bar beside a notice: green when it worked, yellow beside a problem, red on failure.
NOTICE_GREEN = 0x57F287
NOTICE_YELLOW = 0xFEE75C
NOTICE_RED = 0xED4245

# Only one project on a computer updates at a time.
# Two projects that download the same image layers at once can break both downloads.
# Every nightly update starts at the same hour, and after sleep they all start at once.
UPDATE_LOCK = Path(tempfile.gettempdir()) / "release-update.lock"
UPDATE_LOCK_POLL_SECONDS = 5
# The scheduled task stops an update after an hour, so an older turn was never given back.
UPDATE_LOCK_STALE_SECONDS = 60 * 60

ACTIONS = {
    "start": "Start everything in Docker, then wait until it is ready.",
    "stop": "Stop the containers. They stay stopped until the next start.",
    "status": "Show whether each container runs, its version, and automatic updates.",
    "logs": "Follow the logs. Press Ctrl+C to stop following.",
    "update": "Install the newest release, or pull the latest code in a Git clone.",
    "backup": "Bots only: copy the database into backups. A release's update does it too.",
    "restore": "Bots only: put a backup of the database back.",
    "schedule": f"Install new releases automatically every night at {UPDATE_HOUR:02d}:00.",
    "unschedule": "Stop installing new releases automatically.",
    "local": "Run the project in this window without Docker. Press Ctrl+C to stop it.",
}

READY_TIMEOUT_SECONDS = 180
POLL_SECONDS = 2
# A container that crashes right after its first health check still looks ready at first.
# Watching the restart counts for a while longer catches that.
SETTLE_SECONDS = 15

# The host side of a published port, such as "8001" in "8001:8000".
_HOST_PORT = re.compile(r"""["']?(\d+):8000["']?""")

SETUP_FIX = (
    "Run setup.bat on Windows or ./setup.sh elsewhere in the project's folder, "
    "then try again."
)

# The files of a downloaded release that an update replaces with the copies in the new image.
# Settings, such as .env and the cookies folder, are never among them.
RELEASE_FILES = (
    ".env.template",
    "README.md",
    "compose.stack.yml",
    "docker-compose.yml",
    "docs",
    "run.bat",
    "run.sh",
    "scripts",
    "setup.bat",
    "setup.sh",
)

# Runs inside an image and writes the release files that it holds to standard output as tar.
_PACK_RELEASE_FILES = """import pathlib, sys, tarfile
with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as archive:
    for name in sys.argv[1:]:
        if pathlib.Path(name).exists():
            archive.add(name, filter=lambda info: None if "__pycache__" in info.name else info)
"""

# Backups of a bot's database go into this folder next to the run script.
BACKUP_FOLDER = "backups"
BACKUP_PREFIX = "bot-"

# The api-* services refuse a shorter secret, so the start checks it first.
MIN_SECRET_LENGTH = 16

# Every nightly update makes a backup, so this keeps the last week.
BACKUPS_KEPT = 7

# A folder in .env that receives a copy of each backup, such as one that syncs to the cloud.
# The backups folder sits on the same disk as the database, so it cannot outlast that disk.
BACKUP_COPY_KEY = "BACKUP_COPY_FOLDER"

# A Git clone's update keeps the build cache of the last week, so a rebuild stays fast.
BUILD_CACHE_KEPT_HOURS = 7 * 24

# Every SQLite database file starts with these bytes.
SQLITE_HEADER = b"SQLite format 3\x00"

# Runs in a copy of the bot's container and writes a consistent copy of the database to stdout.
# It writes nothing when the bot has no database yet.
_BACKUP_DATABASE = """\
import os, pathlib, sqlite3, sys, tempfile
path = pathlib.Path(os.environ.get("DATABASE_PATH") or "data/bot.db")
if path.exists():
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder) / "copy.db"
        source, target = sqlite3.connect(path), sqlite3.connect(copy)
        source.backup(target)
        target.close()
        source.close()
        sys.stdout.buffer.write(copy.read_bytes())
"""

# Runs in a copy of the bot's container and replaces the database with the backup on stdin.
# The write-ahead log files belong to the replaced database, so they go too.
_RESTORE_DATABASE = """\
import os, pathlib, sys
path = pathlib.Path(os.environ.get("DATABASE_PATH") or "data/bot.db")
path.parent.mkdir(parents=True, exist_ok=True)
data = sys.stdin.buffer.read()
for suffix in ("-wal", "-shm"):
    pathlib.Path(f"{path}{suffix}").unlink(missing_ok=True)
temporary = path.with_name(path.name + ".restoring")
temporary.write_bytes(data)
temporary.replace(path)
"""

# The label in which each published image carries its release version.
VERSION_LABEL = "org.opencontainers.image.version"

# Where an update keeps what it needs to put the previous version back, inside the project folder.
UPDATE_FOLDER = ".update"


@dataclass(frozen=True)
class Project:
    """What kind of repository this is and how Docker Compose runs it.

    Attributes:
        root: The repository folder.
        is_bot: Whether the repository is a Discord bot.
        compose_file: The compose file that starts everything, relative to root.
        compose_text: The contents of the compose file.
        published: Whether the project runs the published images instead of building them.
    """

    root: Path
    is_bot: bool
    compose_file: str
    compose_text: str
    published: bool = False

    @property
    def compose(self) -> list[str]:
        """The start of every docker compose command for this project."""
        return ["docker", "compose", "-f", self.compose_file]

    @property
    def name(self) -> str:
        """The compose project name, which stays the same whatever the folder is called."""
        return project_name(self.root, self.compose_text)


@dataclass(frozen=True)
class ServiceState:
    """One container as docker compose ps reports it.

    Attributes:
        service: The service name from the compose file.
        container: The container ID.
        state: The container state, such as running, restarting, or exited.
        health: The health check result, or an empty string without a health check.
    """

    service: str
    container: str
    state: str
    health: str

    @property
    def ready(self) -> bool:
        """Whether the container runs and its health check, if any, passes."""
        return self.state == "running" and self.health in ("", "healthy")

    @property
    def failed(self) -> bool:
        """Whether the container stopped, keeps restarting, or fails its health check."""
        return (
            self.state in ("exited", "dead", "restarting") or self.health == "unhealthy"
        )


def detect_project(root: Path) -> Project:
    """Works out whether root holds a bot or an API, and which compose file starts it."""
    is_bot = (root / "bot.py").exists()
    stack = root / "compose.stack.yml"
    compose_file = (
        "compose.stack.yml" if is_bot and stack.exists() else "docker-compose.yml"
    )
    compose_path = root / compose_file
    text = compose_path.read_text(encoding="utf-8") if compose_path.exists() else ""
    return Project(
        root=root,
        is_bot=is_bot,
        compose_file=compose_file,
        compose_text=text,
        published=uses_published_images(root),
    )


def parse_ps(output: str) -> list[ServiceState]:
    """Reads the output of docker compose ps --format json.

    Docker Compose before 2.21 prints one JSON array, and later versions print one object per line.

    Args:
        output: The command's standard output.

    Returns:
        One entry per container, in the order Docker Compose lists them.
    """
    text = output.strip()
    if not text:
        return []
    if text.startswith("["):
        rows = json.loads(text)
    else:
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    return [
        ServiceState(
            service=str(row.get("Service", "")),
            container=str(row.get("ID", "")),
            state=str(row.get("State", "")).lower(),
            health=str(row.get("Health", "")).lower(),
        )
        for row in rows
    ]


def host_port(compose_text: str) -> int:
    """Returns the host port that docker-compose.yml publishes the API on, or 8000 without one."""
    match = _HOST_PORT.search(compose_text)
    return int(match.group(1)) if match else 8000


def api_package(root: Path) -> str | None:
    """Returns the import package of an API, which is the directory under src that holds main.py."""
    mains = sorted(root.glob("src/*/main.py"))
    return mains[0].parent.name if mains else None


def check_setup(project: Project, report: Report) -> bool:
    """Checks that setup has prepared what the project needs to start.

    Returns:
        Whether everything is in place.
    """
    env_file = project.root / ".env"
    if not env_file.exists():
        report.problem(
            "This project has not been set up on the computer yet, because its .env is missing.",
            "The project reads its settings from .env.",
            SETUP_FIX,
        )
        return False
    env = env_file.read_text(encoding="utf-8")
    ready = True
    key = "DISCORD_TOKEN" if project.is_bot else "API_SECRET"
    if is_placeholder(env_value(env, key)):
        report.problem(
            f"{key} is not set in .env.",
            "The bot cannot sign in to Discord."
            if project.is_bot
            else "The API refuses to start.",
            SETUP_FIX,
        )
        ready = False
    elif not project.is_bot and not _long_enough(env_value(env, key)):
        _report_short_secret(report, key)
        ready = False
    if project.compose_file != "compose.stack.yml":
        return ready
    for variable, _ in required_stack_secrets(project.compose_text):
        if is_placeholder(env_value(env, variable)):
            report.problem(
                f"{variable} is not set in .env.",
                "The Docker stack refuses to start without it.",
                SETUP_FIX,
            )
            ready = False
        elif not _long_enough(env_value(env, variable)):
            _report_short_secret(report, variable)
            ready = False
    # A downloaded release runs the published images, so it builds nothing from the other folders.
    if project.published:
        return ready
    for name in stack_siblings(project.compose_text):
        if not (project.root.parent / name).is_dir():
            report.problem(
                f"{name} is missing from the folder next to this one.",
                "The Docker stack builds it from there.",
                SETUP_FIX,
            )
            ready = False
    return ready


def _long_enough(secret: str | None) -> bool:
    return len(secret or "") >= MIN_SECRET_LENGTH


def _report_short_secret(report: Report, variable: str) -> None:
    """Records an api-* secret that the service would refuse, which makes it restart endlessly."""
    report.problem(
        f"{variable} in .env is shorter than {MIN_SECRET_LENGTH} characters.",
        "The API refuses to start with it, and its container would keep restarting.",
        "Set a longer secret, such as the output of "
        'python -c "import secrets; print(secrets.token_urlsafe(32))".',
    )


def report_missing_docker(report: Report) -> None:
    """Records that Docker is not installed."""
    report.problem(
        "Docker is not installed.",
        "Nothing can run in Docker.",
        "Run the setup script, which offers to install it. "
        "To run without Docker, use the local action instead.",
    )


def check_docker(report: Report) -> bool:
    """Makes sure Docker is installed and running, starting Docker Desktop when needed."""
    if not is_installed(DOCKER):
        report_missing_docker(report)
        return False
    if sys.platform == "win32" and not prepare_windows_virtualization(report):
        return False
    return ensure_docker_running(report, ask_first=False)


def docker_answers(report: Report) -> bool:
    """Returns whether Docker runs, without starting it.

    Stopping or inspecting containers needs no Docker Desktop start.
    While Docker is not running, none of the containers runs either.
    """
    if not is_installed(DOCKER):
        report_missing_docker(report)
        return False
    result = docker_info()
    if result is None or result.returncode != 0:
        report.ok("Docker is not running, so none of the containers runs either.")
        return False
    return True


def service_states(project: Project) -> list[ServiceState]:
    """Lists the project's containers, including stopped ones."""
    result = subprocess.run(
        [*project.compose, "ps", "--all", "--format", "json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        return []
    return parse_ps(result.stdout)


def restart_counts(containers: list[str]) -> dict[str, int]:
    """Returns how often Docker has restarted each container."""
    result = subprocess.run(
        ["docker", "inspect", "--format", "{{.Id}} {{.RestartCount}}", *containers],
        capture_output=True,
        text=True,
        check=False,
    )
    counts: dict[str, int] = {}
    for line in result.stdout.splitlines():
        container, _, count = line.partition(" ")
        if count.isdigit():
            counts[container[:12]] = int(count)
    return counts


def report_crash(project: Project, service: str, report: Report) -> None:
    """Shows the end of a failed service's log, stops the service, and records the problem.

    Docker would otherwise restart a crashing container over and over in the background.
    """
    print(f"  The last lines of {service}'s log:")
    run([*project.compose, "logs", "--tail", "30", service])
    subprocess.run(
        [*project.compose, "stop", service], capture_output=True, check=False
    )
    report.problem(
        f"{service} stopped or became unhealthy right after it started.",
        f"{service} is not running. It was stopped so that it does not restart over and over.",
        "Read its log with the logs action. A wrong value in .env is the most common cause. "
        "Fix it and try again.",
    )


def wait_until_ready(project: Project, report: Report) -> bool:
    """Waits until every container runs and passes its health check.

    Returns:
        Whether every container became ready and stayed up.
    """
    print("  Waiting for every service to report ready...")
    deadline = time.monotonic() + READY_TIMEOUT_SECONDS
    while True:
        states = service_states(project)
        failed = [s for s in states if s.failed]
        if failed:
            for state in failed:
                report_crash(project, state.service, report)
            return False
        if states and all(s.ready for s in states):
            break
        if time.monotonic() > deadline:
            waiting = (
                ", ".join(s.service for s in states if not s.ready) or "every service"
            )
            report.problem(
                f"{waiting} did not become ready within {READY_TIMEOUT_SECONDS // 60} minutes.",
                "The project may not work yet.",
                "Check the logs with the logs action. Then try again.",
            )
            return False
        time.sleep(POLL_SECONDS)

    containers = [s.container for s in states]
    before = restart_counts(containers)
    time.sleep(SETTLE_SECONDS)
    after = restart_counts(containers)
    crashed = [
        s
        for s in states
        if after.get(s.container[:12], 0) > before.get(s.container[:12], 0)
    ]
    for state in crashed:
        report_crash(project, state.service, report)
    if crashed:
        return False
    report.ok("Every service is ready.")
    return True


def docker_quietly(*arguments: str) -> bool:
    """Runs a docker command without showing its output and returns whether it worked."""
    result = subprocess.run(["docker", *arguments], capture_output=True, check=False)
    return result.returncode == 0


def version_of(target: str) -> str:
    """Returns the release version of an image or container, or an empty string without one."""
    result = subprocess.run(
        [
            "docker",
            "inspect",
            "--format",
            f'{{{{index .Config.Labels "{VERSION_LABEL}"}}}}',
            target,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    version = result.stdout.strip() if result.returncode == 0 else ""
    return "" if version == "<no value>" else version


def show_status(project: Project) -> None:
    """Prints one line per container with its state, health, and published ports.

    The release version of each container and whether updates are automatic follow.
    """
    table = "table {{.Service}}\t{{.Status}}\t{{.Ports}}"
    subprocess.run([*project.compose, "ps", "--all", "--format", table], check=False)
    versions = [
        f"{state.service} {version}"
        for state in service_states(project)
        if (version := version_of(state.container))
    ]
    if versions:
        print(f"  Versions: {', '.join(versions)}")
    if project.published:
        if updates_scheduled(project.name):
            print(
                f"  New releases install automatically every night at {UPDATE_HOUR:02d}:00."
            )
        else:
            print("  New releases install when you run the update action.")


def launch(project: Project, report: Report, command: list[str]) -> bool:
    """Starts the containers with a docker compose up command and waits until they are ready.

    Returns:
        Whether everything started and became ready.
    """
    if not run(command):
        report.problem(
            "Docker could not start the containers.",
            "The project is not running.",
            f"Read Docker's error in {RUN_OUTPUT}, fix it, and try again.",
        )
        return False
    return wait_until_ready(project, report)


def show_result(project: Project, ready: bool) -> None:
    """Shows the status after a start, and that it lasts when everything is ready."""
    section("Status")
    show_status(project)
    if ready:
        print()
        print(
            "  Everything runs in the background and starts again whenever Docker starts."
        )


def start(project: Project, report: Report, *, pull: bool = False) -> bool:
    """Starts every container in the background and waits until they are ready.

    A downloaded release starts from the published images, which it downloads when missing.
    A Git clone builds its images first.

    Args:
        project: The project to start.
        report: The report that records the outcome.
        pull: Whether to pull fresh base images while building.

    Returns:
        Whether everything started and became ready.
    """
    if not (check_setup(project, report) and check_docker(report)):
        return False
    section("Starting")
    if project.published:
        missing = missing_images(project.compose, project.root)
        if missing and not pull_images(project.compose, report, missing):
            return False
        ready = launch(project, report, [*project.compose, "up", "-d", "--no-build"])
        show_result(project, ready)
        return ready
    build = [*project.compose, "build"]
    if pull and not run([*build, "--pull"]):
        report.problem(
            "Docker could not build the images.",
            "Nothing new was started.",
            "Read the error above, fix it, and run this script again.",
        )
        return False
    ready = launch(project, report, [*project.compose, "up", "-d", "--build"])
    show_result(project, ready)
    return ready


def stop(project: Project, report: Report) -> bool:
    """Stops the containers without removing them or their data."""
    if not docker_answers(report):
        return not report.problems
    if run([*project.compose, "stop"]):
        report.ok("Stopped. The containers stay stopped, even after a restart.")
        return True
    report.problem(
        "Docker could not stop the containers.",
        "They may still be running.",
        "Read the error above, or stop them in Docker Desktop.",
    )
    return False


def status(project: Project, report: Report) -> bool:
    """Shows the state of every container."""
    if not docker_answers(report):
        return not report.problems
    show_status(project)
    return True


def logs(project: Project, report: Report) -> bool:
    """Follows the logs of every container until Ctrl+C."""
    if not docker_answers(report):
        return not report.problems
    try:
        run([*project.compose, "logs", "--follow", "--tail", "100"])
    except KeyboardInterrupt:
        print()
    return True


def running_images(project: Project) -> dict[str, str]:
    """Returns the ID of the image that each service's container was created from."""
    images: dict[str, str] = {}
    for state in service_states(project):
        result = subprocess.run(
            ["docker", "inspect", "--format", "{{.Image}}", state.container],
            capture_output=True,
            text=True,
            check=False,
        )
        image = result.stdout.strip()
        if result.returncode == 0 and image:
            images[state.service] = image
    return images


@dataclass
class UpdateState:
    """What earlier updates learned, kept in the update folder between runs.

    Attributes:
        broken: The IDs of images that failed to start, which later updates skip.
    """

    broken: set[str] = field(default_factory=set)

    @staticmethod
    def path(root: Path) -> Path:
        """Returns the file that holds the state of the project in root."""
        return root / UPDATE_FOLDER / "state.json"

    @classmethod
    def load(cls, root: Path) -> "UpdateState":
        """Reads the state, which is empty before the first update or when the file is damaged."""
        try:
            data = json.loads(cls.path(root).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        broken = data.get("broken", []) if isinstance(data, dict) else []
        return cls(broken={str(image) for image in broken})

    def save(self, root: Path) -> None:
        """Writes the state."""
        path = self.path(root)
        path.parent.mkdir(exist_ok=True)
        data = {"broken": sorted(self.broken)}
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


@dataclass
class FileBackup:
    """The release files that an update replaced, so that the previous ones can be put back.

    Attributes:
        folder: Where the previous copies wait.
        saved: The files that the update replaced, relative to the project folder.
        added: The files that the update added, relative to the project folder.
    """

    folder: Path
    saved: list[str] = field(default_factory=list)
    added: list[str] = field(default_factory=list)


def read_release_files(image: str) -> bytes | None:
    """Copies the release files out of an image as a tar archive, or returns None on failure."""
    result = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--entrypoint",
            "python",
            "--workdir",
            "/app",
            image,
            "-c",
            _PACK_RELEASE_FILES,
            *RELEASE_FILES,
        ],
        capture_output=True,
        check=False,
    )
    return result.stdout if result.returncode == 0 else None


def is_release_file(name: str) -> bool:
    """Returns whether an archive path is a release file that stays inside the project folder."""
    parts = Path(name).parts
    return bool(parts) and parts[0] in RELEASE_FILES and ".." not in parts


def replace_release_files(archive: bytes, root: Path) -> FileBackup:
    """Writes the release files from an archive into the project folder.

    Only files that differ are written, so a running run.bat stays untouched in most updates.
    The copies that they replace are saved first, so that restore_release_files can put them back.

    Args:
        archive: The tar archive from read_release_files.
        root: The project folder.

    Returns:
        What was replaced and added.
    """
    backup = FileBackup(folder=root / UPDATE_FOLDER / "previous")
    shutil.rmtree(backup.folder, ignore_errors=True)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        changed: list[tarfile.TarInfo] = []
        for member in tar.getmembers():
            if not (member.isfile() and is_release_file(member.name)):
                continue
            content = tar.extractfile(member)
            current = root / member.name
            if current.is_file():
                if content is not None and content.read() == current.read_bytes():
                    continue
                saved = backup.folder / member.name
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(current, saved)
                backup.saved.append(member.name)
            else:
                backup.added.append(member.name)
            changed.append(member)
        tar.extractall(root, members=changed, filter="data")
    return backup


def restore_release_files(backup: FileBackup, root: Path) -> None:
    """Puts back the release files that replace_release_files replaced."""
    for name in backup.added:
        (root / name).unlink(missing_ok=True)
    for name in backup.saved:
        shutil.copy2(backup.folder / name, root / name)


def add_new_secrets(project: Project, report: Report) -> None:
    """Fills in the API secrets that a new compose.stack.yml requires and .env lacks."""
    if project.compose_file != "compose.stack.yml":
        return
    env_file = project.root / ".env"
    text = env_file.read_text(encoding="utf-8")
    filled = fill_stack_secrets(text, project.compose_text, report)
    if filled != text:
        # LF line endings, as setup writes them.
        env_file.write_text(filled, encoding="utf-8", newline="")


def describe(image: str | None) -> str:
    """Names the version of an image for the update's messages."""
    if image is None:
        return "an unknown version"
    version = version_of(image)
    return f"version {version}" if version else "an unnumbered version"


def previous_ref(ref: str, project_name: str) -> str:
    """Returns the name that keeps an image's running version while a project updates.

    Docker deletes an image that loses its last name, even while a container still runs it.
    Pulling a new version moves the name away, so the running version gets this extra name first.
    The project name keeps two projects that run the same image apart.

    Args:
        ref: The image name and tag, such as ghcr.io/lempki/api-media:latest.
        project_name: The compose project name.

    Returns:
        The same image name with a tag such as previous-my-bot.
    """
    repository, _, tag = ref.rpartition(":")
    # A colon before the last slash belongs to a registry port, such as localhost:5000/name.
    if not repository or "/" in tag:
        repository = ref
    return f"{repository}:previous-{project_name}"


def keep_previous(before: dict[str, str | None], project_name: str) -> dict[str, str]:
    """Gives the running version of each image a second name, so that it survives a pull.

    Args:
        before: The image ID that each image name ran before the update, or None.
        project_name: The compose project name.

    Returns:
        The second name of each image name whose running version could be kept.
    """
    kept: dict[str, str] = {}
    for ref, old in before.items():
        name = previous_ref(ref, project_name)
        if old is not None and docker_quietly("tag", old, name):
            kept[ref] = name
    return kept


def forget_previous(kept: dict[str, str]) -> None:
    """Removes the second names, which deletes previous versions that nothing else uses."""
    for name in kept.values():
        docker_quietly("image", "rm", name)


def remove_unnamed_images() -> None:
    """Deletes the images that lost their last name, such as versions that an update replaced.

    Some Docker setups keep a replaced image without a name instead of deleting it.
    An image with a name stays, so a stopped project keeps its images and starts without a download.
    """
    docker_quietly("image", "prune", "--force")


def remove_old_build_cache() -> None:
    """Deletes the images and build steps that rebuilding a Git clone left behind.

    Each rebuild replaces the images, and the build cache grows with every one of them.
    The cache that a build used within BUILD_CACHE_KEPT_HOURS stays.
    """
    remove_unnamed_images()
    docker_quietly(
        "builder", "prune", "--force", "--filter", f"until={BUILD_CACHE_KEPT_HOURS}h"
    )


def roll_back(
    root: Path,
    changed: dict[str, str],
    kept: dict[str, str],
    backup: FileBackup | None,
    report: Report,
) -> None:
    """Puts the previous images and release files back and starts them again.

    The new images are remembered as broken, so later updates skip them.

    Args:
        root: The project folder.
        changed: The new image ID for each image name that the update changed.
        kept: The second name that holds the previous version of each image name.
        backup: The release files that the update replaced, if it replaced any.
        report: The report that records the outcome.
    """
    section("Putting the previous version back")
    for ref in changed:
        if ref in kept:
            docker_quietly("tag", kept[ref], ref)
    forget_previous(kept)
    remove_unnamed_images()
    if backup is not None:
        restore_release_files(backup, root)
    state = UpdateState.load(root)
    state.broken.update(changed.values())
    state.save(root)
    project = detect_project(root)
    lost = [ref for ref in changed if ref not in kept]
    if lost:
        print(f"  The previous version of {', '.join(lost)} was gone already.")
    if launch(project, report, [*project.compose, "up", "-d", "--no-build"]):
        report.problem(
            "The new release failed to start, so the update was undone.",
            "The previous version runs again, so nothing changed for the people who use it.",
            f"Read {RUN_OUTPUT} for the cause. "
            "Later updates skip this release and try the next one that appears.",
        )
    else:
        report.problem(
            "The previous version did not start again either.",
            "The project is not running.",
            f"Read {RUN_OUTPUT}. Then run the start action, or the setup script.",
        )
    section("Status")
    show_status(project)


@dataclass(frozen=True)
class InstalledImage:
    """An image that an update installed, for the notice.

    Attributes:
        name: The image's short name, such as api-media.
        version: The release version it brought, or an empty string when the image has none.
        previous: The version it replaced, or an empty string when none was known.
    """

    name: str
    version: str
    previous: str


def update_release(
    project: Project, report: Report, installed: list[InstalledImage] | None = None
) -> bool:
    """Installs the newest published release, and puts the previous one back if it fails to start.

    The update downloads the newest image of every service.
    A new image of the project itself brings new release files, such as compose and run files.
    A new release that fails to start is undone and skipped until a newer one appears.

    Args:
        project: The project to update.
        report: The report that records the outcome.
        installed: Receives each image that changed, with its new and previous version.

    Returns:
        Whether the newest release runs.
    """
    print(f"  Started at {time.strftime('%Y-%m-%d %H:%M')}.")
    if not (check_setup(project, report) and check_docker(report)):
        return False
    if project.is_bot:
        # A copy from before the update protects the data from a release that damages it.
        section("Backing up")
        backup_database(project, report)
    section("Downloading the newest release")
    images = service_images(project.compose, project.root)
    if not images:
        report.problem(
            f"Docker Compose could not read {project.compose_file}.",
            "The update cannot tell which images to download.",
            f"Read Docker Compose's error in {RUN_OUTPUT}. {SETUP_FIX}",
        )
        return False
    # Another project may have pulled the same image already, which moved its tag.
    # So the containers, not the tags, tell which version this project runs.
    running = running_images(project)
    before = {
        image.ref: running.get(image.service) or image_id(image.ref) for image in images
    }
    kept = keep_previous(before, project.name)
    if not pull_images(project.compose, report):
        forget_previous(kept)
        return False

    state = UpdateState.load(project.root)
    changed: dict[str, str] = {}
    for ref, old in before.items():
        new = image_id(ref)
        if new is None or new == old:
            continue
        if new in state.broken and ref in kept:
            # Keeping the running version stops a release that failed once from failing every night.
            report.ok(
                f"Skipped {describe(new)} of {ref}, which failed to start before. "
                f"{describe(kept[ref]).capitalize()} keeps running."
            )
            docker_quietly("tag", kept[ref], ref)
            continue
        print(f"  {ref}: {describe(kept.get(ref))} -> {describe(new)}")
        changed[ref] = new
    if not changed:
        forget_previous(kept)
        report.ok("Nothing new to install.")
        ready = launch(project, report, [*project.compose, "up", "-d", "--no-build"])
        show_result(project, ready)
        return ready

    backup = None
    own = next((image for image in images if image.own and image.ref in changed), None)
    if own is not None:
        archive = read_release_files(changed[own.ref])
        if archive is None:
            for ref in changed:
                if ref in kept:
                    docker_quietly("tag", kept[ref], ref)
            forget_previous(kept)
            report.problem(
                "The new release's files could not be copied out of its image.",
                "The previous version keeps running.",
                "Run the update action again. If it keeps failing, report it on GitHub.",
            )
            return False
        backup = replace_release_files(archive, project.root)
        written = len(backup.saved) + len(backup.added)
        report.ok(
            f"Took {written} changed file(s) from the new release, such as run and compose files."
            if written
            else "The new release brings no changes to the run, setup, or compose files."
        )
        project = detect_project(project.root)
        add_new_secrets(project, report)

    # The previous versions lose their names once the update succeeds, so they are read now.
    old_versions = {ref: version_of(kept[ref]) for ref in changed if ref in kept}

    section("Restarting")
    if not launch(project, report, [*project.compose, "up", "-d", "--no-build"]):
        roll_back(project.root, changed, kept, backup, report)
        return False
    forget_previous(kept)
    remove_unnamed_images()
    if backup is not None:
        shutil.rmtree(backup.folder, ignore_errors=True)
    state.broken.difference_update(changed.values())
    state.save(project.root)
    report.ok("Updated to the newest release.")
    if installed is not None:
        for ref, new in changed.items():
            installed.append(
                InstalledImage(
                    image_name(ref), version_of(new), old_versions.get(ref, "")
                )
            )
    show_result(project, True)
    return True


def backup_command(project: Project, script: str) -> list[str]:
    """Builds the command that runs a Python script in a one-off copy of the bot's container.

    The copy mounts the same database volume, whether or not the bot itself runs.
    """
    return [
        *project.compose,
        "run",
        "--rm",
        "--no-deps",
        "-T",
        "--entrypoint",
        "python",
        "bot",
        "-c",
        script,
    ]


def backup_name(now: time.struct_time) -> str:
    """Names a backup after the moment it was taken, so that names sort from oldest to newest."""
    return time.strftime(f"{BACKUP_PREFIX}%Y-%m-%d-%H%M%S.db", now)


def backups_in(folder: Path) -> list[Path]:
    """Lists the backups in a folder, newest first."""
    if not folder.is_dir():
        return []
    return sorted(folder.glob(f"{BACKUP_PREFIX}*.db"), reverse=True)


def list_backups(root: Path) -> list[Path]:
    """Lists the backups in the project's backups folder, newest first."""
    return backups_in(root / BACKUP_FOLDER)


def prune_backups(folder: Path, kept: int = BACKUPS_KEPT) -> list[Path]:
    """Deletes all but the newest backups in a folder.

    Returns:
        The deleted files.
    """
    old = backups_in(folder)[kept:]
    for path in old:
        path.unlink(missing_ok=True)
    return old


def backup_copy_folder(project: Project) -> Path | None:
    """Returns the folder that receives a copy of each backup, or None when .env names none.

    Each project gets its own subfolder, so bots that share a copy folder keep their backups apart.
    A relative folder counts from the project folder.
    """
    env = project.root / ".env"
    text = env.read_text(encoding="utf-8") if env.exists() else ""
    value = (env_value(text, BACKUP_COPY_KEY) or "").strip("\"'")
    if not value:
        return None
    folder = Path(value).expanduser()
    if not folder.is_absolute():
        folder = project.root / folder
    return folder / project.name


def copy_backup(project: Project, backup: Path, report: Report) -> None:
    """Copies a new backup into the copy folder, which keeps its newest BACKUPS_KEPT too."""
    folder = backup_copy_folder(project)
    if folder is None:
        return
    try:
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(backup, folder / backup.name)
        prune_backups(folder)
    except OSError as error:
        # The notice names neither the folder nor the error text, which can hold the user's name.
        print(f"  {error}")
        report.problem(
            f"The backup could not be copied to the {BACKUP_COPY_KEY} folder.",
            "The backup stays only on the computer that runs the bot, "
            "so a broken disk would lose it together with the bot.",
            f"Make sure that {BACKUP_COPY_KEY} in .env names a folder that exists "
            f"and can be written to. {RUN_OUTPUT.capitalize()} shows the error.",
        )
        return
    report.ok(f"Copied the backup to {folder}.")


def available_backups(project: Project) -> list[Path]:
    """Lists the backups in the backups folder and the copy folder, newest first.

    A backup in both folders is listed once, from the backups folder.
    """
    found = {path.name: path for path in list_backups(project.root)}
    copies = backup_copy_folder(project)
    if copies is not None:
        for path in backups_in(copies):
            found.setdefault(path.name, path)
    return sorted(found.values(), key=lambda path: path.name, reverse=True)


def backup_database(project: Project, report: Report) -> Path | None:
    """Copies the bot's database out of its Docker volume into the backups folder.

    SQLite's backup API makes a consistent copy even while the bot writes to the database.
    Only the newest BACKUPS_KEPT copies stay.
    With BACKUP_COPY_FOLDER set in .env, the new backup is copied there too.

    Returns:
        The new backup, or None when there was nothing to back up or the copy failed.
    """
    if not project.is_bot:
        return None
    result = subprocess.run(
        backup_command(project, _BACKUP_DATABASE), capture_output=True, check=False
    )
    if result.returncode != 0:
        print(f"  {result.stderr.decode(errors='replace').strip()}")
        report.problem(
            "The bot's database could not be backed up.",
            "The previous backups stay, but this run made no new one.",
            "Read the error. Make sure Docker runs, then run the backup action again.",
            detail=error_tail(result.stderr.decode(errors="replace")),
        )
        return None
    if not result.stdout:
        report.ok("The bot has no database yet, so there was nothing to back up.")
        return None
    path = project.root / BACKUP_FOLDER / backup_name(time.localtime())
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(result.stdout)
    prune_backups(path.parent)
    report.ok(f"Backed up the bot's database to {BACKUP_FOLDER}/{path.name}.")
    copy_backup(project, path, report)
    return path


def backup(project: Project, report: Report) -> bool:
    """Backs up the bot's database now."""
    if not project.is_bot:
        report.ok("This project keeps no database, so there is nothing to back up.")
        return True
    if not (check_setup(project, report) and check_docker(report)):
        return False
    section("Backing up")
    return backup_database(project, report) is not None or not report.problems


def read_backup_choice(answer: str, count: int) -> int | None:
    """Reads which backup to restore.

    Args:
        answer: What the user typed. Enter picks the newest backup, number 1.
        count: How many backups were listed.

    Returns:
        The backup's index in the list, or None when the user cancelled.

    Raises:
        ValueError: The answer is not one of the listed numbers. The message says why.
    """
    text = answer.strip().lower()
    if not text:
        return 0
    if text in ("n", "no"):
        return None
    if not text.isdigit() or not 1 <= int(text) <= count:
        raise ValueError(f"Type a number from 1 to {count}, or n to cancel.")
    return int(text) - 1


def choose_backup(backups: list[Path]) -> Path | None:
    """Lists the backups and asks which one to restore, or returns None when cancelled."""
    for number, path in enumerate(backups, start=1):
        size = path.stat().st_size / 1024
        print(f"  {number}. {path.name} ({size:.0f} KB)")
    for _ in range(3):
        try:
            answer = input(
                "  Which backup? Press Enter for the newest, or n to cancel: "
            )
        except EOFError:
            print()
            return None
        try:
            index = read_backup_choice(answer, len(backups))
        except ValueError as error:
            print(f"  {error}")
            continue
        return None if index is None else backups[index]
    return None


def restore(project: Project, report: Report) -> bool:
    """Replaces the bot's database with a backup, after backing up the current one."""
    if not project.is_bot:
        report.ok("This project keeps no database, so there is nothing to restore.")
        return True
    backups = available_backups(project)
    if not backups:
        report.problem(
            f"There are no backups in the {BACKUP_FOLDER} folder or the {BACKUP_COPY_KEY} folder.",
            "Nothing can be restored.",
            "The update action and the backup action make backups.",
        )
        return False
    section("Restoring")
    chosen = choose_backup(backups)
    if chosen is None:
        report.skip("No backup was restored.")
        return True
    data = chosen.read_bytes()
    if not data.startswith(SQLITE_HEADER):
        report.problem(
            f"{chosen.name} is not a SQLite database.",
            "Restoring it would break the bot.",
            "Pick another backup.",
        )
        return False
    if not ask(
        f"Replace the bot's database with {chosen.name}? "
        "The current one is backed up first, and the bot restarts."
    ):
        report.skip("No backup was restored.")
        return True
    if not (check_setup(project, report) and check_docker(report)):
        return False
    problems = len(report.problems)
    # A backup that only failed to reach the copy folder still protects the current database.
    if backup_database(project, report) is None and len(report.problems) > problems:
        # Without a copy of the current database, replacing it could lose data for good.
        return False
    run([*project.compose, "stop", "bot"])
    result = subprocess.run(
        backup_command(project, _RESTORE_DATABASE),
        input=data,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        print(f"  {result.stderr.decode(errors='replace').strip()}")
        report.problem(
            f"Restoring {chosen.name} failed.",
            "The bot keeps the database it had.",
            "Read the error above, then run the restore action again.",
        )
    else:
        report.ok(f"Restored the bot's database from {chosen.name}.")
    return start(project, report) and result.returncode == 0


def notice_url(root: Path) -> str | None:
    """Returns the Discord webhook in .env that hears about updates, or None without one."""
    env = root / ".env"
    text = env.read_text(encoding="utf-8") if env.exists() else ""
    url = env_value(text, NOTICE_KEY)
    return url if url and url.startswith(NOTICE_PREFIXES) else None


def post_notice(root: Path, embed: dict[str, object]) -> None:
    """Posts an embed to the Discord webhook in UPDATE_WEBHOOK_URL, when one is set.

    The URL works like a password, so neither it nor an error that could hold it is printed.
    A failed post never fails the update.
    """
    url = notice_url(root)
    if url is None:
        return
    body = json.dumps(
        # A notice never pings anyone.
        {"embeds": [embed], "allowed_mentions": {"parse": []}}
    ).encode()
    request = urllib.request.Request(
        url,
        data=body,
        # Discord refuses requests without a User-Agent of its own form.
        headers={"Content-Type": "application/json", "User-Agent": NOTICE_AGENT},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=NOTICE_TIMEOUT_SECONDS):
            pass
    except (OSError, ValueError) as error:
        print(f"  Could not post the outcome to Discord: {type(error).__name__}.")
        return
    print("  [ok] Posted the outcome to Discord.")


def image_name(ref: str) -> str:
    """Shortens an image reference such as ghcr.io/lempki/api-media:latest to api-media."""
    return ref.rsplit("/", 1)[-1].split(":", 1)[0]


def _shorten(text: str, limit: int) -> str:
    """Cuts a text to a length that Discord accepts, marking the cut with an ellipsis."""
    return text if len(text) <= limit else text[: limit - 1] + "…"


def version_change(image: InstalledImage) -> str:
    """Words an image's version change, such as `3.4.1` → `3.6.1`."""
    version = f"`{image.version or '?'}`"
    return f"`{image.previous}` → {version}" if image.previous else f"{version} (new)"


def problem_field(problem: Problem) -> dict[str, object]:
    """Turns a problem into an embed field with its consequence, its fix, and the error."""
    value = f"{problem.why}\n**What to do:** {problem.fix}"
    if problem.detail:
        # The error goes last, so a cut to Discord's limit shortens it and keeps the advice.
        room = NOTICE_FIELD_VALUE_LIMIT - len(value) - len("\n```\n\n```")
        if room > 0:
            value += f"\n```\n{_shorten(problem.detail, room)}\n```"
    return {
        "name": _shorten(f"⚠️ {problem.what}", NOTICE_FIELD_NAME_LIMIT),
        "value": _shorten(value, NOTICE_FIELD_VALUE_LIMIT),
    }


def display_name(project: Project) -> str:
    """Returns the name that the notice calls the project by.

    DISPLAY_NAME in .env wins.
    Without it, a bot is called by the part of its name after discord-bot-, such as Morshu.
    A service keeps its full name, because api-media reads better than Media.
    """
    env = project.root / ".env"
    text = env.read_text(encoding="utf-8") if env.exists() else ""
    if name := (env_value(text, DISPLAY_NAME_KEY) or "").strip():
        return name
    short = project.name.removeprefix(BOT_PREFIX)
    if project.is_bot and short and short != project.name:
        return short[0].upper() + short[1:]
    return project.name


def update_notice(
    project: Project, report: Report, ok: bool, installed: list[InstalledImage]
) -> dict[str, object] | None:
    """Builds the Discord embed of an update, or returns None when there is nothing to tell.

    A quiet night, when nothing new was released and nothing failed, needs no notice.
    A problem that did not stop the update, such as a backup that failed, is named too.
    Its bar is green when everything worked, yellow beside a problem, and red on failure.
    Each installed image gets a line of its own, so a stack of several services still fits.
    """
    name = display_name(project)
    if ok and installed and not report.problems:
        title, color = f"✅ {name} updated", NOTICE_GREEN
    elif ok and installed:
        title, color = (
            f"✅ {name} updated, but something needs attention",
            NOTICE_YELLOW,
        )
    elif ok and report.problems:
        title, color = f"⚠️ {name} needs attention", NOTICE_YELLOW
    elif report.problems:
        title, color = f"❌ {name} was not updated", NOTICE_RED
    else:
        return None
    notice: dict[str, object] = {
        "title": _shorten(title, NOTICE_TITLE_LIMIT),
        "color": color,
        # Discord shows the time in each reader's own time zone.
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if installed:
        lines = [f"**{image.name}** {version_change(image)}" for image in installed]
        notice["description"] = _shorten("\n".join(lines), NOTICE_DESCRIPTION_LIMIT)
    if report.problems:
        fields = [problem_field(problem) for problem in report.problems]
        notice["fields"] = fields[:NOTICE_FIELDS_LIMIT]
    if not ok:
        # The problems say to try again, and a reader in Discord needs to know how.
        notice["footer"] = {"text": NOTICE_RETRY}
    return notice


@contextlib.contextmanager
def one_update_at_a_time() -> Iterator[None]:
    """Waits until no other project on this computer is updating, then holds the turn.

    Creating a folder either works or fails at once, so two projects never both get the turn.
    A turn older than the scheduled task's time limit was never given back, so it is taken over.
    """
    waiting = False
    while True:
        try:
            UPDATE_LOCK.mkdir()
            break
        except FileExistsError:
            try:
                age = time.time() - UPDATE_LOCK.stat().st_mtime
            except FileNotFoundError:
                # The other update finished between the two calls.
                continue
            if age > UPDATE_LOCK_STALE_SECONDS:
                print("  Taking over from an update that stopped without finishing.")
                with contextlib.suppress(OSError):
                    UPDATE_LOCK.rmdir()
                continue
            if not waiting:
                print("  Another project is updating. Waiting until it finishes...")
                waiting = True
            time.sleep(UPDATE_LOCK_POLL_SECONDS)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            UPDATE_LOCK.rmdir()


def update(project: Project, report: Report) -> bool:
    """Installs the newest release, or pulls the latest code and rebuilds in a Git clone."""
    if project.published:
        installed: list[InstalledImage] = []
        with one_update_at_a_time():
            ok = update_release(project, report, installed)
        if notice := update_notice(project, report, ok, installed):
            post_notice(project.root, notice)
        return ok
    section("Updating the code")
    folders = [project.root]
    if project.compose_file == "compose.stack.yml":
        folders += [
            project.root.parent / name for name in stack_siblings(project.compose_text)
        ]
    downloaded = [folder.name for folder in folders if not (folder / ".git").exists()]
    if downloaded:
        names = ", ".join(downloaded)
        report.problem(
            f"{names} is a downloaded copy, not a Git clone, so update cannot pull its code.",
            "Restarting now would rebuild the same code.",
            f"Download the latest release of {names} and copy its files over the folder, "
            "keeping .env. Then run start. A Git clone updates with this action alone.",
        )
        return False
    for folder in folders:
        print(f"  {folder.name}:")
        if not run(["git", "-C", str(folder), "pull", "--ff-only"]):
            report.problem(
                f"Updating {folder.name} failed.",
                "Restarting now would run code that is out of date.",
                "Read git's message above. Commit or stash local changes, "
                "or resolve a diverged branch, then run this script again.",
            )
            return False
    if not start(project, report, pull=True):
        return False
    remove_old_build_cache()
    return True


def schedule(project: Project, report: Report) -> bool:
    """Makes the computer install the newest release every night."""
    if not project.published:
        report.problem(
            "Automatic updates are for downloaded releases, and this folder is a Git clone.",
            "A Git clone may hold changes of its own, which an unattended update could break.",
            "Run the update action whenever you want the latest code.",
        )
        return False
    return schedule_updates(project.root, project.name, report)


def unschedule(project: Project, report: Report) -> bool:
    """Stops installing new releases every night."""
    return unschedule_updates(project.name, report)


def clashing_containers(project: Project) -> list[str]:
    """Lists the running containers that would clash with running the project without Docker.

    A bot in Docker would answer every command a second time.
    An API in Docker already holds the port that the local API needs.
    The services in a bot's stack publish no ports, so they never clash.
    """
    result = docker_info() if is_installed(DOCKER) else None
    if result is None or result.returncode != 0:
        return []
    running = [s.service for s in service_states(project) if s.state == "running"]
    return [s for s in running if s == "bot"] if project.is_bot else running


def run_local(project: Project, report: Report) -> bool:
    """Runs the bot or the API in this window, without Docker, until Ctrl+C."""
    if not check_setup(project, report):
        return False
    clashing = clashing_containers(project)
    if clashing:
        names = ", ".join(clashing)
        if ask(f"{names} already runs in Docker. Stop the Docker copy first?"):
            run([*project.compose, "stop", *clashing])
        else:
            report.skip(f"The Docker copy of {names} kept running.")

    section("Running without Docker")
    if project.is_bot:
        command = ["uv", "run", "python", "bot.py"]
        print(
            "  The bot reaches its services at the URLs in .env, such as http://localhost:8001."
        )
        print("  Start each service first with the run script in its own folder.")
    else:
        port = host_port(project.compose_text)
        package = api_package(project.root) or "app"
        command = ["uv", "run", "uvicorn", f"{package}.main:app", "--port", str(port)]
        print(f"  The API answers at http://localhost:{port}, with its docs at /docs.")
    print("  Press Ctrl+C to stop.")
    try:
        exit_code = subprocess.run(command, check=False).returncode
    except KeyboardInterrupt:
        return True
    if exit_code != 0:
        report.problem(
            f"The {'bot' if project.is_bot else 'API'} stopped with an error.",
            "It is not running.",
            "Read the error above, fix it, and run this script again.",
        )
        return False
    return True


def parse_args(argv: list[str]) -> str:
    """Returns the action to run, which is start when none is given."""
    width = max(len(name) for name in ACTIONS) + 2
    epilog = "\n".join(f"  {name:<{width}}{text}" for name, text in ACTIONS.items())
    parser = argparse.ArgumentParser(
        prog="run",
        description="Starts this project, or runs another everyday action.",
        epilog=f"actions:\n{epilog}",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "action",
        nargs="?",
        default="start",
        choices=list(ACTIONS),
        metavar="action",
        help="One of the actions below. Without one, start runs.",
    )
    # "run help" reads more naturally than "run --help", so both work.
    if argv[:1] == ["help"]:
        argv = ["--help"]
    action: str = parser.parse_args(argv).action
    return action


def main(argv: list[str]) -> int:
    """Runs the requested action and returns the exit code for the run script."""
    action = parse_args(argv)
    # Docker writes straight to the terminal, so this script's lines must not wait in a buffer.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(line_buffering=True)
    project = detect_project(REPO)
    report = Report()
    print(f"=== {REPO.name}: {action} ===")
    handlers = {
        "start": start,
        "stop": stop,
        "status": status,
        "logs": logs,
        "update": update,
        "backup": backup,
        "restore": restore,
        "schedule": schedule,
        "unschedule": unschedule,
        "local": run_local,
    }
    succeeded = handlers[action](project, report)
    if report.problems or report.skipped:
        section("Summary")
        print_problems(report)
    return 0 if succeeded and not report.problems else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        print()
        sys.exit(130)
