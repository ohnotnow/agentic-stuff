---
name: game-audio
description: >
  Make sound effects and instrumental music locally on a Mac with audio.cpp and
  Stable Audio 3: jumps, pickups, explosions, "pew pew", level music, themes,
  or an existing tune redone in another style. Free and unlimited, so use it
  before spending ElevenLabs or Suno credits. Load it whenever a game or other
  project needs sounds or background music, when the user mentions audio.cpp,
  audiocpp_cli, Stable Audio or ACE-Step, and before writing any script that
  calls them. One command, gamesfx, makes a sound and saves it where the game
  needs it, or makes several takes and a page to choose from. Also has the
  prompt wording that worked and what didn't.
  Not for songs with clear words: use ElevenLabs or Suno for those.
allowed-tools: "Read,Write,Edit,Bash,Glob,Grep"
version: "0.1.0"
author: "ohnotnow <https://github.com/ohnotnow>"
license: "MIT"
---

# game-audio

These notes come from one day of experiments on 2026-12-29: seven rounds of
sounds and tunes for a small browser game, judged by the user's ear, two of them
as blind tests. Everything was measured with audio.cpp 0.9.10-pre on an M6 Mac
mini with 24 GB of memory. If audio.cpp is much newer than that, check a claim
before you rely on it.

## The short version

```
gamesfx 'a small cat springs up with a soft boing, then one short contented purr' -o assets/cat-jump.mp3
gamesfx --music 'the looping background music for a cosy rooftop level in a 1980s platform game, warm square wave melody, steady bass and light drums, 110 BPM' -o assets/rooftops.mp3
```

That's all most jobs need. Each saves one sound, trimmed and levelled, and prints
its path and length. `gamesfx --help` has the rest. If the command isn't found,
run `scripts/gamesfx` from this skill, or link it into a folder on the PATH:
`ln -s ~/.claude/skills/game-audio/scripts/gamesfx ~/bin/gamesfx`

There are two ways of working:

- **Building something and it needs a sound:** make one, use it, carry on. The user
  will hear it when they play.
- **Choosing sounds with the user:** make several takes with `--takes 4` and give
  them the page. Only they can judge by ear, so ask what is wrong with the ones that
  don't work, and change the words to match.

## Before you start

```
ls /Volumes/Models/audio-cpp       # the author's models, on an external SSD
which audiocpp_cli                 # installed with Homebrew
```

- If the folder isn't there, ask the user to plug the drive in. `gamesfx` also
  looks in `~/models/audio-cpp`, and `--models-folder` takes any other.
- If audio.cpp isn't installed, ask before installing it. It is
  `brew install 0xshug0/audio-cpp/audio-cpp`.
- To download a model, ask first, then use its exact package name:

```
audiocpp_model_manager install stable_audio_3_small_sfx_f16 --models-root /Volumes/Models/audio-cpp
```

| Package | Size | For |
|---|---|---|
| `stable_audio_3_small_sfx_f16` | 2.4 GB | effects |
| `stable_audio_3_small_music_f16` | 2.4 GB | odd or eerie music, drafts, redoing a tune |
| `stable_audio_3_medium_f16` | 5.8 GB | proper music |

**Keep the models on an SSD.** From a portable hard disk, Medium took about 5
minutes to load. From the SSD it took about 15 seconds.

The `Models` volume shares its SSD with the author's Time Machine backups, and
has 30 GB reserved. Time Machine deletes old backups when the disk has under
100 GB free, so check with the user before going over the 30 GB.

## Several takes to choose from

```
gamesfx 'a small glass gem being picked up, bright crystal chime' --takes 4
gamesfx assets/sounds.csv --takes 4
```

Both build `takes/index.html`, with a player for every take. Give the user the full
path to that page.

Every sound `gamesfx` saves has its prompt kept in a `sounds.csv` beside it, so the
second command makes takes of everything in the game so far. To make a whole set at
once, write the file yourself:

```
name,kind,seconds,prompt
shatter,effect,2,"a thin pane of glass shattering at once with a sharp bright crack, then dozens of tiny glass shards tinkling and scattering on a stone floor. Crisp ringing high end, no low thud. Close mic in a dead room"
level-one,music,30,"the looping background music for the first level of a cosy 1980s platform game. The same relaxed chiptune groove from start to finish, with a warm square wave melody, steady bass and light drums, 110 BPM"
```

It can also have the columns `model`, `from` and `change`, which match the options
of the same name.

- `--only NAME --again` remakes one after you change its prompt.
- `--seed 5` adds four more takes and keeps the first four.
- To use a take in the game:
  `ffmpeg -i takes/shatter-2.wav -b:a 192k assets/shatter.mp3`

What to expect, once a model is loaded:

| | Small | Medium |
|---|---|---|
| 2 second effect | 0.3 seconds | 0.9 seconds |
| 30 second tune | 0.8 seconds | 2.8 seconds |
| 2 minute tune | about 3 seconds | 11 seconds |
| Memory | 2 GB | under 6 GB |

Two minutes is the longest tried.

### If you write your own script

**Load each model once.** `audiocpp_cli` loads the model again on every run. Put
everything in one `--request-sequence` JSON file with `--out-dir`, as
`gamesfx` does with a CSV. Running it once per clip, and swapping between models,
turned a six minute job into one that was still going after 46 minutes.

## Which model

`gamesfx` picks for you: Small for effects, Medium for music. `--model` overrides it.

- **Medium for proper music**, such as an orchestral march or a big band. In a
  blind test of 16 pairs, the user chose Medium 11 times and Small 5. Small
  wanders off the tune, and in real music it shows.
- **Small when odd is good.** The same wandering suits a wonky music box or a
  creepy waltz, and those were an even split. For anything eerie, broken or
  dreamlike, use Small, or make both if the user is choosing.

## Prompts

These follow Stability's own guide
(https://stability.ai/guides/stable-audio-3-prompt-guide), and what happened when
we tried it.

**Effects: describe the real thing you would record.** Say what makes the sound,
what happens to it, and how it's recorded. Describing the thing in the game, or
its mood, muddles it.

| Said | Got | Worked |
|---|---|---|
| cloth wiping condensation off a steamed up window, squeaky glass rub | muddy pan pipes | a soft wool cloth rubbing across a wet window pane in two quick swishes. Breathy fabric friction with a little water, no musical tone, fast decay. Foley recording, close mic in a dead room |
| brittle caramel toffee shattering into small glassy pieces on a wooden floor | crunching, no glass | the glass prompt in the CSV above |

- Name the main material first. "Glassy" at the end of a sentence about toffee did
  nothing.
- Say what you don't want if it might guess wrong: "no musical tone".
- Simple game sounds worked first time, including this one: "retro 8-bit arcade
  laser, pew pew, two quick descending square wave zaps, chiptune video game sound
  effect".
- If four takes sound alike, change the words. More seeds won't help much.

**Music: say where you would hear it.** Then give the instruments, mood and
tempo.

| Said | Got |
|---|---|
| a cheerful 1980s home computer game soundtrack, with a list of chiptune parts | two or three second snippets jammed together |
| one simple melody that repeats. Consistent, minimal, gentle | dull and aimless |
| a solo square wave synth playing a simple lullaby | dull and aimless |
| the level one prompt in the CSV above | a proper tune |

Those four were all on Small. These all worked too:

> a mischievous minor key waltz for a silent German Expressionist film. Celesta
> carries the melody over pizzicato strings, bass clarinet and soft brushed
> percussion in 3/4 time. Playful, sneaking, candlelit, sweet but sinister. Small
> chamber ensemble, 110 BPM

> a gentle solo music box lullaby in an old winter sweet shop. An antique wind-up
> music box plays a simple memorable melody, slightly out of tune and unsteady,
> with soft clockwork ticking. Cosy, nostalgic, a little eerie. Warm close
> recording, 80 BPM

> (on Medium) a stirring orchestral march for a 1950s British war film about brave
> airmen. Noble brass melody over marching snare drum, sweeping strings, French
> horns and timpani, building to a proud and triumphant theme. Full symphony
> orchestra, vintage film soundtrack recording, 112 BPM

`gamesfx` puts `TrackType: SFX` or `TrackType: Music` in front, as the guide
suggests. For one instrument on its own, start the prompt with
`TrackType: Instrument` yourself.

## The same tune in another style

Give it a WAV and describe the new style. This turned the celesta waltz into a
chiptune, so a game can carry one theme through several levels.

```
gamesfx --music --from takes/waltz-1.wav --change 0.6 -o assets/waltz-chip.mp3 \
  'Genre: Chiptune, a waltz in 3/4 time played by an 8-bit sound chip. Square wave lead melody, triangle wave bass, 110 BPM'
```

A `--change` of 0.6 stays close to the original, and 0.88 is a looser version. Both
worked. 0.75 came out more random, but that was one take. Only Small has been
tried for this, so it's used unless you say otherwise.

## Singing

Stable Audio can't sing words. Medium does give a fair impression of a singer,
making word-like noises. That's useful where nobody expects to follow them: an
alien cantina band, a radio in another room, a dream.

For real words, use ElevenLabs (there may be a `music` skill for it) or Suno.
**ACE-Step 1.5** was tried and is only
worth it as a placeholder when the credits have run out:

- The singing is genuinely listenable, but every song has the same voice and tone.
  Asking for a scratchy Edwardian music hall record gave the same crooner over a
  1970s children's TV theme.
- For music without words it lost to Medium, 8 to 1 with 1 tie.
- It's slow and heavy: 35 to 60 seconds for a one minute song, nearly 13 GB of
  memory, and the Mac went about 2 GB further into swap.

If it's still wanted, the package is `ace_step_turbo_bf16` (10 GB, MIT licence).
audio.cpp's docs say the smaller q8_0 version can produce a different song and
different words. These are the settings that worked:

```
audiocpp_cli --task gen --family ace_step --backend metal --task-route text2music \
  --model /Volumes/Models/audio-cpp/ACE-Step1.5-GGUF/turbo/ace-step-1.5-turbo-bf16.gguf \
  --text "A 1950s crooner song with a smooth warm male baritone singer and clear vocals, ..." \
  --lyrics "$(cat lyrics.txt)" --language en --request-option use_cot_caption=false \
  --request-option bpm=110 --duration-seconds 60 --seed 11 --out song.wav
```

Mark the parts of the lyrics with `[Verse]` and `[Chorus]`.

## Problems to know about

- **Clipping.** audio.cpp cuts off peaks that are too loud before it applies
  `--output-gain-db` or `--peak-policy`, so neither one helps. With `--takes`, `gamesfx` prints how many samples were
  clipped. A few hundred in a tune drew no complaints. If the
  user hears crackling, try another take.
- **Looping hasn't been tried.** Tunes fade or stop at the end, even when the
  prompt says "looping", so they will have a gap if you just repeat them. Tell the
  user before promising level music that loops.
- **WAV files are big**, about 5 MB for 30 seconds, so save music as `.mp3`.
- Keep the `takes` folder out of git. Commit the sounds the game uses and
  `sounds.csv`, so that they can be made again.

## Licence

Stable Audio 3 uses the Stability AI Community License. According to audio.cpp's
licence notes (read 2026-12-29), it's free while you and your affiliates earn under
US$1 million a year. Commercial use needs registering with Stability AI and a
"Powered by Stability AI" notice. The text encoder inside it has Google's Gemma
terms. Stability's prompt guide says you own what you make. Read the licence itself
before using it in anything sold.
