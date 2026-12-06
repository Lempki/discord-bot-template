# Setting up the Discord application

A bot needs an application in the [Discord Developer Portal](https://discord.com/developers/applications).
Create one with **New Application**, open its **Bot** page, and use **Reset Token** to get the token that `DISCORD_TOKEN` in `.env` takes.
The token works like a password, so keep it private.

## Privileged intents

The bot asks Discord for one privileged intent, and only when `COGS_TO_LOAD` includes `events`.
Then enable it in your application's **Bot** page under **Privileged Gateway Intents** before starting the bot.
Without `events`, leave it disabled. A verified bot needs Discord's approval for every privileged intent it asks for, so asking only for what it uses keeps verification simple.

| Intent | Portal label | Required for |
|---|---|---|
| `members` | Server Members Intent | The `events` cog's `on_member_join` events, which give new members the auto-role and post the welcome message, and its `on_member_remove` events, which post the goodbye message. |

Turn the intent off in the portal only after the bot runs a version that no longer asks for it, or the bot cannot connect until you turn it back on.

The **Presence Intent** and the **Message Content Intent** are not used and should stay disabled.
Discord gives a bot the text of a message that mentions it without the Message Content Intent, which is all that the reply to a mention needs.
The bot turns off the direct messages intent, so Discord never sends it the text of a direct message. Slash commands and buttons still work in direct messages, because they are interactions.
AutoMod reads messages on Discord's side, so the bot never needs message content.
The bot also uses the Auto Moderation Execution intent, which is not privileged and needs no portal setting.

## Bot permissions

Use the **OAuth2 → URL Generator** in the Developer Portal to build the invite URL. Select both `bot` and `applications.commands` as the OAuth2 scopes, then select the required permissions from the list that appears below the scope selector.

The **Requires OAuth2 Code Grant** toggle in the Bot page is not applicable to standard bot invites and should remain disabled.

| Permission | Required for |
|---|---|
| View Channels | Reading channel state. |
| Send Messages | Posting the welcome and goodbye messages, the now-playing panel, and AutoMod reports. |
| Embed Links | The now-playing panel, session summaries, and moderator reports, which are embeds. Without it, Discord strips them. |
| Connect | Joining voice channels. |
| Speak | Playing audio in voice channels. |
| Set Voice Channel Status | Showing the playing song under the voice channel's name. Without it, the song still plays. |
| Manage Roles | Auto-role assignment on member join. |
| Kick Members | `/kick` and the `kick` warning action. |
| Ban Members | `/ban` and the `ban` warning action. It also tells a ban from leaving, so that a banned member gets no goodbye. |
| Moderate Members | `/timeout`, `/untimeout`, and the `timeout` warning action. |
| Manage Messages | Deleting messages with `/purge`. |
| Read Message History | `/purge`, which reads the channel's recent messages to find the ones to delete, and replying to a mention. Without it, the bot answers a mention in the channel instead. |
| Manage Server | Managing AutoMod rules and receiving AutoMod executions. |

None of the core cogs send files. A bot's README names **Attach Files** and any other permission that its own features add.
Discord's role settings call Moderate Members **Timeout Members**, and Kick Members **Kick, Approve, and Reject Members**.

## Installing to user accounts

A bot is installed to servers by default, like the invite URL above.
Discord also lets a person install a bot to their own account.
Its commands then work for that person everywhere on Discord: in any server, in the bot's DMs, and in other DMs and group DMs.
That suits a personal bot, such as one that only its owner and a friend use.

1. In the [Discord Developer Portal](https://discord.com/developers/applications), open the application's **Installation** page.
2. Under **Installation Contexts**, make sure **User Install** is ticked. Keep **Guild Install** ticked as well if servers should still be able to add the bot.
3. Under **Default Install Settings**, make sure **User Install** has the `applications.commands` scope, and save.
4. Set `INSTALL_TO` in `.env` to `users`, or to `servers,users` for both, and restart the bot.
5. Copy the **Install Link** from the same page and send it to the person who should use the bot. When they open it, Discord asks whether to add the app to their account or to a server.

Commands that need the bot in the server, such as `/admin`, `/info`, the music commands, and the moderation commands, are offered only in servers that installed the bot.
A bot whose `INSTALL_TO` lists only `users` therefore cannot load their cogs, and it stops at startup with an error that names the command.
`DEV_GUILD_ID` needs `servers` in `INSTALL_TO`, because Discord offers the commands of a user install only globally.
Discord limits a reply to a user-installed command to five follow-up messages, within 15 minutes, in a server that has not installed the bot.
`/about` counts servers only when `INSTALL_TO` includes `servers`, and user installs only when it includes `users`. Discord updates the user count now and then, so it may lag behind a new install.
