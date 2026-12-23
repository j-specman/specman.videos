---
name: video-clip
description: Produce or change a Specman demo clip in this repository (silent screen recording + edit list + AI voice-over built with tools/build.py). Use when the user wants a new clip, a corrected cut, new narration, subtitles, or the German version of a clip.
---

# Producing a demo clip

Read `README.adoc` first: it has the folder layout, the build commands and the full edit-list (EDL) syntax.
This skill is about how to work on a clip together with the user and which traps to avoid.

## Rules of the game

* The user records the screen silently (`<clip>/<clip>.mp4`). You write the EDL afterwards, because the answers of an AI agent in the recording are not reproducible. Never delete or overwrite a recording, it is the only source.
* You cannot hear. Check timing with the plan table that `tools/build.py` prints, the generated `.srt`, contact sheets and (for voices) the loudness profile. The user listens to the `-final.mp4` and reports timestamps of the finished video. Map them with the plan table to the recording.
* The English voice is free, the German voice (ElevenLabs) costs characters. Every changed narration text re-generates its whole segment. So: get the English cut approved first, then translate once, then collect all German corrections and rebuild once. Check `work/` before you rebuild: a text that is already in the cache costs nothing.
* Do not commit or push unasked. Do not touch the user's Specman files while Specman may be running.
* Work in small steps. Rebuild after every change and report the new length and what changed. Say clearly what you could only check by reading numbers.

## Workflow for a new clip

1. Find the story in the recording with contact sheets: `python tools/contact_sheet.py <clip>/<clip>.mp4 <start> <seconds> --every 3`, then look at the PNG in `work/sheets/`.
2. Write `<clip>.en.edl` (segments, speeds, title cards, highlights). Keep clips short. A segment can only be as short as its voice: if the voice is longer than the picture, the last frame is held.
3. If the mouse should point at things while the voice names them, find the rest positions with `python tools/cursor_track.py <video> <start> <seconds> --crop x,y,w,h`, cut the segments to start just before the pointer arrives, and set the `highlight` lines accordingly.
4. `python tools/build.py <clip>`; read the plan table and the `.srt`; adjust `highlight`, `tail`, speeds.
5. After approval: copy to `<clip>.de.edl`, translate, `python tools/build.py <clip> de`.

For an argument-driven clip (not a plain "watch what happens" clip) write the key sentences first and record one short scene per sentence, including the mouse movements. That saves many rounds.

## Writing narration

* One idea per sentence, short sentences. Short sentences alone sound curt with the German voice, join them with a connector when it matters.
* A colon before a question lowers the voice. Rephrase ("Meine Frage lautet: ...").
* Single words cannot be emphasized with the TTS services (splitting the sentence is choppy, stretching the word distorts). Rephrase instead.
* Tool names: `{IntelliJ|Intelli-Jay}` and `{Gherkin|Görkin}` in German. Use `{shown|spoken}` for every word the voice mispronounces. Respell by trial with a cheap sample, not by guessing: generate a few short test clips and ask the user which one sounds right.
* German: say "wir", not "man". Pauses between sentences of one segment are the voice's own; to get a longer pause split the segment and add `tail`. ElevenLabs often adds breath noise at the start or end of a clip: `trim` removes it. A very short closing sentence can sound hectic: `rate 0.9`.

## Traps

* ffmpeg `drawtext` needs `fontfile=` with an escaped colon (`C\:/Windows/Fonts/arial.ttf`), otherwise it crashes without a message. `tools/media.py` has the constants.
* A narrated segment is as long as its voice. Speeding the picture up does not speed the voice, and if the sped-up picture ends before the voice the last frame is held. Pick the speed so that the picture just lasts as long as the voice (the plan table shows both).
* The cache key is the spoken text: changing `{shown|spoken}` or adding a comma re-generates the segment.
* Highlight coordinates are pixels of the recording and seconds from the start of the segment they follow; after moving a segment boundary recheck them.
* The tools need `numpy` (cursor tracking). `tools/build.py` needs `edge-tts`; see README for ffmpeg.
