# Voice notes

The morning voice note: the forecast as something you hear, not read.
SETUP step 7 has the short version; this page is the whole route.

## The shape

One note, under about 30 seconds, right after the cards. The script
is always the same five beats, in this order:

1. The size ("waves 0.6 to 0.9 metres")
2. The swell
3. The energy, in kilojoules
4. The leave time and the tide push it is timed for
5. The call, in plain words

`examples/build-voice-script.py` writes that script from the day's
data JSON, with numbers spelled the way they should sound ("0.6 to
0.9 metres", not "0.6–0.9 m").

## Making one

```bash
python3 examples/build-voice-script.py data.json > voice-script.txt
# speak voice-script.txt with any text-to-speech you like, then:
ffmpeg -i voice.mp3 -c:a libopus -b:a 48k voice.ogg
bin/telegram send-voice <chat_id> voice.ogg
```

Telegram voice notes are OGG/Opus; an MP3 sent as a file arrives as
an attachment, not a voice note, which is why the convert step exists.

## How ours sounds

The original bot's note goes out as a tiny beach radio station,
Times Warung Radio: a station ident, a real-ocean bed under the
voice, no music. That is one house style, not a requirement. A plain
spoken read of the script is the whole feature; everything else is
how your mornings sound.
