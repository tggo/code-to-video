# code-to-video

Make explainer / documentary videos by **describing them**. Claude Code writes the
[Remotion](https://remotion.dev) composition, Remotion renders it to MP4, and
[ElevenLabs](https://elevenlabs.io) narrates it. No video editor, no timeline — the video is
just code, so it can be written, reviewed, versioned and generated like any other program.

This repo is the **starting kit**: the stack, the Claude Code skill, a quick start, the voiceover
recipe, and the gotchas that cost real time so you don't repeat them.

---

## The stack

| Tool | Role | Link |
|---|---|---|
| **Claude Code** | writes the composition as code | https://docs.claude.com/claude-code |
| **Remotion** | React → MP4 (renders each frame as a web page, encodes with ffmpeg) | https://remotion.dev |
| **ElevenLabs** | voiceover (text-to-speech) | https://elevenlabs.io |

You are the director: describe the scene, watch the draft, ask for a fix. The tools do the rest.

## The Claude Code skill

Install the official Remotion skill so Claude knows the framework's idioms (transitions, audio,
captions, voiceover, timing, fonts, ffmpeg…):

```bash
git clone https://github.com/remotion-dev/skills
cp -R skills/skills/remotion ~/.claude/skills/remotion
```

Now `Skill: remotion` is available in Claude Code and gets pulled in automatically when you work on
Remotion code. Source: **https://github.com/remotion-dev/skills**

## Quick start

```bash
# 1. scaffold a blank Remotion project
npx create-video@latest --yes --blank --no-tailwind my-video
cd my-video && npm i

# 2. ask Claude Code to write a composition, e.g.:
#    "make a dark terminal-style explainer scene, mono font, text types in,
#     lime accent, then a diagram that builds in"

# 3. preview while iterating
npx remotion studio

# 4. sanity-check a single frame (cheap) before a long render
npx remotion still <CompId> out.jpg --frame=120 --scale=0.5

# 5. render
npx remotion render <CompId> out/video.mp4 --concurrency=6
#    scenes using @remotion/light-leaks (WebGL) also need:  --gl=angle
```

## Voiceover (ElevenLabs)

- **Cheap model** for non-hero narration: `eleven_turbo_v2_5` (multilingual; handles Ukrainian).
  Skip `eleven_v3` unless you need its `[reflective]`-style audio tags.
- **One consistent voice across scenes** = the trick most people miss. Generating each scene as an
  independent call resets intonation (sounds like different narrators). Use **request stitching**:
  capture the `request-id` response header and pass `previous_request_ids: [last up to 3]` on each
  call. You get clean per-scene files that sound like one continuous take.
- See [`scripts/gen-voiceover.py`](scripts/gen-voiceover.py). Needs `ELEVENLABS_API_KEY`.

## Sync narration to scenes

Measure each clip and size the scene to it — narration and picture always stay together:

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 scene.mp3
# scene durationInFrames = ceil(seconds * fps) + small tail (~20 frames)
```

`<TransitionSeries>` overlaps adjacent scenes, so the total is
`Σ scenes − Σ(transition durations)` — set the Composition `durationInFrames` to the exact total.

## Gotchas (learned the hard way)

- **`npm minimum-release-age`** (a supply-chain delay some setups enable) blocks just-published
  packages. `npm view remotion version` shows the latest but install fails `ETARGET`. Pin to the
  newest version older than the cutoff, and keep **all `@remotion/*` on the same version**.
- **Light leaks need WebGL** → render with **`--gl=angle`**, else "Failed to acquire WebGL context".
- **`@remotion/sfx` exports URL *constants*, not an `Audio` component.** Use
  `import {whoosh, pageTurn} from '@remotion/sfx'` + `import {Audio} from '@remotion/media'`.
- **`<TransitionSeries>` only accepts literal `.Sequence` / `.Transition` / `.Overlay` children** —
  you can't wrap them in your own component or a Fragment. Build a **flat array** of children.
- **No CSS animations / transitions / Tailwind animate classes** — they don't render. Animate via
  `useCurrentFrame()` + `interpolate()` (a pure function of the frame number).
- **Google Fonts load all subsets by default** → Cyrillic/etc. render fine in JetBrains Mono + Inter.

## Links

- Remotion docs — https://remotion.dev/docs
- Remotion skill — https://github.com/remotion-dev/skills
- ElevenLabs API — https://elevenlabs.io/docs
- Claude Code — https://docs.claude.com/claude-code

## License

MIT — see [LICENSE](LICENSE).
