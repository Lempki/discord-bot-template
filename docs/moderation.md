# Moderation and AutoMod

The `moderation` cog warns, times out, kicks, and bans members, and the `admin` cog sets up Discord's own AutoMod.
Discord's AutoMod does the filtering, so blocked messages never reach the channel.
The bot manages its rules through the API and never reads message content.

## Commands

* `/warn` gives a member a warning, and right-clicking a member, then **Apps**, then **Warn** does the same after asking for a reason.
* `/warnings list`, `remove`, and `clear` show and remove a member's warnings.
* `/timeout` and `/untimeout` time a member out and lift it. A timeout lasts from 60 seconds to a week, as Discord's own menu offers.
* `/kick` and `/ban` remove a member from the server.
* `/purge` deletes up to 100 recent messages in the channel, optionally only one member's. Discord deletes only messages younger than 14 days this way.
* Right-clicking a message, then **Apps**, then **Report to moderators** sends it privately to the moderators' AutoMod alert channel. Anyone can use it, once a minute.

## AutoMod

* `/admin automod add` and `/admin automod remove` edit the bot's keyword rule. Keywords are separated by commas, and `*` works as a wildcard.
* `/admin automod list` shows the keywords, up to Discord's limit of 1000.
* `/admin automod preset` turns Discord's word lists for profanity, sexual content, and slurs on or off.
* `/admin automod alert` sets the channel where AutoMod posts alerts and the bot posts warning reports.
* `/admin automod escalation` decides whether each blocked message also adds a warning. A member gets at most one AutoMod warning in 10 seconds.
* `/admin warnaction` and `/admin warnthreshold` decide what happens at the warning limit: a kick, a ban, or a timeout. `/admin warntimeout` sets the timeout length.

The bot only changes rules it created itself.
Rules made in **Server Settings > AutoMod** stay untouched, but their blocked messages also count as warnings when escalation is on.
An admin can also add a timeout or an allow list to the bot's rules there, and the bot keeps them.

## What Discord already does

Discord's audit log already records every kick, ban, and timeout with the reason the bot passes.
**Server Settings > Integrations** lets admins choose which roles may use each command.
