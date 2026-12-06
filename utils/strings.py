"""Messages used by the core cogs, in every language the template ships.

Each bot's localization.py extends CoreStrings with its own messages and can override any core text.
Placeholders in braces are filled with str.format().
An empty string means the bot sends nothing for that event.
A field named like another one plus _one, such as purge_done_one, is that text's singular form, which a cog picks when the number is 1.
"""

from dataclasses import dataclass
from typing import ClassVar

__all__ = ["CORE_COMMAND_TEXT", "CORE_TEXT", "CoreStrings"]


@dataclass(frozen=True)
class CoreStrings:
    """Every user-facing message the core cogs send. All fields default to silence."""

    # Texts with a number that never need a singular form, because the number is never 1 or reads the same at 1.
    # Every other text with {count}, {more}, {left}, {minutes}, {seconds}, or {hours} has a _one field, which a test checks.
    # A bot's Strings adds its own with NO_SINGULAR = CoreStrings.NO_SINGULAR | {...}.
    NO_SINGULAR: ClassVar[frozenset[str]] = frozenset(
        {
            # Short units, as in "1 min".
            "cooldown",
            "queued_one_wait",
            "session_hours",
            "session_minutes",
            # Playlist texts, which only run for two tracks or more.
            "queued_many",
            "queued_many_next",
            "session_title",
            # Labels with a count after them, as in "Servers: 1".
            "about_servers",
            "about_user_installs",
            # Totals and ratios, as in "(1 in total)" and "1/3".
            "automod_keywords_header",
            "warnings_list_header",
            "automod_warned",
            "warn_issued",
            "admin_threshold_set",
        }
    )

    # General.
    bot_channel_only: str = ""
    command_failed: str = ""
    # The placeholder of cooldown is {seconds}, the wait before the command works again.
    cooldown: str = ""
    command_unavailable: str = ""
    command_not_allowed: str = ""
    # The template cog's example command.
    example_hello: str = ""

    # Voice. Placeholders are {user} and {channel}.
    # A reply leaves out {user}, because Discord shows who ran the command above it.
    not_in_voice: str = ""
    bot_not_in_voice: str = ""
    already_same_channel: str = ""
    joined_voice: str = ""
    moved_voice: str = ""
    left_voice: str = ""
    skipped: str = ""
    nothing_playing: str = ""

    # Media. Placeholders are {user}, {count}, {title}, {position}, {source}, and {minutes}.
    # {source} names the site, such as YouTube, and {minutes} is the wait.
    # Replies to /play leave out {user}, as above.
    # The player's own lines name who added the track, without a ping.
    queued_now: str = ""
    queued_one: str = ""
    queued_one_wait: str = ""
    queued_many: str = ""
    # queued_many_now also uses {more}, the tracks added after the one that starts.
    queued_many_now: str = ""
    queued_many_now_one: str = ""
    # A playlist with when=Next. {position} is where the rest of its tracks start.
    queued_many_next: str = ""
    # The queue's limit. Placeholders are {limit} and {left}, the tracks that did not fit.
    queue_full: str = ""
    queue_cut: str = ""
    queue_cut_one: str = ""
    queue_turns: str = ""
    # A Spotify playlist whose songs Spotify shows to nobody, such as a private one.
    playlist_unavailable: str = ""
    # The DJ role and vote skipping. Placeholders are {votes} and {needed}.
    dj_only: str = ""
    skip_voted: str = ""
    skip_already_voted: str = ""
    # A playlist's or album's name with its site, which fills {source}.
    # The placeholders are {collection} and {source}.
    collection_on: str = ""
    load_error: str = ""
    play_failed: str = ""
    stopped: str = ""
    paused: str = ""
    resumed: str = ""
    # Seek. Placeholders are {at}, the point jumped to, and {length}, the song's length.
    seek_to: str = ""
    seek_invalid: str = ""
    seek_past_end: str = ""
    seek_live: str = ""
    # /queue. Placeholders are {title}, {position}, {user}, {page}, {pages}, {count}, and {length}.
    queue_empty: str = ""
    queue_title: str = ""
    queue_now_playing: str = ""
    queue_next: str = ""
    queue_line: str = ""
    queue_footer: str = ""
    queue_footer_one: str = ""
    # Queue control. Placeholders are {title}, {position}, and {count}.
    queue_removed: str = ""
    queue_moved: str = ""
    queue_shuffled: str = ""
    queue_shuffled_one: str = ""
    queue_cleared: str = ""
    queue_cleared_one: str = ""
    queue_skipping_to: str = ""
    queue_no_position: str = ""
    queue_nothing_waiting: str = ""
    queue_restored: str = ""
    # Volume. The placeholder is {volume}, in percent.
    volume_now: str = ""
    volume_set: str = ""
    # History and repeat. The placeholder is {title}.
    previous_playing: str = ""
    previous_none: str = ""
    loop_off: str = ""
    loop_track: str = ""
    loop_queue: str = ""
    # /music lyrics. The placeholder is {title}.
    lyrics_nothing: str = ""
    lyrics_none: str = ""
    lyrics_unavailable: str = ""
    lyrics_footer: str = ""
    # The now-playing panel. Placeholders are {source}, {user}, {count}, {loop}, and {volume}.
    # An empty panel_playing posts no panel.
    panel_playing: str = ""
    panel_paused: str = ""
    panel_ended: str = ""
    panel_stopped: str = ""
    panel_details: str = ""
    panel_next: str = ""
    panel_next_none: str = ""
    panel_more: str = ""
    panel_more_one: str = ""
    panel_footer: str = ""
    panel_loop_off: str = ""
    panel_loop_track: str = ""
    panel_loop_queue: str = ""
    panel_stop: str = ""
    panel_queue: str = ""
    panel_lyrics: str = ""
    panel_grab: str = ""
    panel_not_listening: str = ""
    # The summary of a finished session.
    # Placeholders are {count}, {length}, {hours}, {minutes}, {users}, and {source}.
    # The names_ texts join names with {first}, {second}, and {last}, and session_last uses {title}.
    session_title: str = ""
    session_hours: str = ""
    session_minutes: str = ""
    session_added_by: str = ""
    session_mostly: str = ""
    session_last: str = ""
    names_two: str = ""
    names_last: str = ""
    names_others: str = ""
    names_others_one: str = ""
    panel_played: str = ""
    played_title: str = ""
    played_gone: str = ""
    # The question that the stop button asks while songs wait. The placeholder is {count}.
    stop_confirm: str = ""
    stop_confirm_one: str = ""
    stop_confirm_yes: str = ""
    stop_confirm_no: str = ""
    stop_kept: str = ""
    # The panel's line about who last changed the music, by a button or a command.
    # Placeholders are {user}, {title}, {loop}, and {volume}.
    # The action_stopped texts use {at} for where the song stopped and {count} for the songs cleared.
    action_skipped: str = ""
    action_skipto: str = ""
    action_previous: str = ""
    action_now: str = ""
    action_paused: str = ""
    action_resumed: str = ""
    action_seek: str = ""
    action_loop: str = ""
    action_shuffled: str = ""
    action_cleared: str = ""
    action_volume: str = ""
    action_stopped: str = ""
    action_stopped_cleared: str = ""
    action_stopped_cleared_one: str = ""
    # The action_left texts use {count} for the waiting songs that left with the member.
    action_left: str = ""
    action_left_one: str = ""
    # The panel's grab button. grab_heading uses {server}, and grab_length uses {length}.
    grab_heading: str = ""
    grab_length: str = ""
    grab_sent: str = ""
    grab_closed: str = ""
    grab_nothing: str = ""
    action_skipvote: str = ""
    action_skipped_vote: str = ""

    # Help. A section_<cog> field names the section of that cog.
    # A cog without a section field falls back to its own name.
    # A guide_<cog> field explains that feature, and a cog without one lists its commands.
    # help_bot_channel uses {channel}, and help_page uses {page} and {pages}.
    # help_overview names the overview in the guide's menu, and help_select is the menu's placeholder.
    # help_previous and help_next label the buttons that turn the pages.
    help_title: str = ""
    help_intro: str = ""
    help_page: str = ""
    help_overview: str = ""
    help_select: str = ""
    help_previous: str = ""
    help_next: str = ""
    help_bot_channel: str = ""
    guide_media: str = ""
    guide_voice: str = ""
    guide_moderation: str = ""
    guide_admin: str = ""
    guide_template: str = ""
    guide_info: str = ""
    section_info: str = ""
    # /info. info_channel_counts uses {text} and {voice}, info_boost_level {level} and {count}.
    # info_more uses {count}, and info_avatar_title {user}.
    info_created: str = ""
    info_owner: str = ""
    info_members: str = ""
    info_channels: str = ""
    info_channel_counts: str = ""
    info_roles: str = ""
    info_boosts: str = ""
    info_boost_level: str = ""
    info_boost_level_one: str = ""
    info_account_created: str = ""
    info_joined: str = ""
    info_boosting: str = ""
    info_more: str = ""
    info_more_one: str = ""
    info_avatar_title: str = ""
    # The placeholders of about_text are {name}, {version}, {since}, and {latency}.
    # {since} is a Discord timestamp, which each reader's app shows in their own language.
    about_text: str = ""
    # The placeholder of the counts is {count}. Each shows only where INSTALL_TO lets people install the bot.
    about_servers: str = ""
    about_user_installs: str = ""
    about_link: str = ""
    help_footer: str = ""
    # The reply to a message that only mentions the bot, and its button that opens the guide.
    mention_reply: str = ""
    mention_button: str = ""
    # The bot's status, which is the same in every server and so names no song.
    status_idle: str = ""
    status_playing: str = ""
    help_empty: str = ""
    section_admin: str = ""
    section_media: str = ""
    section_moderation: str = ""
    section_template: str = ""
    section_voice: str = ""
    # A help_cmd_<command> field explains one command in /help, such as help_cmd_music_seek.
    # A test checks that every command of every loaded cog has one.
    help_cmd_play: str = ""
    help_cmd_music_stop: str = ""
    help_cmd_music_pause: str = ""
    help_cmd_music_seek: str = ""
    help_cmd_music_volume: str = ""
    help_cmd_music_skip: str = ""
    help_cmd_music_previous: str = ""
    help_cmd_music_loop: str = ""
    help_cmd_music_lyrics: str = ""
    help_cmd_queue_show: str = ""
    help_cmd_queue_remove: str = ""
    help_cmd_queue_move: str = ""
    help_cmd_queue_shuffle: str = ""
    help_cmd_queue_clear: str = ""
    help_cmd_queue_skipto: str = ""
    help_cmd_voice_join: str = ""
    help_cmd_voice_leave: str = ""
    help_cmd_voice_stop: str = ""
    help_cmd_info_server: str = ""
    help_cmd_info_member: str = ""
    help_cmd_info_avatar: str = ""
    help_cmd_warn: str = ""
    help_cmd_warnings_list: str = ""
    help_cmd_warnings_remove: str = ""
    help_cmd_warnings_clear: str = ""
    help_cmd_kick: str = ""
    help_cmd_ban: str = ""
    help_cmd_timeout: str = ""
    help_cmd_untimeout: str = ""
    help_cmd_purge: str = ""
    help_cmd_admin_channel: str = ""
    help_cmd_admin_autorole: str = ""
    help_cmd_admin_djrole: str = ""
    help_cmd_admin_fairqueue: str = ""
    help_cmd_admin_loudness: str = ""
    help_cmd_admin_leavecleanup: str = ""
    help_cmd_admin_goodbye: str = ""
    help_cmd_admin_warnthreshold: str = ""
    help_cmd_admin_warnaction: str = ""
    help_cmd_admin_warntimeout: str = ""
    help_cmd_admin_status: str = ""
    help_cmd_admin_automod_add: str = ""
    help_cmd_admin_automod_remove: str = ""
    help_cmd_admin_automod_list: str = ""
    help_cmd_admin_automod_preset: str = ""
    help_cmd_admin_automod_alert: str = ""
    help_cmd_admin_automod_escalation: str = ""
    help_cmd_example_hello: str = ""

    # Admin. Placeholders are {channel}, {role}, {count}, {action}, {autorole}, and {threshold}.
    # admin_timeout_set uses {minutes}.
    # admin_status also uses {dj}, {fair}, {loudness}, {leavers}, {goodbye}, {timeout}, {escalation}, {alert}, {keywords}, and {presets}.
    # status_on and status_off fill {fair}, {loudness}, {leavers}, and {goodbye}.
    admin_channel_set: str = ""
    admin_channel_cleared: str = ""
    admin_autorole_set: str = ""
    admin_autorole_cleared: str = ""
    admin_dj_set: str = ""
    admin_dj_cleared: str = ""
    admin_fair_on: str = ""
    admin_fair_off: str = ""
    admin_loudness_on: str = ""
    admin_loudness_off: str = ""
    admin_leavers_on: str = ""
    admin_leavers_off: str = ""
    admin_goodbye_on: str = ""
    admin_goodbye_no_channel: str = ""
    admin_goodbye_off: str = ""
    admin_threshold_set: str = ""
    admin_action_set: str = ""
    admin_timeout_set: str = ""
    admin_timeout_set_one: str = ""
    admin_status: str = ""
    status_any_channel: str = ""
    status_none: str = ""
    status_on: str = ""
    status_off: str = ""
    status_unavailable: str = ""
    action_kick: str = ""
    action_ban: str = ""
    action_timeout: str = ""

    # AutoMod. Placeholders are {keywords}, {length}, {limit}, {count}, {preset}, and {channel}.
    # automod_warned uses {user}, {count}, and {threshold}.
    automod_keywords_invalid: str = ""
    automod_keywords_limit: str = ""
    automod_keywords_saved: str = ""
    automod_keywords_saved_one: str = ""
    automod_keywords_none: str = ""
    automod_keywords_header: str = ""
    automod_preset_on: str = ""
    automod_preset_off: str = ""
    automod_alert_set: str = ""
    automod_alert_cleared: str = ""
    automod_escalation_warn: str = ""
    automod_escalation_none: str = ""
    automod_no_permission: str = ""
    automod_failed: str = ""
    automod_warned: str = ""
    escalation_warn: str = ""
    escalation_none: str = ""
    preset_profanity: str = ""
    preset_sexual_content: str = ""
    preset_slurs: str = ""

    # Moderation. The placeholders are {user}, {count}, {threshold}, {minutes}, and {error}.
    # Warning lists also use {id}, {reason}, and {date}.
    warn_issued: str = ""
    warn_threshold_kick: str = ""
    warn_threshold_ban: str = ""
    warn_threshold_timeout: str = ""
    warn_threshold_timeout_one: str = ""
    warnings_list_header: str = ""
    warnings_list_entry: str = ""
    warnings_no_reason: str = ""
    warnings_none: str = ""
    warnings_cleared: str = ""
    warnings_cleared_one: str = ""
    warning_removed: str = ""
    warning_not_found: str = ""
    kick_success: str = ""
    kick_failed: str = ""
    ban_success: str = ""
    ban_failed: str = ""
    timeout_failed: str = ""
    # /timeout and /untimeout use {user}, {until}, and {error}. /purge uses {count} and {error}.
    timeout_success: str = ""
    untimeout_success: str = ""
    untimeout_none: str = ""
    untimeout_failed: str = ""
    purge_done: str = ""
    purge_done_one: str = ""
    purge_none: str = ""
    purge_failed: str = ""
    # The right-click Warn and Report. warn_modal_title uses {user}.
    warn_modal_title: str = ""
    warn_modal_reason: str = ""
    report_no_channel: str = ""
    report_sent: str = ""
    report_failed: str = ""
    report_title: str = ""
    report_no_text: str = ""
    report_author: str = ""
    report_channel: str = ""
    report_by: str = ""
    report_files: str = ""
    mod_target_self: str = ""
    mod_target_protected: str = ""
    mod_target_higher: str = ""
    mod_bot_too_low: str = ""

    # Events. The placeholder is {member}.
    member_join_welcome: str = ""
    member_leave_goodbye: str = ""


CORE_TEXT: dict[str, dict[str, str]] = {
    "en": {
        "bot_channel_only": "This command can only be used in the bot channel.",
        "command_failed": "Something went wrong. Try again later.",
        "cooldown": "Slow down a little. Try again in {seconds} s.",
        "command_unavailable": "This command is no longer available. Discord removes it from the menu shortly.",
        "command_not_allowed": "You can't use this command here.",
        "example_hello": "Hello! This command comes from the template cog, the starting point for new features.",
        "not_in_voice": "You are not in a voice channel.",
        "bot_not_in_voice": "I am not in a voice channel.",
        "already_same_channel": "I am already in your voice channel.",
        "joined_voice": "Joined `{channel}`.",
        "moved_voice": "Moved to `{channel}`.",
        "left_voice": "Left `{channel}`.",
        "skipped": "Skipped.",
        "nothing_playing": "Nothing is playing.",
        "queued_now": "Playing **{title}** from {source}.",
        "queued_one": "Added **{title}** from {source} to the queue at #{position}.",
        "queued_one_wait": "Added **{title}** from {source} to the queue at #{position}. It plays in about {minutes} min.",
        "queued_many": "Added {count} songs from {source} to the queue, starting at #{position}.",
        "queued_many_now": "Playing **{title}** from {source}, and added {more} more songs to the queue.",
        "queued_many_now_one": "Playing **{title}** from {source}, and added 1 more song to the queue.",
        "queued_many_next": "Added {count} songs from {source}. **{title}** plays next, and the rest start at #{position}.",
        "queue_full": "The queue is full, because it holds at most {limit} songs. /queue clear or /queue remove makes room.",
        "queue_cut": "{left} songs were left out, because the queue holds at most {limit} songs.",
        "queue_cut_one": "One song was left out, because the queue holds at most {limit} songs.",
        "queue_turns": "The queue takes turns between the members who add songs, so it plays songs from each in turn.",
        "playlist_unavailable": "Spotify does not show this playlist's songs, so it may be private. Public playlists, albums, and single songs work.",
        "dj_only": "Only members with the DJ role can do that while others listen.",
        "skip_voted": "Your vote to skip counts: {votes} of {needed} needed.",
        "skip_already_voted": "You already voted to skip this song: {votes} of {needed} needed.",
        "collection_on": "{collection} on {source}",
        "load_error": "Could not load the audio. Try again.",
        "play_failed": "Could not play **{title}**, added by {user}. Moving on to the next song...",
        "stopped": "Stopped and cleared the queue.",
        "paused": "Paused.",
        "resumed": "Resumed.",
        "seek_to": "Jumping to {at}...",
        "seek_invalid": "Give a point such as 1:30, or 90 for 90 seconds.",
        "seek_past_end": "The song is only {length} long.",
        "seek_live": "A live stream has no points to jump to.",
        "queue_empty": "Nothing is playing, and the queue is empty.",
        "queue_title": "Queue",
        "queue_now_playing": "**Now playing:** {title}",
        "queue_next": "**Up next:**",
        "queue_line": "`{position}.` {title} · {user}",
        "queue_footer": "Page {page} of {pages} · {count} songs · {length}",
        "queue_footer_one": "Page {page} of {pages} · 1 song · {length}",
        "queue_removed": "Removed **{title}** from the queue.",
        "queue_moved": "Moved **{title}** to #{position}.",
        "queue_shuffled": "Shuffled {count} songs.",
        "queue_shuffled_one": "Shuffled 1 song.",
        "queue_cleared": "Removed {count} songs from the queue. The current song keeps playing.",
        "queue_cleared_one": "Removed 1 song from the queue. The current song keeps playing.",
        "queue_skipping_to": "Skipping to **{title}**...",
        "queue_no_position": "There is no song at #{position}. /queue show shows the numbers.",
        "queue_nothing_waiting": "No songs are waiting in the queue.",
        "queue_restored": "I restarted, so the music picks up where it stopped...",
        "volume_now": "The volume is {volume}%.",
        "volume_set": "Volume set to {volume}%.",
        "previous_playing": "Going back to **{title}**...",
        "previous_none": "There is no earlier song to go back to.",
        "loop_off": "Repeat is off.",
        "loop_track": "Repeating the current song.",
        "loop_queue": "Repeating the whole queue.",
        "lyrics_nothing": "Nothing is playing. Name a song to look up.",
        "lyrics_none": "No lyrics were found for **{title}**.",
        "lyrics_unavailable": "The lyrics service could not be reached. Try again later.",
        "lyrics_footer": "Lyrics from LRCLIB",
        "status_idle": "/help shows what I can do",
        "status_playing": "🎵 Playing music",
        "panel_playing": "Now playing",
        "panel_paused": "Paused",
        "panel_ended": "Finished playing",
        "panel_stopped": "Stopped",
        "panel_details": "From {source}, added by {user}",
        "panel_next": "Up next",
        "panel_next_none": "Nothing yet. /play adds more.",
        "panel_more": "…and {count} more",
        "panel_more_one": "…and 1 more",
        "panel_footer": "Repeat: {loop} · Volume: {volume}%",
        "panel_loop_off": "off",
        "panel_loop_track": "this song",
        "panel_loop_queue": "the whole queue",
        "panel_stop": "Stop",
        "panel_queue": "Queue",
        "panel_lyrics": "Lyrics",
        "panel_grab": "Send to me",
        "panel_not_listening": "Join the bot's voice channel to control the music.",
        "session_title": "{count} songs · {length}",
        "session_hours": "{hours} h {minutes} min",
        "session_minutes": "{minutes} min",
        "session_added_by": "Added by {users}",
        "session_mostly": "Mostly from {source}",
        "session_last": "**Last song:** {title}",
        "names_two": "{first} and {second}",
        "names_last": ", and {last}",
        "names_others": "{count} others",
        "names_others_one": "1 other",
        "panel_played": "Played songs",
        "played_title": "Played songs",
        "played_gone": "This list is no longer kept. The bot keeps the songs of the last 20 sessions.",
        "stop_confirm": "This stops the music and removes the {count} waiting songs.",
        "stop_confirm_one": "This stops the music and removes the waiting song.",
        "stop_confirm_yes": "Stop and clear",
        "stop_confirm_no": "Cancel",
        "stop_kept": "The music goes on, and the queue stays as it was.",
        "action_skipped": "⏭️ {user} skipped **{title}**",
        "action_skipto": "⏭️ {user} skipped ahead in the queue",
        "action_previous": "⏮️ {user} went back a song",
        "action_now": "▶️ {user} interrupted **{title}**, which plays next",
        "action_paused": "⏸️ {user} paused",
        "action_resumed": "▶️ {user} resumed",
        "action_seek": "⏩ {user} jumped to {at}",
        "action_loop": "🔁 {user} set repeat to {loop}",
        "action_shuffled": "🔀 {user} shuffled the queue",
        "action_cleared": "🧹 {user} cleared the queue",
        "action_volume": "🔊 {user} set the volume to {volume}%",
        "action_stopped": "⏹️ {user} stopped the music at {at}",
        "action_stopped_cleared": "⏹️ {user} stopped the music at {at} and cleared {count} waiting songs",
        "action_stopped_cleared_one": "⏹️ {user} stopped the music at {at} and cleared 1 waiting song",
        "action_left": "🧹 {user} left voice, so their {count} waiting songs were removed",
        "action_left_one": "🧹 {user} left voice, so their waiting song was removed",
        "grab_heading": "Played in {server}",
        "grab_length": "Length: {length}",
        "grab_sent": "Sent the song to your direct messages.",
        "grab_closed": "Your direct messages are closed, so here is the song.",
        "grab_nothing": "Nothing is playing right now.",
        "action_skipvote": "🗳️ {user} voted to skip: {votes} of {needed} votes",
        "action_skipped_vote": "⏭️ The listeners voted to skip **{title}**",
        "help_title": "How to use the bot",
        "help_footer": "/about shows the bot's version, how long it has been online, and its response time.",
        "mention_reply": "Here is what I can do. The guide opens only for you.",
        "mention_button": "Show the guide",
        "help_intro": "Each feature has its own page, where every command is explained with its options. Pick a feature from the menu, or turn the pages with the buttons below it.",
        "help_bot_channel": "In this server, the music and voice commands work only in {channel}.",
        "guide_media": "The bot plays music from YouTube, SoundCloud, and Spotify in your voice channel. Each song shows on a panel whose buttons shuffle, go back, pause, skip, repeat, and stop, show the queue and the lyrics, and send the song to you. When the server has a DJ role, some controls belong to DJs while others listen, and skips go by vote.",
        "guide_voice": "The bot joins your voice channel when a feature needs it. It leaves on its own when everyone else has left, or when nothing has played for 10 minutes.",
        "guide_moderation": "Warnings, timeouts, kicks, bans, and cleaning up messages. Each command needs the Discord permission that it acts with. Right-click a member and choose Apps, then Warn, to warn them quickly. Anyone can right-click a message and choose Apps, then Report to moderators, which sends it to the AutoMod alert channel.",
        "guide_admin": "The bot's settings for this server, for members who can manage the server. `/admin status` shows every setting at once.",
        "guide_template": "An example feature, which shows how a command of a new feature works.",
        "guide_info": "Facts about this server and its members. Only you see the answers.",
        "section_info": "Info",
        "info_created": "Created",
        "info_owner": "Owner",
        "info_members": "Members",
        "info_channels": "Channels",
        "info_channel_counts": "{text} text, {voice} voice",
        "info_roles": "Roles",
        "info_boosts": "Boosts",
        "info_boost_level": "Level {level}, {count} boosts",
        "info_boost_level_one": "Level {level}, 1 boost",
        "info_account_created": "Account created",
        "info_joined": "Joined the server",
        "info_boosting": "Boosting since",
        "info_more": "and {count} more",
        "info_more_one": "and 1 more",
        "info_avatar_title": "Avatar of {user}",
        "about_text": "**{name}** {version}\nOnline since {since}\nResponse time: {latency} ms",
        "about_servers": "Servers: {count}",
        "about_user_installs": "Users: {count}",
        "about_link": "Source code: <{url}>",
        "help_empty": "No commands are available to you here.",
        "section_admin": "Admin",
        "section_media": "Media",
        "section_moderation": "Moderation",
        "section_template": "Template",
        "section_voice": "Voice",
        "help_page": "Page {page} of {pages}",
        "help_overview": "Overview",
        "help_select": "Jump to a feature",
        "help_previous": "Previous page",
        "help_next": "Next page",
        "help_cmd_play": "Join a voice channel first. Paste a link to a song, a playlist, or an album, or type words to search for, and Discord suggests matches while you type. Spotify songs, albums, and public playlists work, and a Spotify playlist or album adds at most its first 100 songs. A song goes to the end of the queue unless `when` says Next or Now. Now interrupts the playing song, which needs the DJ role while others listen, when the server has one. When the queue takes turns, each member's songs play in rotation with the others'.\nExample: `/play query:never gonna give you up when:Next`",
        "help_cmd_music_stop": "Stops the music and clears the whole queue. When the server has a DJ role, only DJs can do this while others listen.",
        "help_cmd_music_pause": "Pauses the playing song, and the same command resumes it. The panel's pause button does the same.",
        "help_cmd_music_seek": "Jumps to a point in the playing song. Write the point as seconds, as minutes and seconds, or as hours, minutes, and seconds. You can change your own songs, and others' songs when you control the music. A live stream cannot jump.\nExample: `/music seek position:1:30`",
        "help_cmd_music_volume": "Without `percent`, shows the volume. With it, sets the volume of this server's music, which stays for the songs after this one. A server starts at 50%. When the server has a DJ role, only DJs can do this while others listen.\nExample: `/music volume percent:30`",
        "help_cmd_music_skip": "Skips the playing song at once when you added it, when you control the music, or when at most two members listen. Otherwise your skip is a vote, and the song is skipped once half of the listeners have voted. Votes are only needed when the server has a DJ role.",
        "help_cmd_music_previous": "Plays the song before the current one again. It goes back up to 20 songs, one at a time. The panel's back button does the same.",
        "help_cmd_music_loop": "Off plays the queue once. This song repeats the playing song until you change the mode. The whole queue repeats every song of the queue in turn. The panel's repeat button steps through the same modes. When the server has a DJ role, only DJs can do this while others listen.",
        "help_cmd_music_lyrics": "Shows the lyrics of the playing song, only to you. Name another song to look up its lyrics instead, with its artist for the best match. The lyrics come from LRCLIB, and very long lyrics are cut. The panel's 🎤 button shows the same.\nExample: `/music lyrics song:Rick Astley Never Gonna Give You Up`",
        "help_cmd_queue_show": "Shows the playing song and the waiting songs, ten per page, only to you. Its numbers are the positions that the other /queue commands take. The panel's queue button shows the same.",
        "help_cmd_queue_remove": "Removes the song at a position of `/queue show` from the queue. You can change your own songs, and others' songs when you control the music.\nExample: `/queue remove position:3`",
        "help_cmd_queue_move": "Moves the song at `position` to the place `to`, and the songs between them shift by one. You can change your own songs, and others' songs when you control the music.\nExample: `/queue move position:5 to:1` plays song 5 next.",
        "help_cmd_queue_shuffle": "Shuffles the waiting songs into a random order, while the playing song plays on. When the server has a DJ role, only DJs can do this while others listen.",
        "help_cmd_queue_clear": "Removes every waiting song, while the playing song plays to its end. When the server has a DJ role, only DJs can do this while others listen.",
        "help_cmd_queue_skipto": "Skips straight to the song at a position of `/queue show`, and the songs before it leave the queue. When the server has a DJ role, only DJs can do this while others listen.\nExample: `/queue skipto position:4`",
        "help_cmd_voice_join": "Brings the bot to the voice channel you are in, or moves it there from another channel. The features that play sound join on their own, so you rarely need this.",
        "help_cmd_voice_leave": "Sends the bot out of its voice channel and stops what plays. The bot also leaves on its own when everyone else has left, or when nothing has played for 10 minutes.",
        "help_cmd_voice_stop": "Stops the sound that plays now, such as a clip, speech, or a song. When music plays, the next song of the queue starts, and the skip goes by vote as with `/music skip`.",
        "help_cmd_info_server": "Shows when this server was created, its owner, how many members, channels, and roles it has, and its boost level. Only you see the answer.",
        "help_cmd_info_member": "Shows when a member created their account and joined this server, since when they boost it, and their roles from the highest down. Leave `member` empty to see yourself. Only you see the answer.",
        "help_cmd_info_avatar": "Shows a member's avatar in full size, or their server avatar when they have one. Leave `member` empty to see your own. Only you see the answer.",
        "help_cmd_warn": "Gives a member a warning with an optional reason, which `/warnings list` shows. When their warnings reach the server's limit, the bot kicks, bans, or times them out, as `/admin warnaction` sets. Until an admin changes them, the limit is 3 warnings and the action is a kick. You cannot act on yourself, the server owner, the bot, or a member whose highest role is as high as yours. Needs the Kick, Approve, and Reject Members permission.\nExample: `/warn member:@Name reason:Spam in the general channel`",
        "help_cmd_warnings_list": "Lists a member's warnings in this server, with their numbers, reasons, and dates. `/warnings remove` takes those numbers. Needs the Kick, Approve, and Reject Members permission.",
        "help_cmd_warnings_remove": "Removes one warning by the number that `/warnings list` shows, so the member's count drops by one. Needs the Kick, Approve, and Reject Members permission.\nExample: `/warnings remove warning_id:12`",
        "help_cmd_warnings_clear": "Removes every warning that a member has in this server, so their count starts over. Needs the Kick, Approve, and Reject Members permission.",
        "help_cmd_kick": "Removes a member from this server. They can join again with an invite. The reason shows in the server's audit log. You cannot act on yourself, the server owner, the bot, or a member whose highest role is as high as yours. Needs the Kick, Approve, and Reject Members permission.",
        "help_cmd_ban": "Bans a member, so they cannot join again until the ban is lifted in the server settings. Discord also deletes their messages of the last day. The reason shows in the server's audit log. You cannot act on yourself, the server owner, the bot, or a member whose highest role is as high as yours. Needs the Ban Members permission.",
        "help_cmd_timeout": "Times a member out for the chosen length, so they cannot write, react, or speak in voice until it ends. `/untimeout` lifts it early. The reason shows in the server's audit log. You cannot act on yourself, the server owner, the bot, or a member whose highest role is as high as yours. Needs the Timeout Members permission.\nExample: `/timeout member:@Name length:10 minutes`",
        "help_cmd_untimeout": "Lifts a member's timeout at once, so they can write and speak again. Needs the Timeout Members permission.",
        "help_cmd_purge": "Deletes up to `count` of the newest messages in this channel. With `member`, it deletes only that member's messages among the last 500. Discord deletes messages in bulk only while they are younger than 14 days, so older ones stay. Needs the Manage Messages permission.\nExample: `/purge count:20`",
        "help_cmd_admin_channel": "Limits the bot's sound commands, such as music and voice, to one channel, where the bot also welcomes new members. Leave `channel` empty to allow every channel again, which also turns the welcome off.\nExample: `/admin channel channel:#music`",
        "help_cmd_admin_autorole": "Gives a role to every member who joins this server. Leave `role` empty to give none. The bot's own role must be above the role it gives.",
        "help_cmd_admin_djrole": "Picks the DJ role. While others listen, only DJs and members who can manage the server can stop the music, shuffle or clear the queue, repeat, change the volume, skip without a vote, and change others' songs. A member alone with the bot controls everything. Leave `role` empty to let everyone control the music.",
        "help_cmd_admin_fairqueue": "When on, the queue takes turns between the members who add songs, so one member's playlist cannot keep the others waiting. When off, songs play in the order they were added.",
        "help_cmd_admin_loudness": "When on, every song plays at about the same loudness, so a quiet song and a loud one sound alike. When off, each song plays at its own loudness.",
        "help_cmd_admin_leavecleanup": "When on, the waiting songs of a member who leaves the voice channel leave the queue after two minutes, unless they come back before that.",
        "help_cmd_admin_goodbye": "When on, the bot says goodbye in the bot channel when a member leaves this server. It needs the channel that `/admin channel` sets.",
        "help_cmd_admin_warnthreshold": "Sets how many warnings a member can get before the warning action happens to them. The default is 3.\nExample: `/admin warnthreshold count:5`",
        "help_cmd_admin_warnaction": "Sets what happens to a member who reaches the warning limit: a kick, a ban, or a timeout. The default is a kick. A timeout lasts as long as `/admin warntimeout` sets.",
        "help_cmd_admin_warntimeout": "Sets in minutes how long the timeout of the warning action lasts. The default is 60 minutes, and the longest is 28 days.\nExample: `/admin warntimeout minutes:1440` for one day",
        "help_cmd_admin_status": "Shows every setting of the bot in this server, including the AutoMod filters that the bot manages. Only you see it.",
        "help_cmd_admin_automod_add": "Adds words or phrases to the bot's own AutoMod rule, which blocks every message that contains one. Separate them with commas. A * at the start or end of a keyword matches the rest of a word, as in spam*. Case does not matter. The rule holds up to 1000 keywords of at most 60 characters each.\nExample: `/admin automod add keywords:spam*, free nitro`",
        "help_cmd_admin_automod_remove": "Removes keywords from the bot's AutoMod rule. Write them as `/admin automod list` shows them, separated by commas.\nExample: `/admin automod remove keywords:spam*`",
        "help_cmd_admin_automod_list": "Lists every keyword of the bot's AutoMod rule, only to you.",
        "help_cmd_admin_automod_preset": "Turns one of Discord's own word lists on or off, for profanity, sexual content, or slurs. AutoMod then blocks the messages that use those words.\nExample: `/admin automod preset category:Slurs enabled:True`",
        "help_cmd_admin_automod_alert": "Picks the channel where AutoMod posts the messages it blocked, and where members' reports and the warnings that AutoMod gives go. Leave `channel` empty to turn the alerts off.",
        "help_cmd_admin_automod_escalation": "Add a warning gives a warning to a member whose message AutoMod blocks, at most once in 10 seconds, so the warning limit applies to them as well. Nothing more only blocks the message.",
        "help_cmd_example_hello": "Says hello, only to you. It shows how a command of a new feature looks, and a new feature starts as a copy of cogs/template.py.",
        "admin_channel_set": "Bot channel set to {channel}.",
        "admin_channel_cleared": "Bot channel restriction removed.",
        "admin_autorole_set": "Auto-role set to {role}.",
        "admin_autorole_cleared": "Auto-role cleared.",
        "admin_dj_set": "DJ role set to {role}. While others listen, only it, admins, and a lone listener control the music, and other skips go by vote.",
        "admin_dj_cleared": "DJ role cleared. Everyone controls the music again.",
        "admin_fair_on": "The music queue now takes turns between the members who add songs. The songs that wait already keep their order.",
        "admin_fair_off": "The music queue plays songs in the order they were added again.",
        "admin_loudness_on": "Songs now play at an even loudness, so the next song is about as loud as the last one.",
        "admin_loudness_off": "Songs play at their own loudness again.",
        "admin_leavers_on": "When a member leaves voice, their waiting songs leave the queue after two minutes, unless they come back.",
        "admin_leavers_off": "Members' waiting songs stay in the queue when they leave voice.",
        "admin_goodbye_on": "The bot now says goodbye in {channel} when a member leaves.",
        "admin_goodbye_no_channel": "Goodbyes are on, but they need a bot channel. Set one with `/admin channel`.",
        "admin_goodbye_off": "The bot no longer says goodbye when a member leaves.",
        "admin_threshold_set": "Warning limit set to {count}.",
        "admin_action_set": "Warning action set to **{action}**.",
        "admin_timeout_set": "Timeout length set to {minutes} minutes.",
        "admin_timeout_set_one": "Timeout length set to 1 minute.",
        "admin_status": (
            "**Bot settings**\nChannel: {channel}\nAuto-role: {autorole}\nDJ role: {dj}\n"
            "Fair queue: {fair}\nEven loudness: {loudness}\nLeaver cleanup: {leavers}\n"
            "Goodbye message: {goodbye}\n"
            "Warning limit: {threshold}\nWarning action: {action}\n"
            "Timeout length: {timeout} min\nAutoMod escalation: {escalation}\n"
            "AutoMod alerts: {alert}\nAutoMod keywords: {keywords}\n"
            "AutoMod presets: {presets}"
        ),
        "status_any_channel": "any channel",
        "status_none": "none",
        "status_on": "on",
        "status_off": "off",
        "status_unavailable": "unavailable",
        "action_kick": "kick",
        "action_ban": "ban",
        "action_timeout": "timeout",
        "automod_keywords_invalid": (
            "Give keywords separated by commas, each at most {length} characters long. "
            "Too long: {keywords}"
        ),
        "automod_keywords_limit": "The keyword filter can hold at most {limit} keywords.",
        "automod_keywords_saved": "The keyword filter now has {count} keywords.",
        "automod_keywords_saved_one": "The keyword filter now has 1 keyword.",
        "automod_keywords_none": "The keyword filter is empty.",
        "automod_keywords_header": "**Keyword filter** ({count} in total)",
        "automod_preset_on": "The {preset} filter is now on.",
        "automod_preset_off": "The {preset} filter is now off.",
        "automod_alert_set": "AutoMod alerts now go to {channel}.",
        "automod_alert_cleared": "AutoMod alerts are off.",
        "automod_escalation_warn": "Every message that AutoMod blocks now counts as a warning.",
        "automod_escalation_none": "Messages that AutoMod blocks no longer count as warnings.",
        "automod_no_permission": "I need the Manage Server permission to manage AutoMod rules.",
        "automod_failed": "Discord refused the AutoMod change. Reason: {error}",
        "automod_warned": (
            "🛡️ AutoMod blocked a message from **{user}**, "
            "who now has {count}/{threshold} warnings."
        ),
        "escalation_warn": "a warning",
        "escalation_none": "nothing more",
        "preset_profanity": "profanity",
        "preset_sexual_content": "sexual content",
        "preset_slurs": "slurs",
        "warn_issued": "⚠️ **{user}** was warned ({count}/{threshold}).",
        "warn_threshold_kick": "🚨 The warning limit was reached, so **{user}** will be kicked.",
        "warn_threshold_ban": "🚨 The warning limit was reached, so **{user}** will be banned.",
        "warn_threshold_timeout": (
            "🚨 The warning limit was reached, so **{user}** will be timed out "
            "for {minutes} minutes."
        ),
        "warn_threshold_timeout_one": "🚨 The warning limit was reached, so **{user}** will be timed out for 1 minute.",
        "warnings_list_header": "**Warnings for {user}** ({count} in total)",
        "warnings_list_entry": "`#{id}` {reason} _({date})_",
        "warnings_no_reason": "No reason given.",
        "warnings_none": "**{user}** has no warnings.",
        "warnings_cleared": "Cleared {count} warnings from **{user}**.",
        "warnings_cleared_one": "Cleared 1 warning from **{user}**.",
        "warning_removed": "Warning `#{id}` was removed.",
        "warning_not_found": "Warning `#{id}` was not found in this server.",
        "kick_success": "**{user}** was kicked.",
        "kick_failed": "Could not kick **{user}**. Reason: {error}",
        "ban_success": "**{user}** was banned.",
        "ban_failed": "Could not ban **{user}**. Reason: {error}",
        "timeout_failed": "Could not time out **{user}**. Reason: {error}",
        "timeout_success": "**{user}** is timed out until {until}.",
        "untimeout_success": "The timeout of **{user}** was lifted.",
        "untimeout_none": "**{user}** has no timeout.",
        "untimeout_failed": "Could not lift the timeout of **{user}**. Reason: {error}",
        "purge_done": "Deleted {count} messages.",
        "purge_done_one": "Deleted 1 message.",
        "purge_none": "No messages to delete were found among the messages of the last 14 days.",
        "purge_failed": "Could not delete the messages. Reason: {error}",
        "warn_modal_title": "Warn {user}",
        "warn_modal_reason": "Reason (optional)",
        "report_no_channel": "This server has no moderator channel for reports. An admin can set one with /admin automod alert.",
        "report_sent": "Thanks. The moderators got your report.",
        "report_failed": "The report did not reach the moderators. Try again later.",
        "report_title": "Reported message",
        "report_no_text": "(no text)",
        "report_author": "Author",
        "report_channel": "Channel",
        "report_by": "Reported by",
        "report_files": "Files",
        "mod_target_self": "You cannot moderate yourself.",
        "mod_target_protected": "**{user}** cannot be moderated.",
        "mod_target_higher": "**{user}** has a role equal to or higher than yours.",
        "mod_bot_too_low": "My highest role must be above the highest role of **{user}**.",
        "member_join_welcome": "Welcome, {member}! 👋",
        "member_leave_goodbye": "**{member}** left the server. 👋",
    },
    "fi": {
        "bot_channel_only": "Tätä komentoa voi käyttää vain bottikanavalla.",
        "command_failed": "Jokin meni pieleen. Yritä myöhemmin uudelleen.",
        "cooldown": "Hidasta vähän. Voit yrittää uudelleen {seconds} sekunnin päästä.",
        "command_unavailable": "Tämä komento ei ole enää käytössä. Discord poistaa sen valikosta pian.",
        "command_not_allowed": "Et voi käyttää tätä komentoa täällä.",
        "example_hello": "Hei! Tämä komento tulee mallipohjan esimerkkiosasta, josta uudet ominaisuudet alkavat.",
        "not_in_voice": "Et ole äänikanavalla.",
        "bot_not_in_voice": "En ole äänikanavalla.",
        "already_same_channel": "Olen jo samalla äänikanavalla.",
        "joined_voice": "Liityin kanavalle `{channel}`.",
        "moved_voice": "Siirryin kanavalle `{channel}`.",
        "left_voice": "Poistuin kanavalta `{channel}`.",
        "skipped": "Kappale ohitettiin.",
        "nothing_playing": "Nyt ei soi mitään.",
        "queued_now": "Soitetaan **{title}** ({source}).",
        "queued_one": "**{title}** ({source}) lisättiin jonoon sijalle {position}.",
        "queued_one_wait": "**{title}** ({source}) lisättiin jonoon sijalle {position}. Se soi noin {minutes} minuutin päästä.",
        "queued_many": "Jonoon lisättiin {count} kappaletta ({source}) sijalta {position} alkaen.",
        "queued_many_now": "Soitetaan **{title}** ({source}), ja jonoon lisättiin {more} muuta kappaletta.",
        "queued_many_now_one": "Soitetaan **{title}** ({source}), ja jonoon lisättiin yksi muu kappale.",
        "queued_many_next": "Jonoon lisättiin {count} kappaletta ({source}). **{title}** soi seuraavaksi, ja loput alkavat sijalta {position}.",
        "queue_full": "Jono on täynnä, koska siihen mahtuu enintään {limit} kappaletta. /queue clear tai /queue remove tekee tilaa.",
        "queue_cut": "{left} kappaletta jäi pois, koska jonoon mahtuu enintään {limit} kappaletta.",
        "queue_cut_one": "Yksi kappale jäi pois, koska jonoon mahtuu enintään {limit} kappaletta.",
        "queue_turns": "Jono vuorottelee kappaleita lisäävien jäsenten kesken, joten kappaleesi soi omalla vuorollaan.",
        "playlist_unavailable": "Spotify ei näytä tämän soittolistan kappaleita, joten se voi olla yksityinen. Julkiset soittolistat, albumit ja yksittäiset kappaleet toimivat.",
        "dj_only": "Vain DJ:t voivat tehdä tämän, kun muitakin on kuuntelemassa.",
        "skip_voted": "Äänestit ohittamisen puolesta. Ääniä on {votes}/{needed}.",
        "skip_already_voted": "Olet jo äänestänyt tämän kappaleen ohittamista. Ääniä on {votes}/{needed}.",
        "collection_on": "{collection} – {source}",
        "load_error": "Äänen lataaminen epäonnistui. Yritä uudelleen.",
        "play_failed": "Kappaletta **{title}** (lisännyt {user}) ei voitu soittaa. Siirrytään seuraavaan...",
        "stopped": "Musiikki pysäytettiin ja jono tyhjennettiin.",
        "paused": "Musiikki tauolla.",
        "resumed": "Soitto jatkuu.",
        "seek_to": "Siirrytään kohtaan {at}...",
        "seek_invalid": "Anna kohta muodossa 1:30 tai sekunteina, kuten 90.",
        "seek_past_end": "Kappale on vain {length} pitkä.",
        "seek_live": "Suorassa lähetyksessä ei voi siirtyä toiseen kohtaan.",
        "queue_empty": "Nyt ei soi mitään, ja jono on tyhjä.",
        "queue_title": "Jono",
        "queue_now_playing": "**Nyt soi:** {title}",
        "queue_next": "**Seuraavaksi:**",
        "queue_line": "`{position}.` {title} · {user}",
        "queue_footer": "Sivu {page}/{pages} · {count} kappaletta · {length}",
        "queue_footer_one": "Sivu {page}/{pages} · 1 kappale · {length}",
        "queue_removed": "**{title}** poistettiin jonosta.",
        "queue_moved": "**{title}** siirrettiin sijalle {position}.",
        "queue_shuffled": "Jonon {count} kappaletta sekoitettiin.",
        "queue_shuffled_one": "Jonon ainoa kappale sekoitettiin.",
        "queue_cleared": "Jonosta poistettiin {count} kappaletta. Nykyinen kappale soi loppuun.",
        "queue_cleared_one": "Jonosta poistettiin yksi kappale. Nykyinen kappale soi loppuun.",
        "queue_skipping_to": "Hypätään kappaleeseen **{title}**...",
        "queue_no_position": "Sijalla {position} ei ole kappaletta. /queue show näyttää numerot.",
        "queue_nothing_waiting": "Jonossa ei odota kappaleita.",
        "queue_restored": "Käynnistyin uudelleen, joten musiikki jatkuu siitä, mihin se jäi...",
        "volume_now": "Äänenvoimakkuus on {volume} %.",
        "volume_set": "Äänenvoimakkuus on nyt {volume} %.",
        "previous_playing": "Palataan kappaleeseen **{title}**...",
        "previous_none": "Aiempaa kappaletta ei ole.",
        "loop_off": "Toisto on pois päältä.",
        "loop_track": "Toistetaan nykyistä kappaletta.",
        "loop_queue": "Toistetaan koko jonoa.",
        "lyrics_nothing": "Nyt ei soi mitään. Kerro haettava kappale.",
        "lyrics_none": "Kappaleelle **{title}** ei löytynyt sanoja.",
        "lyrics_unavailable": "Sanoituspalveluun ei saatu yhteyttä. Yritä myöhemmin uudelleen.",
        "lyrics_footer": "Sanat: LRCLIB",
        "status_idle": "/help näyttää, mitä osaan",
        "status_playing": "🎵 Soittaa musiikkia",
        "panel_playing": "Nyt soi",
        "panel_paused": "Tauolla",
        "panel_ended": "Soitto päättyi",
        "panel_stopped": "Soitto pysäytetty",
        "panel_details": "Lähde: {source}, lisännyt {user}",
        "panel_next": "Seuraavaksi",
        "panel_next_none": "Ei vielä mitään. /play lisää kappaleita.",
        "panel_more": "…ja {count} muuta",
        "panel_more_one": "…ja 1 muu",
        "panel_footer": "Toisto: {loop} · Äänenvoimakkuus: {volume} %",
        "panel_loop_off": "pois",
        "panel_loop_track": "tämä kappale",
        "panel_loop_queue": "koko jono",
        "panel_stop": "Pysäytä",
        "panel_queue": "Jono",
        "panel_lyrics": "Sanat",
        "panel_grab": "Lähetä minulle",
        "panel_not_listening": "Liity botin äänikanavalle, niin voit ohjata musiikkia.",
        "session_title": "{count} kappaletta · {length}",
        "session_hours": "{hours} h {minutes} min",
        "session_minutes": "{minutes} min",
        "session_added_by": "Lisänneet {users}",
        "session_mostly": "Enimmäkseen: {source}",
        "session_last": "**Viimeinen kappale:** {title}",
        "names_two": "{first} ja {second}",
        "names_last": " ja {last}",
        "names_others": "{count} muuta",
        "names_others_one": "1 muu",
        "panel_played": "Soitetut kappaleet",
        "played_title": "Soitetut kappaleet",
        "played_gone": "Tätä listaa ei enää säilytetä. Botti muistaa 20 viimeisimmän soittokerran kappaleet.",
        "stop_confirm": "Tämä pysäyttää musiikin ja poistaa {count} jonossa odottavaa kappaletta.",
        "stop_confirm_one": "Tämä pysäyttää musiikin ja poistaa jonossa odottavan kappaleen.",
        "stop_confirm_yes": "Pysäytä ja tyhjennä",
        "stop_confirm_no": "Peruuta",
        "stop_kept": "Musiikki jatkuu, ja jono pysyy ennallaan.",
        "action_skipped": "⏭️ {user} ohitti kappaleen **{title}**",
        "action_skipto": "⏭️ {user} hyppäsi jonossa eteenpäin",
        "action_previous": "⏮️ {user} palasi edelliseen kappaleeseen",
        "action_now": "▶️ {user} keskeytti kappaleen **{title}**, joka soi seuraavaksi",
        "action_paused": "⏸️ {user} tauotti soiton",
        "action_resumed": "▶️ {user} jatkoi soittoa",
        "action_seek": "⏩ {user} siirtyi kohtaan {at}",
        "action_loop": "🔁 {user} asetti toiston: {loop}",
        "action_shuffled": "🔀 {user} sekoitti jonon",
        "action_cleared": "🧹 {user} tyhjensi jonon",
        "action_volume": "🔊 {user} asetti äänenvoimakkuudeksi {volume} %",
        "action_stopped": "⏹️ {user} pysäytti musiikin kohdassa {at}",
        "action_stopped_cleared": "⏹️ {user} pysäytti musiikin kohdassa {at} ja poisti jonosta {count} kappaletta",
        "action_stopped_cleared_one": "⏹️ {user} pysäytti musiikin kohdassa {at} ja poisti jonosta yhden kappaleen",
        "action_left": "🧹 {user} poistui äänikanavalta, joten hänen {count} odottavaa kappalettaan poistettiin",
        "action_left_one": "🧹 {user} poistui äänikanavalta, joten hänen odottava kappaleensa poistettiin",
        "grab_heading": "Soi palvelimella {server}",
        "grab_length": "Kesto: {length}",
        "grab_sent": "Kappale lähetettiin yksityisviesteihisi.",
        "grab_closed": "Yksityisviestisi ovat kiinni, joten tässä kappale.",
        "grab_nothing": "Juuri nyt ei soi mitään.",
        "action_skipvote": "🗳️ {user} äänesti ohittamisen puolesta: {votes}/{needed} ääntä",
        "action_skipped_vote": "⏭️ Kuuntelijat äänestivät kappaleen **{title}** ohitetuksi",
        "help_title": "Botin käyttöohje",
        "help_footer": "/about näyttää botin version, kuinka kauan se on ollut päällä ja sen vasteajan.",
        "mention_reply": "Tässä, mitä osaan. Ohje aukeaa vain sinulle.",
        "mention_button": "Näytä ohje",
        "help_intro": "Jokaisella ominaisuudella on oma sivunsa, jolla jokainen komento vaihtoehtoineen on selitetty. Valitse ominaisuus valikosta tai selaa sivuja sen alla olevilla painikkeilla.",
        "help_bot_channel": "Tällä palvelimella musiikki- ja äänikomennot toimivat vain kanavalla {channel}.",
        "guide_media": "Botti soittaa musiikkia YouTubesta, SoundCloudista ja Spotifysta äänikanavallasi. Jokainen kappale näkyy paneelissa, jonka painikkeilla voi sekoittaa, palata, tauottaa, ohittaa, toistaa ja pysäyttää, näyttää jonon ja sanat sekä lähettää kappaleen itselleen. Jos palvelimella on DJ-rooli, osa säätimistä kuuluu DJ:lle muiden kuunnellessa, ja ohitukset äänestetään.",
        "guide_voice": "Botti liittyy äänikanavallesi, kun jokin ominaisuus tarvitsee sitä. Se poistuu itse, kun muut ovat lähteneet tai mitään ei ole soinut 10 minuuttiin.",
        "guide_moderation": "Varoitukset, jäähyt, erottamiset, porttikiellot ja viestien siivous. Jokainen komento vaatii sen Discord-oikeuden, jolla se toimii. Napsauta jäsentä hiiren oikealla ja valitse Sovellukset ja Varoita, niin varoitat nopeasti. Kuka tahansa voi napsauttaa viestiä hiiren oikealla ja valita Sovellukset ja Ilmoita moderaattoreille, jolloin viesti menee AutoMod-hälytyskanavalle.",
        "guide_admin": "Botin asetukset tällä palvelimella jäsenille, jotka voivat hallita palvelinta. `/admin status` näyttää kaikki asetukset kerralla.",
        "guide_template": "Esimerkkiominaisuus, joka näyttää, miten uuden ominaisuuden komento toimii.",
        "guide_info": "Tietoja tästä palvelimesta ja sen jäsenistä. Vastaukset näet vain sinä.",
        "section_info": "Tiedot",
        "info_created": "Luotu",
        "info_owner": "Omistaja",
        "info_members": "Jäseniä",
        "info_channels": "Kanavia",
        "info_channel_counts": "{text} tekstikanavaa, {voice} äänikanavaa",
        "info_roles": "Roolit",
        "info_boosts": "Tehostukset",
        "info_boost_level": "Taso {level}, {count} tehostusta",
        "info_boost_level_one": "Taso {level}, 1 tehostus",
        "info_account_created": "Tili luotu",
        "info_joined": "Liittyi palvelimelle",
        "info_boosting": "Tehostanut alkaen",
        "info_more": "ja {count} muuta",
        "info_more_one": "ja 1 muu",
        "info_avatar_title": "Käyttäjän {user} profiilikuva",
        "about_text": "**{name}** {version}\nPäällä {since} alkaen\nVasteaika: {latency} ms",
        "about_servers": "Palvelimia: {count}",
        "about_user_installs": "Käyttäjiä: {count}",
        "about_link": "Lähdekoodi: <{url}>",
        "help_empty": "Sinulla ei ole täällä käytettävissä komentoja.",
        "section_admin": "Ylläpito",
        "section_media": "Media",
        "section_moderation": "Moderointi",
        "section_template": "Malli",
        "section_voice": "Ääni",
        "help_page": "Sivu {page}/{pages}",
        "help_overview": "Yleiskatsaus",
        "help_select": "Siirry ominaisuuteen",
        "help_previous": "Edellinen sivu",
        "help_next": "Seuraava sivu",
        "help_cmd_play": "Liity ensin äänikanavalle. Liitä kappaleen, soittolistan tai albumin linkki tai kirjoita hakusanoja, niin Discord ehdottaa osumia kirjoittaessasi. Spotifyn kappaleet, albumit ja julkiset soittolistat toimivat, ja Spotify-soittolistasta tai -albumista lisätään enintään sen 100 ensimmäistä kappaletta. Kappale menee jonon loppuun, ellei `when`-kohdassa ole Seuraavaksi tai Heti. Heti keskeyttää soivan kappaleen, ja muiden kuunnellessa se vaatii DJ-roolin, jos palvelimella on sellainen. Kun jono vuorottelee, kunkin jäsenen kappaleet soivat vuorotellen muiden kanssa.\nEsimerkki: `/play query:never gonna give you up when:Seuraavaksi`",
        "help_cmd_music_stop": "Pysäyttää musiikin ja tyhjentää koko jonon. Jos palvelimella on DJ-rooli, vain DJ:t voivat tehdä tämän muiden kuunnellessa.",
        "help_cmd_music_pause": "Tauottaa soivan kappaleen, ja sama komento jatkaa soittoa. Paneelin taukopainike tekee saman.",
        "help_cmd_music_seek": "Hyppää kohtaan soivassa kappaleessa. Kirjoita kohta sekunteina, minuutteina ja sekunteina tai tunteina, minuutteina ja sekunteina. Voit muuttaa omia kappaleitasi ja muiden kappaleita, jos ohjaat musiikkia. Suorassa lähetyksessä ei voi hypätä.\nEsimerkki: `/music seek position:1:30`",
        "help_cmd_music_volume": "Ilman `percent`-kohtaa näyttää äänenvoimakkuuden. Sen kanssa asettaa palvelimen musiikin äänenvoimakkuuden, joka pysyy myös seuraavissa kappaleissa. Palvelimen äänenvoimakkuus on aluksi 50 %. Jos palvelimella on DJ-rooli, vain DJ:t voivat tehdä tämän muiden kuunnellessa.\nEsimerkki: `/music volume percent:30`",
        "help_cmd_music_skip": "Ohittaa soivan kappaleen heti, jos lisäsit sen itse, ohjaat musiikkia tai kuuntelijoita on enintään kaksi. Muuten ohituksesi on ääni, ja kappale ohitetaan, kun puolet kuuntelijoista on äänestänyt. Ääniä tarvitaan vain, jos palvelimella on DJ-rooli.",
        "help_cmd_music_previous": "Soittaa uudelleen nykyistä edeltäneen kappaleen. Taaksepäin pääsee 20 kappaletta, yksi kerrallaan. Paneelin paluupainike tekee saman.",
        "help_cmd_music_loop": "Tilassa Pois jono soi kerran. Tilassa Tämä kappale soiva kappale toistuu, kunnes vaihdat tilaa. Tilassa Koko jono jonon kappaleet soivat yhä uudelleen vuorotellen. Paneelin toistopainike käy läpi samat tilat. Jos palvelimella on DJ-rooli, vain DJ:t voivat tehdä tämän muiden kuunnellessa.",
        "help_cmd_music_lyrics": "Näyttää soivan kappaleen sanat vain sinulle. Kirjoita toisen kappaleen nimi, niin näet sen sanat. Esittäjän nimi auttaa löytämään oikeat sanat. Sanat tulevat LRCLIB-palvelusta, ja hyvin pitkät sanat katkaistaan. Paneelin 🎤-painike näyttää saman.\nEsimerkki: `/music lyrics song:Rick Astley Never Gonna Give You Up`",
        "help_cmd_queue_show": "Näyttää soivan kappaleen ja jonossa odottavat kappaleet, kymmenen sivulla, vain sinulle. Sen numerot ovat sijat, joita muut /queue-komennot käyttävät. Paneelin jonopainike näyttää saman.",
        "help_cmd_queue_remove": "Poistaa jonosta kappaleen, joka on `/queue show` -listassa annetulla sijalla. Voit muuttaa omia kappaleitasi ja muiden kappaleita, jos ohjaat musiikkia.\nEsimerkki: `/queue remove position:3`",
        "help_cmd_queue_move": "Siirtää sijalla `position` olevan kappaleen sijalle `to`, ja niiden välissä olevat kappaleet siirtyvät yhdellä. Voit muuttaa omia kappaleitasi ja muiden kappaleita, jos ohjaat musiikkia.\nEsimerkki: `/queue move position:5 to:1` soittaa kappaleen 5 seuraavaksi.",
        "help_cmd_queue_shuffle": "Sekoittaa odottavat kappaleet satunnaiseen järjestykseen, ja soiva kappale soi edelleen. Jos palvelimella on DJ-rooli, vain DJ:t voivat tehdä tämän muiden kuunnellessa.",
        "help_cmd_queue_clear": "Poistaa kaikki odottavat kappaleet, ja soiva kappale soi loppuun. Jos palvelimella on DJ-rooli, vain DJ:t voivat tehdä tämän muiden kuunnellessa.",
        "help_cmd_queue_skipto": "Hyppää suoraan `/queue show` -listan sijalla olevaan kappaleeseen, ja sitä edeltävät kappaleet poistuvat jonosta. Jos palvelimella on DJ-rooli, vain DJ:t voivat tehdä tämän muiden kuunnellessa.\nEsimerkki: `/queue skipto position:4`",
        "help_cmd_voice_join": "Tuo botin äänikanavalle, jolla olet, tai siirtää sen sinne toiselta kanavalta. Ääntä soittavat ominaisuudet liittyvät itse, joten tätä tarvitaan harvoin.",
        "help_cmd_voice_leave": "Lähettää botin pois äänikanavalta ja pysäyttää sen, mikä soi. Botti poistuu myös itse, kun muut ovat lähteneet tai mitään ei ole soinut 10 minuuttiin.",
        "help_cmd_voice_stop": "Pysäyttää nyt soivan äänen, kuten leikkeen, puheen tai kappaleen. Kun musiikki soi, jonon seuraava kappale alkaa, ja ohitus äänestetään samoin kuin komennolla `/music skip`.",
        "help_cmd_info_server": "Näyttää, milloin tämä palvelin luotiin, sen omistajan, jäsenten, kanavien ja roolien määrän sekä tehostustason. Vastauksen näet vain sinä.",
        "help_cmd_info_member": "Näyttää, milloin jäsen loi tilinsä ja liittyi tälle palvelimelle, mistä lähtien hän on tehostanut sitä ja hänen roolinsa korkeimmasta alkaen. Jätä `member` tyhjäksi, niin näet omat tietosi. Vastauksen näet vain sinä.",
        "help_cmd_info_avatar": "Näyttää jäsenen profiilikuvan täysikokoisena tai hänen palvelinkohtaisen profiilikuvansa, jos hänellä on sellainen. Jätä `member` tyhjäksi, niin näet omasi. Vastauksen näet vain sinä.",
        "help_cmd_warn": "Antaa jäsenelle varoituksen, jolle voi antaa syyn, ja `/warnings list` näyttää sen. Kun jäsenen varoitukset täyttävät palvelimen rajan, botti erottaa jäsenen, antaa porttikiellon tai asettaa jäsenen jäähylle sen mukaan, mitä `/admin warnaction` asettaa. Kunnes ylläpitäjä muuttaa niitä, raja on 3 varoitusta ja seuraus on erottaminen. Et voi kohdistaa tätä itseesi, palvelimen omistajaan, bottiin tai jäseneen, jonka korkein rooli on yhtä korkea kuin sinun. Vaatii oikeuden ”Jäsenien erottaminen ja jäsenhakemusten hyväksyntä ja hylkäys”.\nEsimerkki: `/warn member:@Nimi reason:Roskapostia yleisellä kanavalla`",
        "help_cmd_warnings_list": "Näyttää jäsenen varoitukset tällä palvelimella numeroineen, syineen ja päivämäärineen. `/warnings remove` käyttää näitä numeroita. Vaatii oikeuden ”Jäsenien erottaminen ja jäsenhakemusten hyväksyntä ja hylkäys”.",
        "help_cmd_warnings_remove": "Poistaa yhden varoituksen `/warnings list` -listan numeron perusteella, joten jäsenen varoitusten määrä laskee yhdellä. Vaatii oikeuden ”Jäsenien erottaminen ja jäsenhakemusten hyväksyntä ja hylkäys”.\nEsimerkki: `/warnings remove warning_id:12`",
        "help_cmd_warnings_clear": "Poistaa kaikki jäsenen varoitukset tällä palvelimella, joten laskenta alkaa alusta. Vaatii oikeuden ”Jäsenien erottaminen ja jäsenhakemusten hyväksyntä ja hylkäys”.",
        "help_cmd_kick": "Erottaa jäsenen tältä palvelimelta. Hän voi liittyä uudelleen kutsulla. Syy näkyy palvelimen tarkastuslokissa. Et voi kohdistaa tätä itseesi, palvelimen omistajaan, bottiin tai jäseneen, jonka korkein rooli on yhtä korkea kuin sinun. Vaatii oikeuden ”Jäsenien erottaminen ja jäsenhakemusten hyväksyntä ja hylkäys”.",
        "help_cmd_ban": "Antaa jäsenelle porttikiellon, joten hän ei voi liittyä uudelleen, ennen kuin kielto poistetaan palvelimen asetuksista. Discord poistaa myös hänen viimeisen vuorokauden viestinsä. Syy näkyy palvelimen tarkastuslokissa. Et voi kohdistaa tätä itseesi, palvelimen omistajaan, bottiin tai jäseneen, jonka korkein rooli on yhtä korkea kuin sinun. Vaatii oikeuden ”Anna porttikieltoja jäsenille”.",
        "help_cmd_timeout": "Asettaa jäsenen jäähylle valitun ajan ajaksi, joten hän ei voi kirjoittaa, reagoida eikä puhua äänikanavalla ennen jäähyn päättymistä. `/untimeout` lopettaa sen aikaisemmin. Syy näkyy palvelimen tarkastuslokissa. Et voi kohdistaa tätä itseesi, palvelimen omistajaan, bottiin tai jäseneen, jonka korkein rooli on yhtä korkea kuin sinun. Vaatii oikeuden ”Aseta jäseniä jäähylle”.\nEsimerkki: `/timeout member:@Nimi length:10 minuuttia`",
        "help_cmd_untimeout": "Lopettaa jäsenen jäähyn heti, joten hän voi taas kirjoittaa ja puhua. Vaatii oikeuden ”Aseta jäseniä jäähylle”.",
        "help_cmd_purge": "Poistaa tältä kanavalta enintään `count` uusinta viestiä. Kun `member` on annettu, se poistaa vain kyseisen jäsenen viestejä viimeisimpien 500 joukosta. Discord poistaa viestejä kerralla vain, kun ne ovat alle 14 päivää vanhoja, joten vanhemmat jäävät. Vaatii oikeuden ”Hallinnoi viestejä”.\nEsimerkki: `/purge count:20`",
        "help_cmd_admin_channel": "Rajaa botin äänikomennot, kuten musiikin ja äänikanavan komennot, yhdelle kanavalle, jolla botti myös toivottaa uudet jäsenet tervetulleiksi. Jätä `channel` tyhjäksi, niin kaikki kanavat sallitaan taas ja tervetulotoivotus loppuu.\nEsimerkki: `/admin channel channel:#musiikki`",
        "help_cmd_admin_autorole": "Antaa roolin jokaiselle tälle palvelimelle liittyvälle jäsenelle. Jätä `role` tyhjäksi, niin rooleja ei anneta. Botin oman roolin on oltava annettavan roolin yläpuolella.",
        "help_cmd_admin_djrole": "Valitsee DJ-roolin. Muiden kuunnellessa vain DJ:t ja palvelinta hallitsevat jäsenet voivat pysäyttää musiikin, sekoittaa tai tyhjentää jonon, toistaa, muuttaa äänenvoimakkuutta, ohittaa ilman äänestystä ja muuttaa muiden kappaleita. Yksin botin kanssa oleva jäsen ohjaa kaikkea. Jätä `role` tyhjäksi, niin kaikki voivat ohjata musiikkia.",
        "help_cmd_admin_fairqueue": "Kun asetus on käytössä, jono vuorottelee kappaleita lisäävien jäsenten kesken, joten yhden jäsenen soittolista ei pidä muita odottamassa. Kun se on pois käytöstä, kappaleet soivat lisäysjärjestyksessä.",
        "help_cmd_admin_loudness": "Kun asetus on käytössä, jokainen kappale soi suunnilleen yhtä kovaa, joten hiljainen ja kova kappale kuulostavat samalta. Kun se on pois käytöstä, jokainen kappale soi omalla voimakkuudellaan.",
        "help_cmd_admin_leavecleanup": "Kun asetus on käytössä, äänikanavalta lähtevän jäsenen odottavat kappaleet poistuvat jonosta kahden minuutin päästä, ellei hän palaa sitä ennen.",
        "help_cmd_admin_goodbye": "Kun asetus on käytössä, botti hyvästelee bottikanavalla jäsenen, joka lähtee palvelimelta. Se tarvitsee kanavan, jonka `/admin channel` asettaa.",
        "help_cmd_admin_warnthreshold": "Asettaa, montako varoitusta jäsen voi saada, ennen kuin varoitusten seuraus koskee häntä. Oletus on 3.\nEsimerkki: `/admin warnthreshold count:5`",
        "help_cmd_admin_warnaction": "Asettaa, mitä varoitusrajan täyttävälle jäsenelle tapahtuu: erottaminen, porttikielto tai jäähy. Oletus on erottaminen. Jäähy kestää sen ajan, jonka `/admin warntimeout` asettaa.",
        "help_cmd_admin_warntimeout": "Asettaa minuutteina, kuinka kauan varoitusten seurauksena annettu jäähy kestää. Oletus on 60 minuuttia, ja pisin aika on 28 päivää.\nEsimerkki: `/admin warntimeout minutes:1440` vuorokaudeksi",
        "help_cmd_admin_status": "Näyttää kaikki botin asetukset tällä palvelimella, myös botin hallitsemat AutoMod-suodattimet. Näet ne vain sinä.",
        "help_cmd_admin_automod_add": "Lisää sanoja tai fraaseja botin omaan AutoMod-sääntöön, joka estää jokaisen viestin, jossa jokin niistä on. Erota ne pilkuilla. Avainsanan alussa tai lopussa oleva * vastaa sanan loppuosaa, kuten spam*. Kirjainkoolla ei ole väliä. Sääntöön mahtuu 1000 avainsanaa, joista jokainen on enintään 60 merkkiä.\nEsimerkki: `/admin automod add keywords:spam*, free nitro`",
        "help_cmd_admin_automod_remove": "Poistaa avainsanoja botin AutoMod-säännöstä. Kirjoita ne niin kuin `/admin automod list` ne näyttää, pilkuilla erotettuina.\nEsimerkki: `/admin automod remove keywords:spam*`",
        "help_cmd_admin_automod_list": "Näyttää vain sinulle kaikki botin AutoMod-säännön avainsanat.",
        "help_cmd_admin_automod_preset": "Ottaa käyttöön tai poistaa käytöstä Discordin oman sanalistan kiroilulle, seksuaaliselle sisällölle tai herjauksille. AutoMod estää sen jälkeen viestit, joissa niitä sanoja on.\nEsimerkki: `/admin automod preset category:Herjaukset enabled:True`",
        "help_cmd_admin_automod_alert": "Valitsee kanavan, jolle AutoMod lähettää estämänsä viestit ja jolle jäsenten ilmoitukset ja AutoModin antamat varoitukset menevät. Jätä `channel` tyhjäksi, niin hälytykset loppuvat.",
        "help_cmd_admin_automod_escalation": "Tilassa Lisää varoitus jäsen saa varoituksen, kun AutoMod estää hänen viestinsä, enintään kerran 10 sekunnissa, joten varoitusraja koskee häntäkin. Tilassa Ei muuta AutoMod vain estää viestin.",
        "help_cmd_example_hello": "Tervehtii vain sinua. Se näyttää, miltä uuden ominaisuuden komento näyttää, ja uusi ominaisuus alkaa kopiona tiedostosta cogs/template.py.",
        "admin_channel_set": "Bottikanavaksi asetettiin {channel}.",
        "admin_channel_cleared": "Bottikanavan rajoitus poistettiin.",
        "admin_autorole_set": "Automaattiseksi rooliksi asetettiin {role}.",
        "admin_dj_set": "DJ-rooliksi asetettiin {role}. Kun muitakin kuuntelee, musiikkia ohjaavat vain tämän roolin jäsenet ja ylläpitäjät, ja muiden ohitukset äänestetään. Yksin kuunteleva ohjaa aina itse.",
        "admin_dj_cleared": "DJ-rooli poistettiin. Kaikki ohjaavat musiikkia taas.",
        "admin_fair_on": "Musiikkijono vuorottelee nyt kappaleita lisäävien jäsenten kesken. Jo odottavat kappaleet pysyvät järjestyksessään.",
        "admin_fair_off": "Musiikkijono soittaa kappaleet taas lisäysjärjestyksessä.",
        "admin_loudness_on": "Kappaleet soivat nyt tasaisella äänenvoimakkuudella, joten seuraava kappale soi suunnilleen yhtä kovaa kuin edellinen.",
        "admin_loudness_off": "Kappaleet soivat taas omalla äänenvoimakkuudellaan.",
        "admin_leavers_on": "Kun jäsen poistuu äänikanavalta, hänen odottavat kappaleensa poistuvat jonosta kahden minuutin kuluttua, ellei hän palaa.",
        "admin_leavers_off": "Jäsenten odottavat kappaleet pysyvät jonossa, vaikka he poistuvat äänikanavalta.",
        "admin_goodbye_on": "Botti hyvästelee nyt lähtevät jäsenet kanavalla {channel}.",
        "admin_goodbye_no_channel": "Hyvästit ovat päällä, mutta ne tarvitsevat bottikanavan. Aseta se komennolla `/admin channel`.",
        "admin_goodbye_off": "Botti ei enää hyvästele lähteviä jäseniä.",
        "admin_autorole_cleared": "Automaattinen rooli poistettiin.",
        "admin_threshold_set": "Varoitusrajaksi asetettiin {count}.",
        "admin_action_set": "Varoitusrajan seuraukseksi asetettiin **{action}**.",
        "admin_timeout_set": "Jäähyn pituudeksi asetettiin {minutes} minuuttia.",
        "admin_timeout_set_one": "Jäähyn pituudeksi asetettiin 1 minuutti.",
        "admin_status": (
            "**Botin asetukset**\nKanava: {channel}\nAutomaattinen rooli: {autorole}\nDJ-rooli: {dj}\n"
            "Vuorotteleva jono: {fair}\nTasainen äänenvoimakkuus: {loudness}\n"
            "Lähtijän kappaleiden poisto: {leavers}\nHyvästit: {goodbye}\n"
            "Varoitusraja: {threshold}\nVaroitusrajan seuraus: {action}\n"
            "Jäähyn pituus: {timeout} min\nAutoMod-seuraus: {escalation}\n"
            "AutoMod-hälytykset: {alert}\nAutoMod-avainsanat: {keywords}\n"
            "AutoMod-esiasetukset: {presets}"
        ),
        "status_any_channel": "mikä tahansa kanava",
        "status_none": "ei asetettu",
        "status_on": "päällä",
        "status_off": "pois",
        "status_unavailable": "ei saatavilla",
        "action_kick": "erottaminen",
        "action_ban": "porttikielto",
        "action_timeout": "jäähy",
        "automod_keywords_invalid": (
            "Anna avainsanat pilkuilla eroteltuina. "
            "Kukin saa olla enintään {length} merkkiä pitkä. Liian pitkät: {keywords}"
        ),
        "automod_keywords_limit": "Avainsanasuodattimessa voi olla enintään {limit} avainsanaa.",
        "automod_keywords_saved": "Avainsanoja on nyt {count}.",
        "automod_keywords_saved_one": "Suodattimessa on nyt yksi avainsana.",
        "automod_keywords_none": "Avainsanasuodatin on tyhjä.",
        "automod_keywords_header": "**Avainsanasuodatin** (yhteensä {count})",
        "automod_preset_on": "Suodatus luokalle {preset} on nyt käytössä.",
        "automod_preset_off": "Suodatus luokalle {preset} on nyt pois käytöstä.",
        "automod_alert_set": "AutoMod-hälytykset ohjataan nyt kanavalle {channel}.",
        "automod_alert_cleared": "AutoMod-hälytykset on poistettu käytöstä.",
        "automod_escalation_warn": "Jokainen AutoModin estämä viesti lasketaan nyt varoitukseksi.",
        "automod_escalation_none": "AutoModin estämiä viestejä ei enää lasketa varoituksiksi.",
        "automod_no_permission": (
            "Tarvitsen oikeuden ”Hallinnoi palvelinta”, jotta voin hallita AutoMod-sääntöjä."
        ),
        "automod_failed": "Discord hylkäsi AutoMod-muutoksen. Syy: {error}",
        "automod_warned": (
            "🛡️ AutoMod esti käyttäjän **{user}** viestin. "
            "Hänellä on nyt {count}/{threshold} varoitusta."
        ),
        "escalation_warn": "varoitus",
        "escalation_none": "ei muuta",
        "preset_profanity": "kiroilu",
        "preset_sexual_content": "seksuaalinen sisältö",
        "preset_slurs": "herjaukset",
        "warn_issued": "⚠️ **{user}** sai varoituksen ({count}/{threshold}).",
        "warn_threshold_kick": "🚨 Varoitusraja täyttyi, joten **{user}** erotetaan palvelimelta.",
        "warn_threshold_ban": "🚨 Varoitusraja täyttyi, joten **{user}** saa porttikiellon.",
        "warn_threshold_timeout": (
            "🚨 Varoitusraja täyttyi, joten **{user}** asetetaan {minutes} minuutin jäähylle."
        ),
        "warn_threshold_timeout_one": "🚨 Varoitusraja täyttyi, joten **{user}** asetetaan minuutin jäähylle.",
        "warnings_list_header": "**Käyttäjän {user} varoitukset** (yhteensä {count})",
        "warnings_list_entry": "`#{id}` {reason} _({date})_",
        "warnings_no_reason": "Syytä ei annettu.",
        "warnings_none": "Käyttäjällä **{user}** ei ole varoituksia.",
        "warnings_cleared": "Käyttäjältä **{user}** poistettiin {count} varoitusta.",
        "warnings_cleared_one": "Käyttäjältä **{user}** poistettiin yksi varoitus.",
        "warning_removed": "Varoitus `#{id}` poistettiin.",
        "warning_not_found": "Varoitusta `#{id}` ei löytynyt tältä palvelimelta.",
        "kick_success": "**{user}** erotettiin palvelimelta.",
        "kick_failed": "Käyttäjän **{user}** erottaminen epäonnistui. Syy: {error}",
        "ban_success": "**{user}** sai porttikiellon.",
        "ban_failed": "Porttikiellon antaminen käyttäjälle **{user}** epäonnistui. Syy: {error}",
        "timeout_failed": "Käyttäjän **{user}** asettaminen jäähylle epäonnistui. Syy: {error}",
        "timeout_success": "**{user}** asetettiin jäähylle, joka päättyy {until}.",
        "untimeout_success": "Käyttäjän **{user}** jäähy poistettiin.",
        "untimeout_none": "Käyttäjä **{user}** ei ole jäähyllä.",
        "untimeout_failed": "Käyttäjän **{user}** jäähyn poistaminen epäonnistui. Syy: {error}",
        "purge_done": "Poistettiin {count} viestiä.",
        "purge_done_one": "Poistettiin yksi viesti.",
        "purge_none": "Poistettavia viestejä ei löytynyt viimeisen 14 päivän viesteistä.",
        "purge_failed": "Viestien poistaminen epäonnistui. Syy: {error}",
        "warn_modal_title": "Varoita: {user}",
        "warn_modal_reason": "Syy (valinnainen)",
        "report_no_channel": "Tällä palvelimella ei ole moderaattorikanavaa ilmoituksille. Ylläpitäjä voi asettaa sen komennolla /admin automod alert.",
        "report_sent": "Kiitos. Moderaattorit saivat ilmoituksesi.",
        "report_failed": "Ilmoitus ei päässyt moderaattoreille. Yritä myöhemmin uudelleen.",
        "report_title": "Ilmoitettu viesti",
        "report_no_text": "(ei tekstiä)",
        "report_author": "Kirjoittaja",
        "report_channel": "Kanava",
        "report_by": "Ilmoittaja",
        "report_files": "Tiedostot",
        "mod_target_self": "Et voi moderoida itseäsi.",
        "mod_target_protected": "Käyttäjää **{user}** ei voi moderoida.",
        "mod_target_higher": (
            "Käyttäjällä **{user}** on yhtä korkea tai korkeampi rooli kuin sinulla."
        ),
        "mod_bot_too_low": (
            "Korkeimman roolini täytyy olla käyttäjän **{user}** korkeinta roolia ylempänä."
        ),
        "member_join_welcome": "Tervetuloa, {member}! 👋",
        "member_leave_goodbye": "**{member}** lähti palvelimelta. 👋",
    },
}

# Translations of the core commands' descriptions, option descriptions, and choice names.
# Keys are the English texts exactly as the cogs define them.
# Command and option names are never translated.
CORE_COMMAND_TEXT: dict[str, dict[str, str]] = {
    "fi": {
        "Configure the bot for this server.": "Määritä botin asetukset tälle palvelimelle.",
        "Set or clear the channel for music, voice commands, and welcomes.": "Aseta tai poista kanava musiikille, äänikomennoille ja tervetulotoivotuksille.",
        "The channel to allow. Leave it empty to allow every channel.": "Sallittu kanava. Jätä tyhjäksi, niin kaikki kanavat sallitaan.",
        "Set or clear the DJ role, which controls the music while others listen.": "Aseta tai poista DJ-rooli, joka ohjaa musiikkia muiden kuunnellessa.",
        "The DJ role. Leave it empty to let everyone control the music.": "DJ-rooli. Jätä tyhjäksi, niin kaikki ohjaavat musiikkia.",
        "Turn on or off taking turns between members in the music queue.": "Ota käyttöön tai pois käytöstä musiikkijonon vuorottelu jäsenten kesken.",
        "Whether the queue takes turns between the members who add songs.": "Vuorotteleeko jono kappaleita lisäävien jäsenten kesken.",
        "Turn on or off a goodbye in the bot channel when a member leaves.": "Ota käyttöön tai pois käytöstä hyvästit bottikanavalla, kun jäsen lähtee.",
        "Whether the bot says goodbye when a member leaves.": "Hyvästeleekö botti lähtevät jäsenet.",
        "Turn on or off evening out the loudness between songs.": "Ota käyttöön tai pois käytöstä kappaleiden äänenvoimakkuuden tasaus.",
        "Whether songs play at an even loudness.": "Soivatko kappaleet tasaisella äänenvoimakkuudella.",
        "Turn on or off dropping the waiting songs of members who leave voice.": "Ota käyttöön tai pois käytöstä äänikanavalta lähtevien jäsenten kappaleiden poisto.",
        "Whether a leaver's waiting songs leave the queue after two minutes.": "Poistuvatko lähtijän odottavat kappaleet jonosta kahden minuutin kuluttua.",
        "Set or clear the role that new members get automatically.": "Aseta tai poista rooli, jonka uudet jäsenet saavat automaattisesti.",
        "The role to give. Leave it empty to give no role.": "Annettava rooli. Jätä tyhjäksi, jos roolia ei anneta.",
        "Set how many warnings trigger the warning action.": "Aseta, montako varoitusta johtaa seuraukseen.",
        "How many warnings trigger the action, from 1 to 20.": "Montako varoitusta johtaa seuraukseen, 1–20.",
        "Set what happens when a member reaches the warning limit.": "Aseta, mitä tapahtuu, kun jäsen saavuttaa varoitusrajan.",
        "What happens at the warning limit.": "Mitä varoitusrajalla tapahtuu.",
        "Kick": "Erottaminen",
        "Ban": "Porttikielto",
        "Timeout": "Jäähy",
        "Set how long the timeout warning action lasts.": "Aseta, kuinka kauan varoitusrajan jäähy kestää.",
        "How long the timeout lasts, from 1 minute to 28 days (40320 minutes).": "Jäähyn pituus 1 minuutista 28 päivään (40320 minuuttia).",
        "Manage the Discord AutoMod rules that this bot owns.": "Hallitse botin omistamia Discordin AutoMod-sääntöjä.",
        "Add keywords to the bot's AutoMod keyword filter.": "Lisää avainsanoja botin AutoMod-avainsanasuodattimeen.",
        "Words or phrases separated by commas. Use * as a wildcard, as in spam*.": "Sanat tai fraasit pilkuilla eroteltuina. Käytä *-merkkiä jokerina, kuten spam*.",
        "Remove keywords from the bot's AutoMod keyword filter.": "Poista avainsanoja botin AutoMod-avainsanasuodattimesta.",
        "The keywords to remove, separated by commas.": "Poistettavat avainsanat pilkuilla eroteltuina.",
        "List the keywords in the bot's AutoMod keyword filter.": "Näytä botin AutoMod-avainsanasuodattimen avainsanat.",
        "Turn one of Discord's preset word filters on or off.": "Ota Discordin valmis sanasuodatin käyttöön tai pois käytöstä.",
        "The kind of language that Discord's own word list filters.": "Kielenkäytön laji, jota Discordin oma sanalista suodattaa.",
        "Whether to filter this category.": "Suodatetaanko tämä luokka.",
        "Profanity": "Kiroilu",
        "Sexual content": "Seksuaalinen sisältö",
        "Slurs": "Herjaukset",
        "Set or clear the channel for AutoMod alerts and warning reports.": "Aseta tai poista AutoMod-hälytysten ja varoitusilmoitusten kanava.",
        "The channel for alerts. Leave it empty to turn alerts off.": "Hälytysten kanava. Jätä tyhjäksi, niin hälytykset poistetaan käytöstä.",
        "Choose whether messages that AutoMod blocks count as warnings.": "Valitse, lasketaanko AutoModin estämät viestit varoituksiksi.",
        "What happens to a member whose message AutoMod blocks.": "Mitä tapahtuu jäsenelle, jonka viestin AutoMod estää.",
        "Nothing more": "Ei muuta",
        "Add a warning": "Lisää varoitus",
        "Show this server's bot settings.": "Näytä tämän palvelimen botin asetukset.",
        "Show a guide to the bot's features and the commands you can use here.": "Näytä opas botin ominaisuuksiin ja komentoihin, joita voit käyttää täällä.",
        "Show the bot's version, how long it has been online, and its response time.": "Näytä botin versio, käynnissäoloaika ja vasteaika.",
        "When it plays. Leave it out to add it to the end of the queue.": "Milloin se soi. Jätä pois, niin se lisätään jonon loppuun.",
        "Next": "Seuraavaksi",
        "Now": "Heti",
        "Play a link or search result, or add it to the queue.": "Soita linkki tai hakutulos, tai lisää se jonoon.",
        "A YouTube, SoundCloud, or Spotify link, or words to search for.": "YouTube-, SoundCloud- tai Spotify-linkki tai hakusanat.",
        "Where a search looks. A link plays from its own site.": "Mistä haku etsii. Linkki soi omalta sivustoltaan.",
        # Brand names stay as they are in every language.
        "YouTube": "YouTube",
        "SoundCloud": "SoundCloud",
        "Remove a song from the queue.": "Poista kappale jonosta.",
        "The song's number in /queue show.": "Kappaleen numero /queue show -listassa.",
        "Move a song to another place in the queue.": "Siirrä kappale toiseen kohtaan jonossa.",
        "The song's new number.": "Kappaleen uusi numero.",
        "Shuffle the songs waiting in the queue.": "Sekoita jonossa odottavat kappaleet.",
        "Remove every waiting song. The current song keeps playing.": "Poista kaikki odottavat kappaleet. Nykyinen kappale soi loppuun.",
        "Skip to a song in the queue, dropping the songs before it.": "Hyppää jonon kappaleeseen ja ohita sitä edeltävät.",
        "Show or change the music volume, from 0 to 100 percent.": "Näytä tai muuta musiikin äänenvoimakkuutta (0–100 %).",
        "The new volume. Leave it out to see the current one.": "Uusi äänenvoimakkuus. Jätä pois, niin näet nykyisen.",
        "Go back to the song that played before.": "Palaa edelliseen kappaleeseen.",
        "Repeat the current song or the whole queue.": "Toista nykyistä kappaletta tai koko jonoa.",
        "What to repeat.": "Mitä toistetaan.",
        "Off": "Pois",
        "This song": "Tämä kappale",
        "The whole queue": "Koko jono",
        "Show the lyrics of the playing song, or of a song you name.": "Näytä soivan tai nimeämäsi kappaleen sanat.",
        "A song to look up. Leave it out for the playing song.": "Haettava kappale. Jätä pois, niin haetaan soiva kappale.",
        "Stop playing and clear the queue.": "Pysäytä musiikki ja tyhjennä jono.",
        "Pause or resume the audio that is playing now.": "Tauota tai jatka nyt soivaa ääntä.",
        "Jump to a point in the song that plays now.": "Siirry kohtaan nyt soivassa kappaleessa.",
        "Where to jump, such as 1:30, or 90 for 90 seconds.": "Kohta, johon siirrytään, kuten 1:30, tai sekunteina, kuten 90.",
        "Show the playing song and the queue, only to you.": "Näytä soiva kappale ja jono vain sinulle.",
        "Warn a member. At the warning limit they are kicked, banned, or timed out.": "Varoita jäsentä. Varoitusrajalla jäsen erotetaan, saa porttikiellon tai joutuu jäähylle.",
        "The member to warn.": "Varoitettava jäsen.",
        "Why the member is warned.": "Varoituksen syy.",
        "List a member's warnings in this server.": "Näytä jäsenen varoitukset tällä palvelimella.",
        "The member whose warnings to list.": "Jäsen, jonka varoitukset näytetään.",
        "Remove one warning by its number.": "Poista yksi varoitus sen numeron perusteella.",
        "The warning number shown by /warnings list.": "Komennon /warnings list näyttämä varoituksen numero.",
        "Remove every warning of a member in this server.": "Poista jäsenen kaikki varoitukset tällä palvelimella.",
        "The member whose warnings to remove.": "Jäsen, jonka varoitukset poistetaan.",
        "Time out a member, so they cannot write or speak for a while.": "Aseta jäsen jäähylle, jolloin hän ei voi kirjoittaa tai puhua hetkeen.",
        "The member to time out.": "Jäsen, joka asetetaan jäähylle.",
        "How long the timeout lasts.": "Kuinka kauan jäähy kestää.",
        "Why the member is timed out. It appears in the audit log.": "Jäähyn syy. Se näkyy tarkastuslokissa.",
        "60 seconds": "60 sekuntia",
        "5 minutes": "5 minuuttia",
        "10 minutes": "10 minuuttia",
        "1 hour": "1 tunti",
        "1 day": "1 päivä",
        "1 week": "1 viikko",
        "Lift a member's timeout.": "Poista jäsenen jäähy.",
        "The member whose timeout to lift.": "Jäsen, jonka jäähy poistetaan.",
        "Delete recent messages in this channel, optionally only from one member.": "Poista tämän kanavan viimeisimmät viestit, halutessasi vain yhdeltä jäseneltä.",
        "How many messages to delete, from 1 to 100.": "Kuinka monta viestiä poistetaan, 1–100.",
        "Only delete this member's messages.": "Poista vain tämän jäsenen viestit.",
        "Warn": "Varoita",
        "Report to moderators": "Ilmoita moderaattoreille",
        "Show facts about this server or one of its members.": "Näytä tietoja tästä palvelimesta tai sen jäsenestä.",
        "Show this server's age, size, and boosts, only to you.": "Näytä palvelimen ikä, koko ja tehostukset vain sinulle.",
        "Show when a member joined and which roles they have, only to you.": "Näytä, milloin jäsen liittyi ja mitkä roolit hänellä on, vain sinulle.",
        "Show a member's avatar in full size, only to you.": "Näytä jäsenen profiilikuva täysikokoisena vain sinulle.",
        "The member to show. Leave it empty to show yourself.": "Näytettävä jäsen. Jätä tyhjäksi, niin näet itsesi.",
        "Kick a member from this server.": "Erota jäsen tältä palvelimelta.",
        "The member to kick.": "Erotettava jäsen.",
        "Why the member is kicked. It appears in the audit log.": "Erottamisen syy. Se näkyy tarkastuslokissa.",
        "Ban a member from this server.": "Anna jäsenelle porttikielto tälle palvelimelle.",
        "The member to ban.": "Jäsen, joka saa porttikiellon.",
        "Why the member is banned. It appears in the audit log.": "Porttikiellon syy. Se näkyy tarkastuslokissa.",
        "Try the example commands of the template cog.": "Kokeile mallipohjan esimerkkiosan komentoja.",
        "Say hello, to show how a command of a new feature works.": "Sano hei ja näytä, miten uuden ominaisuuden komento toimii.",
        "Join your voice channel.": "Liity äänikanavallesi.",
        "Leave the voice channel and stop playing.": "Poistu äänikanavalta ja lopeta soitto.",
        "Stop the sound that plays now, such as a clip, speech, or the current song.": "Pysäytä nyt soiva ääni, kuten äänileike, puhe tai nykyinen kappale.",
        "Bring the bot into a voice channel, send it out, or stop what it plays.": "Tuo botti äänikanavalle, lähetä se pois tai pysäytä sen soittama ääni.",
        "Control the music that plays now.": "Ohjaa nyt soivaa musiikkia.",
        "See and change the songs waiting in the queue.": "Katso ja muuta jonossa odottavia kappaleita.",
        "Skip the song that plays now, or vote to skip it while others listen.": "Ohita nyt soiva kappale tai äänestä sen ohittamisesta muiden kuunnellessa.",
        "See and remove the warnings of members in this server.": "Katso ja poista jäsenten varoituksia tällä palvelimella.",
    },
}
