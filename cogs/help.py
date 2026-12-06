"""The /help command, a paged guide to the bot's features and commands, and /about.

The guide opens on an overview of the features.
Each feature then has its own page, where every command has its own header and explanation.
A message that only mentions the bot gets a short reply with a button that opens the same guide.
"""

import contextlib
import logging
import math
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from config import InstallTarget
from utils import database
from utils.replies import respond

if TYPE_CHECKING:
    from bot import BotApp
    from localization import Strings

log = logging.getLogger(__name__)

# Discord's embed limits.
TITLE_LIMIT = 256
DESCRIPTION_LIMIT = 4096
FOOTER_LIMIT = 2048
EMBED_LIMIT = 6000

# Discord's limits for menus and buttons.
OPTIONS_PER_SELECT = 25
OPTION_TEXT_LIMIT = 100
PLACEHOLDER_LIMIT = 150
BUTTON_LABEL_LIMIT = 80

# A feature's page takes more commands only while it stays this short, so a page fits a screen.
# A page breaks only between commands, so a command longer than this still gets a page of its own.
PAGE_TARGET = 2000

AnyCommand = app_commands.Command[commands.Cog, ..., object]

# The guide shows the core features in this order, after the bot's own features.
# The help cog itself has no page, because the guide is what /help shows.
CORE_ORDER = ("media", "voice", "info", "moderation", "admin", "template")

# The guide's controls stop working a little before Discord's 15 minutes.
# An ephemeral message can only be edited through its interaction, whose token lasts 15 minutes.
GUIDE_SECONDS = 14 * 60

# The reply to a mention deletes itself after this long, so it does not stay in the chat.
MENTION_REPLY_SECONDS = 60

# A member who mentions the bot again within this long gets no second reply.
MENTION_COOLDOWN_SECONDS = 30


@dataclass(frozen=True)
class Entry:
    """One command of the guide, with its usage as the header and its explanation below."""

    usage: str
    text: str


@dataclass(frozen=True)
class Feature:
    """One cog's part of the guide: its title, its guide paragraph, and its visible commands."""

    title: str
    guide: str
    roots: list[str]
    entries: list[Entry]


@dataclass(frozen=True)
class Page:
    """One page of the guide, and the index of its feature, or None for the overview."""

    embed: discord.Embed
    feature: int | None


def help_text_name(command: AnyCommand) -> str:
    """Returns the Strings field that explains a command, such as help_cmd_music_seek."""
    return "help_cmd_" + command.qualified_name.replace(" ", "_")


def usage(command: AnyCommand) -> str:
    """Shows how to type a command, with required options in <> and optional ones in []."""
    parts = [f"/{command.qualified_name}"]
    for parameter in command.parameters:
        parts.append(
            f"<{parameter.display_name}>"
            if parameter.required
            else f"[{parameter.display_name}]"
        )
    return " ".join(parts)


def _required_permissions(command: AnyCommand) -> discord.Permissions | None:
    """Returns the default permissions of a command or of its nearest parent group."""
    node: AnyCommand | app_commands.Group | None = command
    while node is not None:
        if node.default_permissions is not None:
            return node.default_permissions
        node = node.parent
    return None


def _milliseconds(seconds: float) -> str:
    """Shows a latency in milliseconds, or a question mark before the first heartbeat answers."""
    return str(round(seconds * 1000)) if math.isfinite(seconds) else "?"


def _count(count: int | None) -> str:
    """Shows a count, or a question mark when it is unknown."""
    return "?" if count is None else str(count)


def _is_guild_only(command: AnyCommand) -> bool:
    node: AnyCommand | app_commands.Group | None = command
    while node is not None:
        if node.guild_only or (
            node.allowed_contexts is not None and not node.allowed_contexts.dm_channel
        ):
            return True
        node = node.parent
    return False


def leaf_commands(cog: commands.Cog) -> list[AnyCommand]:
    """Returns every runnable command of a cog, including subcommands of its groups.

    The commands keep the order of the cog's code, except that shallower commands come first.
    A feature's main commands, such as /play, so come before its groups, such as /music.
    """
    leaves: list[AnyCommand] = []
    for command in cog.get_app_commands():
        if isinstance(command, app_commands.Group):
            leaves.extend(
                c
                for c in command.walk_commands()
                if isinstance(c, app_commands.Command)
            )
        else:
            leaves.append(command)
    return sorted(leaves, key=lambda c: len(c.qualified_name.split()))


def split_text(text: str, limit: int) -> list[str]:
    """Splits a text into pieces within a limit, at line breaks, then at spaces, losing nothing."""
    pieces: list[str] = []
    current = ""
    for line in text.split("\n"):
        while len(line) > limit:
            cut = line.rfind(" ", 0, limit)
            if cut <= 0:
                cut = limit
            if current:
                pieces.append(current)
                current = ""
            pieces.append(line[:cut])
            line = line[cut:].lstrip(" ")
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit:
            pieces.append(current)
            candidate = line
        current = candidate
    if current:
        pieces.append(current)
    return pieces


def _block(entry: Entry) -> str:
    """Writes one command as its usage in bold, with its explanation below."""
    header = f"**{discord.utils.escape_markdown(entry.usage)}**"
    return f"{header}\n{entry.text}" if entry.text else header


def _embed(title: str, description: str = "") -> discord.Embed:
    return discord.Embed(
        colour=discord.Colour.blurple(),
        title=title[:TITLE_LIMIT] or None,
        description=description or None,
    )


def build_pages(
    title: str, introduction: str, features: list[Feature], footer_room: int
) -> list[Page]:
    """Lays the guide out as an overview page followed by the pages of each feature.

    A feature's page holds its guide paragraph and then its commands, each under its usage in bold.
    The commands are in the description, because a field holds only 1024 characters.
    A longer explanation would continue in a field without a name, which shows as a gap.
    A feature continues on the next page, between two commands, once a page reaches PAGE_TARGET.
    Only a command longer than Discord allows is split at a line break onto the next page.
    Each page leaves footer_room characters for the footer that names the page.

    Args:
        title: The overview page's title.
        introduction: The text above the list of features on the overview.
        features: The features the member can use, in the guide's order.
        footer_room: The length of the longest footer any page gets.

    Returns:
        The pages, with the overview first.
    """
    budget = EMBED_LIMIT - footer_room
    lines = [
        f"**{feature.title}** {' '.join(f'`{root}`' for root in feature.roots)}"
        for feature in features
    ]
    overview = "\n\n".join(part for part in (introduction, "\n".join(lines)) if part)
    room = min(DESCRIPTION_LIMIT, budget - len(title[:TITLE_LIMIT]))
    pages = [Page(_embed(title, overview[:room]), None)]
    for index, feature in enumerate(features):
        room = min(DESCRIPTION_LIMIT, budget - len(feature.title[:TITLE_LIMIT]))
        texts: list[str] = []
        current = ""
        blocks = [feature.guide] + [_block(entry) for entry in feature.entries]
        for block in blocks:
            if not block:
                continue
            candidate = f"{current}\n\n{block}" if current else block
            if len(candidate) <= PAGE_TARGET or (not current and len(block) <= room):
                current = candidate
                continue
            if current:
                texts.append(current)
            *full, current = split_text(block, room)
            texts.extend(full)
        texts.append(current)
        pages.extend(Page(_embed(feature.title, text), index) for text in texts)
    return pages


def _footer(s: Strings, page: int, pages: int) -> str:
    """Names the page, followed by the line about /about."""
    lines = [s.help_page.format(page=page, pages=pages), s.help_footer]
    return "\n".join(line for line in lines if line)[:FOOTER_LIMIT]


def _feature_order(cog: commands.Cog) -> tuple[int, str]:
    """Sorts the bot's own features first, then the core features in CORE_ORDER."""
    name = cog.qualified_name.lower()
    rank = CORE_ORDER.index(name) + 1 if name in CORE_ORDER else 0
    return rank, name


class HelpCog(commands.Cog, name="Help"):
    """Explains the loaded features that the user may use, with their commands."""

    def __init__(self, bot: BotApp) -> None:
        self.bot = bot
        # When each member last got a reply to a mention.
        self._mentioned: dict[int, float] = {}

    def _visible(
        self, interaction: discord.Interaction, cog: commands.Cog
    ) -> list[AnyCommand]:
        """Returns the commands of a cog that the member may use where they asked."""
        in_guild = interaction.guild is not None
        visible: list[AnyCommand] = []
        for command in leaf_commands(cog):
            required = _required_permissions(command)
            if (
                in_guild
                and required is not None
                and not required <= interaction.permissions
            ):
                continue
            if not in_guild and _is_guild_only(command):
                continue
            visible.append(command)
        return visible

    async def _entry(
        self, interaction: discord.Interaction, command: AnyCommand
    ) -> Entry:
        """Explains one command, followed by its options as the command itself describes them."""
        s = self.bot.strings_for(interaction, private=True)
        explanation: str = getattr(s, help_text_name(command), "")
        if not explanation:
            # A command without an explanation shows its description, so it never goes missing.
            explanation = await _translate(interaction, command.description)
        lines = [explanation]
        for parameter in command.parameters:
            description = await _translate(interaction, parameter.description)
            line = f"• `{parameter.display_name}` {description}"
            if parameter.choices:
                names = [
                    await _translate(interaction, choice.name)
                    for choice in parameter.choices
                ]
                line += f" ({', '.join(names)})"
            lines.append(line)
        return Entry(usage(command), "\n".join(lines))

    async def _features(self, interaction: discord.Interaction) -> list[Feature]:
        s = self.bot.strings_for(interaction, private=True)
        features: list[Feature] = []
        for cog in sorted(self.bot.cogs.values(), key=_feature_order):
            if cog is self:
                # /help would explain itself, and the footer names /about instead.
                continue
            visible = self._visible(interaction, cog)
            if not visible:
                # A feature that the member cannot use, such as moderation, stays out.
                continue
            name = cog.qualified_name.lower()
            title: str = getattr(s, f"section_{name}", "") or cog.qualified_name
            guide: str = getattr(s, f"guide_{name}", "")
            # A group such as /music counts once, so the overview stays short.
            roots = list(
                dict.fromkeys(f"/{c.qualified_name.split()[0]}" for c in visible)
            )
            entries = [await self._entry(interaction, command) for command in visible]
            features.append(Feature(title, guide, roots, entries))
        return features

    async def _introduction(self, interaction: discord.Interaction) -> str:
        """Says what the bot is for, and where its commands work when a server limits them."""
        s = self.bot.strings_for(interaction, private=True)
        lines = [s.help_intro]
        if interaction.guild is not None:
            try:
                settings = await database.get_settings(interaction.guild.id)
            except Exception as error:
                log.info(f"Could not read the bot channel for the guide: {error!r}")
            else:
                if settings.bot_channel_id:
                    channel = f"<#{settings.bot_channel_id}>"
                    lines.append(s.help_bot_channel.format(channel=channel))
        return "\n\n".join(line for line in lines if line)

    @app_commands.command(name="help")
    async def help_command(self, interaction: discord.Interaction) -> None:
        """Show a guide to the bot's features and the commands you can use here."""
        await self.send_guide(interaction)

    async def send_guide(self, interaction: discord.Interaction) -> None:
        """Shows the guide's overview privately, for /help and the mention reply's button."""
        s = self.bot.strings_for(interaction, private=True)
        features = await self._features(interaction)
        if not features:
            await respond(interaction, s.help_empty, ephemeral=True)
            return
        introduction = await self._introduction(interaction)
        footer_room = len(_footer(s, 999, 999))
        pages = build_pages(s.help_title, introduction, features, footer_room)
        view = GuideView(s, pages, features, owner_id=interaction.user.id)
        await interaction.response.send_message(
            embed=view.current(), view=view, ephemeral=True
        )
        view.opened_by = interaction

    @app_commands.command(name="about")
    async def about(self, interaction: discord.Interaction) -> None:
        """Show the bot's version, how long it has been online, and its response time."""
        s = self.bot.strings_for(interaction, private=True)
        project = self.bot.project
        lines = [
            s.about_text.format(
                name=project.name,
                version=project.version,
                since=discord.utils.format_dt(self.bot.started_at, "R"),
                latency=_milliseconds(self.bot.latency),
            )
        ]
        # Each count shows only where people can install the bot.
        # A bot installed only to accounts therefore shows no servers.
        install_to = self.bot.config.install_to
        if InstallTarget.SERVERS in install_to:
            lines.append(s.about_servers.format(count=len(self.bot.guilds)))
        if InstallTarget.USERS in install_to:
            count = await self._user_install_count()
            lines.append(s.about_user_installs.format(count=_count(count)))
        if project.repository:
            lines.append(s.about_link.format(url=project.repository))
        # Placeholders are filled already, so braces in the values must stay as they are.
        message = "\n".join(line for line in lines if line)
        await respond(
            interaction,
            message.replace("{", "{{").replace("}", "}}"),
            ephemeral=True,
        )

    async def _user_install_count(self) -> int | None:
        """Asks Discord how many accounts installed the bot, or returns None when it cannot tell.

        Discord counts user installs only in the application's info, which it updates now and then.
        The info is fetched for each /about, because the copy from startup grows stale.
        """
        try:
            info = await self.bot.application_info()
        except discord.HTTPException as error:
            log.warning(f"Could not read the application info for /about: {error}")
            return None
        return info.approximate_user_install_count

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        """Answers a message that only mentions the bot with a button that opens the guide.

        Discord gives a bot the text of a message that mentions it, without Message Content.
        A mention with other words gets no answer, because it may be meant for people.
        """
        user = self.bot.user
        if user is None or message.author.bot or message.guild is None:
            return
        if message.content.strip() not in (f"<@{user.id}>", f"<@!{user.id}>"):
            return
        now = time.monotonic()
        # Expired cooldowns go, so the record never grows past the members of the last half minute.
        self._mentioned = {
            member: at
            for member, at in self._mentioned.items()
            if now - at < MENTION_COOLDOWN_SECONDS
        }
        last = self._mentioned.get(message.author.id)
        if last is not None and now - last < MENTION_COOLDOWN_SECONDS:
            return
        self._mentioned[message.author.id] = now
        # The member asked, and the reply deletes itself, so it is sent even under LOCALE=silent.
        s = self.bot.strings_for(message.guild, private=True)
        if not s.mention_reply:
            return
        view = GuideButton(self, s)
        try:
            await message.reply(
                s.mention_reply,
                view=view,
                mention_author=False,
                delete_after=MENTION_REPLY_SECONDS,
            )
        except discord.Forbidden:
            # A reply needs Read Message History, so a bot without it answers in the channel.
            with contextlib.suppress(discord.HTTPException):
                await message.channel.send(
                    s.mention_reply, view=view, delete_after=MENTION_REPLY_SECONDS
                )
        except discord.HTTPException as error:
            log.info(f"Could not answer a mention in {message.guild.id}: {error!r}")

    async def cog_load(self) -> None:
        """Logs that the cog is ready."""
        log.info(f"{self.qualified_name} cog loaded.")


async def _translate(interaction: discord.Interaction, text: str) -> str:
    """Returns a command text in the member's language, or as written without a translation."""
    return await interaction.translate(text) or text


class FeatureSelect(discord.ui.Select["GuideView"]):
    """The menu that jumps to the overview or to the first page of a feature."""

    def __init__(self, s: Strings, pages: list[Page], features: list[Feature]) -> None:
        options = [
            discord.SelectOption(label=s.help_overview[:OPTION_TEXT_LIMIT], value="0")
        ]
        for index, feature in enumerate(features[: OPTIONS_PER_SELECT - 1]):
            first = next(i for i, page in enumerate(pages) if page.feature == index)
            options.append(
                discord.SelectOption(
                    label=feature.title[:OPTION_TEXT_LIMIT],
                    value=str(first),
                    description=" ".join(feature.roots)[:OPTION_TEXT_LIMIT] or None,
                )
            )
        super().__init__(
            placeholder=s.help_select[:PLACEHOLDER_LIMIT] or None,
            options=options,
            row=0,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        """Turns to the chosen page."""
        if self.view is not None:
            await self.view.turn_to(interaction, int(self.values[0]))


class GuideView(discord.ui.View):
    """The guide's pages, with a menu of features and buttons to the previous and next page.

    Only the member who opened the guide can turn its pages.
    The controls are disabled when the view times out.
    """

    def __init__(
        self,
        s: Strings,
        pages: list[Page],
        features: list[Feature],
        *,
        owner_id: int,
    ) -> None:
        super().__init__(timeout=GUIDE_SECONDS)
        self.pages = pages
        self.owner_id = owner_id
        self.page = 0
        # The interaction that sent the guide, which is the only way to edit an ephemeral message.
        self.opened_by: discord.Interaction | None = None
        for number, page in enumerate(pages, start=1):
            page.embed.set_footer(text=_footer(s, number, len(pages)) or None)
        self.previous.label = s.help_previous[:BUTTON_LABEL_LIMIT]
        self.next.label = s.help_next[:BUTTON_LABEL_LIMIT]
        self.select = FeatureSelect(s, pages, features)
        self.add_item(self.select)
        self._refresh()

    def current(self) -> discord.Embed:
        """Returns the embed of the page that shows now."""
        return self.pages[self.page].embed

    def _first_page(self, feature: int | None) -> int:
        """Returns the page that a feature starts on, which is 0 for the overview."""
        if feature is None:
            return 0
        return next(i for i, page in enumerate(self.pages) if page.feature == feature)

    def _refresh(self) -> None:
        """Marks the current feature in the menu and disables the buttons at either end."""
        selected = str(self._first_page(self.pages[self.page].feature))
        for option in self.select.options:
            option.default = option.value == selected
        self.previous.disabled = self.page == 0
        self.next.disabled = self.page == len(self.pages) - 1

    async def turn_to(self, interaction: discord.Interaction, page: int) -> None:
        """Shows another page in place of the current one."""
        self.page = max(0, min(page, len(self.pages) - 1))
        self._refresh()
        await interaction.response.edit_message(embed=self.current(), view=self)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Lets only the member who opened the guide turn its pages."""
        return interaction.user.id == self.owner_id

    @discord.ui.button(style=discord.ButtonStyle.secondary, row=1)
    async def previous(
        self, interaction: discord.Interaction, _: discord.ui.Button[GuideView]
    ) -> None:
        """Turns to the previous page."""
        await self.turn_to(interaction, self.page - 1)

    @discord.ui.button(style=discord.ButtonStyle.secondary, row=1)
    async def next(
        self, interaction: discord.Interaction, _: discord.ui.Button[GuideView]
    ) -> None:
        """Turns to the next page."""
        await self.turn_to(interaction, self.page + 1)

    async def on_timeout(self) -> None:
        """Disables the controls, so a guide that no longer answers does not look usable."""
        self.select.disabled = True
        self.previous.disabled = True
        self.next.disabled = True
        if self.opened_by is None:
            return
        with contextlib.suppress(discord.HTTPException):
            await self.opened_by.edit_original_response(view=self)


class GuideButton(discord.ui.View):
    """The button under a reply to a mention, which opens the guide for whoever presses it."""

    def __init__(self, cog: HelpCog, s: Strings) -> None:
        super().__init__(timeout=MENTION_REPLY_SECONDS)
        self.cog = cog
        self.show.label = s.mention_button or None

    @discord.ui.button(emoji="📖", style=discord.ButtonStyle.primary)
    async def show(
        self, interaction: discord.Interaction, _: discord.ui.Button[GuideButton]
    ) -> None:
        """Shows the guide's overview privately, in the presser's own language."""
        await self.cog.send_guide(interaction)


async def setup(bot: BotApp) -> None:
    """Adds the cog. discord.py calls this when the extension loads."""
    await bot.add_cog(HelpCog(bot))
