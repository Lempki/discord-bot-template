# Music

The `media` cog plays music in voice channels through api-media, which downloads each song with yt-dlp, so YouTube cannot cut a song off partway.
api-media is a private repository with a private image, so a bot of your own needs a service that implements the endpoints that `MediaAPIClient` in `utils/audio.py` calls, as [API services](development.md#api-services) explains.

## Playing

* `/play` takes a link or words to search for, on YouTube or, with its `source` option, on SoundCloud, and suggests search results while you type.
* Its reply links the song it found and names its source and its place in the queue, with an estimate of when it plays.
* Its `when` option plays the song next or now. Now puts the interrupted song right after it, and a playlist sends only its first song ahead, so the waiting songs keep their place.
* Each song of a playlist or album waits in the queue on its own. A Spotify album starts at once, because each song finds its YouTube match when its turn comes.
* Spotify songs, albums, and public playlists work. Since February 2026, Spotify's Web API withholds most playlists from apps, so api-media reads them from Spotify's public embed pages, which list a playlist's first 100 songs. `/play` explains when a playlist is private and shows nowhere.

## The now-playing panel

* Every song shows on a panel in the channel where it was requested: the song, its artist and album when the site names them, the playlist or album it came from, who added it, a progress bar that moves every 10 seconds, the next songs, and who last changed the music, by a button or a command.
* Its buttons shuffle, go back, pause, skip, repeat, and stop. Only members in the bot's voice channel can press those, and Stop asks the presser privately before it removes waiting songs.
* Its other buttons show anyone the queue or the lyrics privately, and 📩 sends the presser the playing song with its artist, album, and length in a direct message, or privately in the channel when their direct messages are closed.
* The panel moves to the bottom of the chat when a new song starts after others wrote.
* When the music ends, or when the bot restarts while music plays, the panel keeps the last song without buttons. A stopped panel says so, with who stopped the song and where, how many waiting songs the stop removed, and when.
* After several songs, the finished panel sums the session up instead: how many songs played and for how long, who added them, the album or playlist that most came from, and the last song. Its Played songs button shows anyone the session's songs privately, a page at a time, and each server keeps the lists of its last 20 sessions.
* While a song plays, the voice channel's status shows it.

## The queue

* The queue holds at most 500 waiting songs, which `MAX_QUEUE_LENGTH` in `.env` changes. A playlist that does not fit adds the songs that fit and says how many were left out.
* `/queue show` shows you the whole queue a page at a time, and `/queue remove`, `move`, `shuffle`, `clear`, and `skipto` change it by the numbers it shows.
* With `/admin fairqueue`, the queue takes turns between the members who add songs, so one member's long album no longer holds everyone else's songs back. `/play`'s `when` option still jumps the line, and repeating the whole queue keeps the order it played in.
* With `/admin leavecleanup`, a member who leaves voice for two minutes takes their waiting songs out of the queue with them.
* The queue survives a restart, such as a nightly update. When the bot is back within 30 minutes and someone still waits in the voice channel, it rejoins and plays the song that was playing from where it was, then the rest of the queue.

## Controls

* `/music skip` skips the song, or votes to skip it, `/music previous` goes back to the song before, `/music loop` repeats the current song or the whole queue, and `/music pause` and `/music stop` pause and stop.
* `/music seek` jumps to a point in the playing song, such as `1:30`. A late point in a long mix takes a moment, because the song's audio is read from its start again. Anyone may move around in their own song, while another member's song needs the same control as stopping it.
* `/music volume` sets the server's music volume, which stays after restarts, and `/music lyrics` shows you a song's lyrics from LRCLIB.
* An admin can pick a DJ role with `/admin djrole`. While others listen, only members with that role, admins, and a lone listener can then stop, clear, shuffle, repeat, change the volume, skip to a song, play something now, or change other members' songs. Anyone can still add songs, pause, go back, and change their own songs.
* With a DJ role, a skip of someone else's song needs votes from half of the listeners, unless at most two listen. Without a DJ role, everyone controls the music.

## Sound

* Songs play at an even loudness, so the next song is about as loud as the last one, which `/admin loudness` turns off.
* The parts of a YouTube music video that SponsorBlock's community marks as not music, such as a skit before the song, are left out, and the panel counts the song's length without them.

## Settings

api-media reads its own settings, such as `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPONSORBLOCK`, and `YDL_COOKIES_FILE`, from an optional `api-media.env` next to the stack file.
A Git clone can keep them in `../api-media/.env` instead, and `api-media.env` wins where both set the same setting.
Neither file is needed unless you change one of api-media's defaults.
For a YouTube cookies file, put it in a `cookies` folder next to the stack file, set `MEDIA_COOKIES_DIR=./cookies` in `.env`, and set `YDL_COOKIES_FILE=cookies/youtube.txt` in `api-media.env`.
