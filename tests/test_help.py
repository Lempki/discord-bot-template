"""Tests for cogs/help.py."""

import importlib
import inspect
import pkgutil
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest
from discord import app_commands
from discord.ext import commands

import cogs
from bot import BotApp
from cogs.admin import AdminCog
from cogs.help import (
    DESCRIPTION_LIMIT,
    EMBED_LIMIT,
    MENTION_REPLY_SECONDS,
    PAGE_TARGET,
    Entry,
    Feature,
    GuideButton,
    GuideView,
    HelpCog,
    Page,
    build_pages,
    help_text_name,
    split_text,
)
from cogs.moderation import ModerationCog
from localization import LOCALES
from tests.conftest import GUILD_ID, make_interaction, sent_messages
from utils import database
from utils.about import ProjectInfo, read_project_info
from utils.i18n import SILENT

EN = LOCALES["en"]


def test_a_long_text_splits_without_losing_words() -> None:
    text = "\n".join(["short line", "word " * 300, "x" * 2500, "end"])

    pieces = split_text(text, 1024)

    assert all(len(piece) <= 1024 for piece in pieces)
    assert "".join(pieces).replace(" ", "").replace("\n", "") == text.replace(
        " ", ""
    ).replace("\n", "")


def _descriptions(pages: list[Page]) -> list[str]:
    return [page.embed.description or "" for page in pages[1:]]


def test_pages_respect_every_discord_limit() -> None:
    features = [
        Feature(
            f"Feature {n}",
            "A guide. " * 50,
            [f"/f{n}"],
            [Entry(f"/f{n} cmd{i} <option>", "Explained. " * 60) for i in range(30)],
        )
        for n in range(3)
    ]
    footer_room = 120

    pages = build_pages("Guide", "Intro.", features, footer_room)

    for page in pages:
        assert len(page.embed.description or "") <= DESCRIPTION_LIMIT
        assert len(page.embed) + footer_room <= EMBED_LIMIT
        assert not page.embed.fields
    # Every command of every feature has its own header on some page.
    text = "\n".join(_descriptions(pages))
    assert all(
        f"**/f{n} cmd{i} <option>**" in text for n in range(3) for i in range(30)
    )
    # A feature too long for one page continues on the next, under the same title.
    assert [page.feature for page in pages].count(0) > 1
    assert pages[0].feature is None


def test_a_page_breaks_between_commands_once_it_is_long_enough() -> None:
    entries = [Entry(f"/f cmd{i}", "Explained. " * 40) for i in range(7)]
    feature = Feature("F", "A guide.", ["/f"], entries)

    pages = build_pages("Guide", "", [feature], 0)

    descriptions = _descriptions(pages)
    assert len(descriptions) > 1
    assert descriptions[0].startswith("A guide.")
    for description in descriptions:
        assert len(description) <= PAGE_TARGET
        # Each page starts with a command's header, and no explanation is split.
        assert description.count("**/f cmd") == description.count("Explained. " * 40)
    assert all(d.split("\n")[0].startswith("**/f cmd") for d in descriptions[1:])


def test_a_command_longer_than_the_target_gets_a_page_of_its_own() -> None:
    short = Entry("/f short", "Short.")
    long = Entry("/f long", "Sentence. " * 300)
    feature = Feature("F", "", ["/f"], [short, long, short])

    pages = build_pages("Guide", "", [feature], 0)

    assert _descriptions(pages) == [
        "**/f short**\nShort.",
        "**/f long**\n" + "Sentence. " * 300,
        "**/f short**\nShort.",
    ]


def test_a_command_longer_than_a_page_continues_on_the_next() -> None:
    feature = Feature("F", "", ["/f"], [Entry("/f long", "Sentence.\n" * 600)])

    pages = build_pages("Guide", "", [feature], 0)

    descriptions = _descriptions(pages)
    assert len(descriptions) == 2
    assert descriptions[0].startswith("**/f long**\n")
    assert all(len(d) <= DESCRIPTION_LIMIT for d in descriptions)
    assert "\n".join(descriptions).count("Sentence.") == 600


def test_a_usage_shows_as_written_in_bold() -> None:
    feature = Feature("F", "", ["/f"], [Entry("/f set <a_b> [c*d]", "Sets.")])

    (_, page) = build_pages("Guide", "", [feature], 0)

    assert page.embed.description == "**/f set <a\\_b> [c\\*d]**\nSets."


async def _features(
    bot: BotApp,
    permissions: discord.Permissions,
    *cogs_to_add: commands.Cog,
    guild_id: int | None = GUILD_ID,
) -> list[Feature]:
    await bot.add_cog(AdminCog(bot))
    await bot.add_cog(ModerationCog(bot))
    await bot.add_cog(HelpCog(bot))
    for cog in cogs_to_add:
        await bot.add_cog(cog)
    interaction = make_interaction(guild_id=guild_id)
    interaction.permissions = permissions
    interaction.translate.return_value = None
    return await bot.cogs["Help"]._features(interaction)  # type: ignore[attr-defined, no-any-return]


class GuideLessCog(commands.Cog, name="Gadgets"):
    """A bot's own feature that has no guide or explanation texts yet."""

    @app_commands.command(name="gizmo")
    @app_commands.describe(size="How big the gizmo is.")
    async def gizmo(self, interaction: discord.Interaction, size: int = 1) -> None:
        """Do a gizmo thing."""


async def test_an_admin_reads_every_command_under_its_own_header(bot: BotApp) -> None:
    features = await _features(bot, discord.Permissions.all())
    by_title = {feature.title: feature for feature in features}

    # The guide is what /help shows, so the help cog has no page of its own.
    assert list(by_title) == [EN.section_moderation, EN.section_admin]
    moderation = by_title[EN.section_moderation]
    assert moderation.guide == EN.guide_moderation
    # A feature's main commands come before its groups.
    assert moderation.entries[0].usage == "/warn <member> [reason]"
    assert moderation.entries[-1].usage == "/warnings clear <member>"
    assert moderation.roots == [
        "/warn",
        "/kick",
        "/ban",
        "/timeout",
        "/untimeout",
        "/purge",
        "/warnings",
    ]
    admin = by_title[EN.section_admin].entries[0]
    assert admin.usage == "/admin channel [channel]"
    assert admin.text.startswith(EN.help_cmd_admin_channel)
    # The options follow, as each command describes them, with any choices.
    warnaction = next(
        e for e in by_title[EN.section_admin].entries if "warnaction" in e.usage
    )
    assert warnaction.text.endswith(
        "• `action` What happens at the warning limit. (Kick, Ban, Timeout)"
    )


async def test_a_member_reads_only_the_features_they_can_use(bot: BotApp) -> None:
    features = await _features(bot, discord.Permissions.none(), GuideLessCog())

    assert [feature.title for feature in features] == ["Gadgets"]


async def test_server_only_commands_stay_out_of_direct_messages(bot: BotApp) -> None:
    features = await _features(
        bot, discord.Permissions.all(), GuideLessCog(), guild_id=None
    )

    assert [feature.title for feature in features] == ["Gadgets"]


async def test_a_command_without_an_explanation_shows_its_description(
    bot: BotApp,
) -> None:
    features = await _features(bot, discord.Permissions.none(), GuideLessCog())

    assert features[0] == Feature(
        "Gadgets",
        "",
        ["/gizmo"],
        [Entry("/gizmo [size]", "Do a gizmo thing.\n• `size` How big the gizmo is.")],
    )


async def _open_guide(bot: BotApp) -> tuple[GuideView, MagicMock]:
    await bot.add_cog(HelpCog(bot))
    await bot.add_cog(AdminCog(bot))
    await bot.add_cog(ModerationCog(bot))
    interaction = make_interaction()
    interaction.permissions = discord.Permissions.all()
    interaction.translate.return_value = None
    await bot.cogs["Help"].send_guide(interaction)  # type: ignore[attr-defined]
    kwargs = interaction.response.send_message.call_args.kwargs
    return kwargs["view"], interaction


async def test_the_guide_opens_privately_on_its_overview(bot: BotApp) -> None:
    view, interaction = await _open_guide(bot)

    kwargs = interaction.response.send_message.call_args.kwargs
    assert kwargs["ephemeral"] is True
    overview = kwargs["embed"]
    assert overview.title == EN.help_title
    assert f"**{EN.section_admin}** `/admin`" in (overview.description or "")
    pages = len(view.pages)
    assert overview.footer.text == "\n".join(
        [EN.help_page.format(page=1, pages=pages), EN.help_footer]
    )
    assert [option.label for option in view.select.options] == [
        EN.help_overview,
        EN.section_moderation,
        EN.section_admin,
    ]
    assert view.previous.disabled is True
    assert view.next.disabled is False
    assert (view.previous.label, view.next.label) == (EN.help_previous, EN.help_next)
    assert view.opened_by is interaction


async def test_the_buttons_and_the_menu_turn_the_pages(bot: BotApp) -> None:
    view, _ = await _open_guide(bot)
    press = make_interaction()
    press.response.edit_message = AsyncMock()

    await view.next.callback(press)  # type: ignore[call-arg]

    assert view.page == 1
    assert press.response.edit_message.call_args.kwargs["embed"].title == (
        EN.section_moderation
    )
    admin_page = view.select.options[2].value
    view.select._values = [admin_page]  # type: ignore[attr-defined]
    await view.select.callback(press)
    assert view.page == int(admin_page)
    assert next(o for o in view.select.options if o.default).label == EN.section_admin
    view.page = len(view.pages) - 2
    await view.next.callback(press)  # type: ignore[call-arg]
    assert view.next.disabled is True


async def test_only_the_member_who_opened_the_guide_turns_it(bot: BotApp) -> None:
    view, interaction = await _open_guide(bot)
    other = make_interaction(user=MagicMock(id=1))

    assert await view.interaction_check(interaction) is True
    assert await view.interaction_check(other) is False


async def test_the_controls_turn_off_when_the_guide_times_out(bot: BotApp) -> None:
    view, interaction = await _open_guide(bot)
    interaction.edit_original_response = AsyncMock()

    await view.on_timeout()

    assert view.select.disabled and view.previous.disabled and view.next.disabled
    interaction.edit_original_response.assert_awaited_once_with(view=view)


def _loaded_commands() -> list[app_commands.Command[commands.Cog, ..., object]]:
    """Collects every command of every cog that this bot ships, except the help cog's own."""
    found: list[app_commands.Command[commands.Cog, ..., object]] = []
    for module_info in pkgutil.iter_modules(cogs.__path__):
        module = importlib.import_module(f"cogs.{module_info.name}")
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if not issubclass(cls, commands.Cog) or cls.__module__ != module.__name__:
                continue
            if cls is HelpCog:
                continue
            for command in cls.__cog_app_commands__:
                if isinstance(command, app_commands.Group):
                    found += [
                        c
                        for c in command.walk_commands()
                        if isinstance(c, app_commands.Command)
                    ]
                else:
                    found.append(command)
    return found


@pytest.mark.parametrize("code", [code for code in LOCALES if code != SILENT])
def test_every_command_is_explained_in_every_language(code: str) -> None:
    strings = LOCALES[code]
    missing = [
        help_text_name(command)
        for command in _loaded_commands()
        if not getattr(strings, help_text_name(command), "")
    ]
    assert missing == [], (
        f"Language '{code}' has no /help explanation for: {', '.join(missing)}. "
        "Add the field to Strings and give it a text in every language."
    )


async def test_the_introduction_names_the_bot_channel(db: None, bot: BotApp) -> None:
    await database.upsert_settings(GUILD_ID, bot_channel_id=42)
    cog = HelpCog(bot)
    interaction = make_interaction()

    introduction = await cog._introduction(interaction)

    assert introduction == "\n\n".join(
        [EN.help_intro, EN.help_bot_channel.format(channel="<#42>")]
    )


async def test_about_shows_the_version_and_the_link(bot: BotApp) -> None:
    await bot.add_cog(HelpCog(bot))
    bot.project = ProjectInfo("discord-bot-x", "9.9.9", "https://github.com/x/y")
    interaction = make_interaction()

    await bot.cogs["Help"].about.callback(bot.cogs["Help"], interaction)  # type: ignore[attr-defined]

    (message,) = sent_messages(interaction)
    assert message.startswith("**discord-bot-x** 9.9.9")
    assert "<t:" in message
    assert message.endswith(
        LOCALES["en"].about_link.format(url="https://github.com/x/y")
    )
    assert interaction.response.send_message.call_args.kwargs["ephemeral"] is True


async def test_about_answers_even_when_public_replies_are_muted() -> None:
    from config import Config

    muted = BotApp(Config(discord_token="t", locale="silent"))
    await muted.add_cog(HelpCog(muted))
    interaction = make_interaction()

    await muted.cogs["Help"].about.callback(muted.cogs["Help"], interaction)  # type: ignore[attr-defined]

    assert sent_messages(interaction)


def test_project_info_comes_from_pyproject(tmp_path: Path) -> None:
    path = tmp_path / "pyproject.toml"
    path.write_text(
        """\
[project]
name = "discord-bot-x"
version = "1.2.3"

[project.urls]
Repository = "https://github.com/x/y"
""",
        encoding="utf-8",
    )

    assert read_project_info(path) == ProjectInfo(
        "discord-bot-x", "1.2.3", "https://github.com/x/y"
    )
    assert read_project_info(tmp_path / "missing.toml").version == "unknown"


def mention(
    bot: BotApp, content: str, *, author_id: int = 7, is_bot: bool = False
) -> MagicMock:
    """A message in a guild that says content, from a member or another bot."""
    message = MagicMock(spec=discord.Message)
    message.content = content
    message.author = MagicMock(id=author_id, bot=is_bot)
    message.guild = MagicMock(
        id=GUILD_ID, preferred_locale=discord.Locale.american_english
    )
    message.reply = AsyncMock()
    message.channel.send = AsyncMock()
    return message


def bot_user(bot: BotApp, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(type(bot), "user", property(lambda _: MagicMock(id=999)))


async def test_a_bare_mention_gets_a_reply_with_the_guide_button(
    bot: BotApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    bot_user(bot, monkeypatch)
    cog = HelpCog(bot)
    message = mention(bot, " <@999> ")

    await cog.on_message(message)

    message.reply.assert_awaited_once()
    call = message.reply.call_args
    assert call.args == (EN.mention_reply,)
    assert call.kwargs["mention_author"] is False
    assert call.kwargs["delete_after"] == MENTION_REPLY_SECONDS
    assert isinstance(call.kwargs["view"], GuideButton)
    assert call.kwargs["view"].show.label == EN.mention_button


async def test_a_mention_with_words_or_from_a_bot_gets_no_reply(
    bot: BotApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    bot_user(bot, monkeypatch)
    cog = HelpCog(bot)
    talk = mention(bot, "<@999> what do you think?")
    other_bot = mention(bot, "<@999>", is_bot=True)

    await cog.on_message(talk)
    await cog.on_message(other_bot)

    talk.reply.assert_not_awaited()
    other_bot.reply.assert_not_awaited()


async def test_a_member_who_mentions_again_soon_gets_one_reply(
    bot: BotApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    bot_user(bot, monkeypatch)
    cog = HelpCog(bot)
    first, second = mention(bot, "<@!999>"), mention(bot, "<@999>")

    await cog.on_message(first)
    await cog.on_message(second)

    first.reply.assert_awaited_once()
    second.reply.assert_not_awaited()


async def test_without_read_message_history_the_reply_goes_to_the_channel(
    bot: BotApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    bot_user(bot, monkeypatch)
    cog = HelpCog(bot)
    message = mention(bot, "<@999>")
    message.reply.side_effect = discord.Forbidden(
        MagicMock(status=403), "Missing Permissions"
    )

    await cog.on_message(message)

    message.channel.send.assert_awaited_once()
    assert message.channel.send.call_args.args == (EN.mention_reply,)


async def test_the_guide_button_opens_the_overview_privately(bot: BotApp) -> None:
    await bot.add_cog(HelpCog(bot))
    await bot.add_cog(AdminCog(bot))
    cog = bot.cogs["Help"]
    press = make_interaction()
    press.permissions = discord.Permissions.all()
    press.translate.return_value = None

    await GuideButton(cog, EN).show.callback(press)  # type: ignore[arg-type, call-arg]

    kwargs = press.response.send_message.call_args.kwargs
    assert kwargs["ephemeral"] is True
    assert kwargs["embed"].title == EN.help_title
    assert isinstance(kwargs["view"], GuideView)


async def test_about_counts_only_where_the_bot_installs(bot: BotApp) -> None:
    from config import Config, InstallTarget

    both = BotApp(
        Config(
            discord_token="t",
            locale="en",
            install_to=frozenset({InstallTarget.SERVERS, InstallTarget.USERS}),
        )
    )
    users = BotApp(
        Config(
            discord_token="t",
            locale="en",
            install_to=frozenset({InstallTarget.USERS}),
        )
    )
    info = MagicMock(approximate_user_install_count=3)
    replies = []
    for app in (bot, both, users):
        app.application_info = AsyncMock(return_value=info)  # type: ignore[method-assign]
        await app.add_cog(HelpCog(app))
        interaction = make_interaction()
        await app.cogs["Help"].about.callback(app.cogs["Help"], interaction)  # type: ignore[attr-defined]
        (message,) = sent_messages(interaction)
        replies.append(message)

    servers_only, servers_and_users, users_only = replies
    assert "Servers: 0" in servers_only
    assert "Users" not in servers_only
    assert "Servers: 0\nUsers: 3" in servers_and_users
    assert "Servers" not in users_only
    assert "Users: 3" in users_only


async def test_about_shows_an_unknown_install_count_when_discord_fails() -> None:
    from config import Config, InstallTarget

    app = BotApp(
        Config(
            discord_token="t", locale="en", install_to=frozenset({InstallTarget.USERS})
        )
    )
    app.application_info = AsyncMock(  # type: ignore[method-assign]
        side_effect=discord.HTTPException(MagicMock(status=503), "unavailable")
    )
    await app.add_cog(HelpCog(app))
    interaction = make_interaction()

    await app.cogs["Help"].about.callback(app.cogs["Help"], interaction)  # type: ignore[attr-defined]

    (message,) = sent_messages(interaction)
    assert "Users: ?" in message
