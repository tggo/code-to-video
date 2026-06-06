# CLAUDE.md — code-to-video

This repo makes **explainer / documentary videos as code**: Claude writes a
[Remotion](https://remotion.dev) composition, Remotion renders it to MP4, and
[ElevenLabs](https://elevenlabs.io) narrates. You (Claude) are the engineer here. Read `README.md`
for the full pipeline; this file is your operating manual.

## First thing on any Remotion task: make sure the Remotion skill is installed

Before writing or editing any Remotion code, ensure the official Remotion skill is available so you
have the framework's idioms (transitions, audio, captions, voiceover, timing, fonts, ffmpeg). If
`~/.claude/skills/remotion/SKILL.md` does **not** exist, install it:

```bash
if [ ! -f "$HOME/.claude/skills/remotion/SKILL.md" ]; then
  tmp="$(mktemp -d)"
  git clone --depth 1 https://github.com/remotion-dev/skills "$tmp"
  mkdir -p "$HOME/.claude/skills"
  cp -R "$tmp/skills/remotion" "$HOME/.claude/skills/remotion"
  rm -rf "$tmp"
  echo "Remotion skill installed → ~/.claude/skills/remotion"
fi
```

Then load it with the `remotion` skill and follow its rules. (Restart of Claude Code may be needed
for a freshly installed skill to appear in the skill list; until then you can read the rule files in
`~/.claude/skills/remotion/rules/` directly.)

## Working rules (do not relearn these the hard way)

- **Animate with `useCurrentFrame()` + `interpolate()` / `spring()`** — a pure function of the frame
  number. **No CSS transitions/animations, no Tailwind `animate-*`** — they don't render.
- **`<TransitionSeries>` children must be literal `.Sequence` / `.Transition` / `.Overlay`** — never
  wrap them in your own component or a Fragment. Build a **flat array** of children.
- **`@remotion/sfx` exports URL constants, not an `Audio` component.** Play them with `Audio` from
  `@remotion/media`: `import {whoosh} from '@remotion/sfx'`.
- **Light leaks (`@remotion/light-leaks`) need WebGL** → render with `--gl=angle`.
- **Pin Remotion versions** if `npm` errors `ETARGET` under a `minimum-release-age` policy — pick the
  newest version older than the cutoff and keep every `@remotion/*` on the same version.
- **Sanity-check a frame** before a long render: `npx remotion still <Comp> out.jpg --frame=N --scale=0.5`.
- Cyrillic/other scripts render fine in JetBrains Mono + Inter (Google Fonts load all subsets).

## Voiceover

`scripts/gen-voiceover.py` — set `ELEVENLABS_API_KEY`. Use `eleven_turbo_v2_5` (cheap, multilingual).
**Keep one consistent voice across scenes with request stitching** (`previous_request_ids`) — do not
generate scenes as independent calls or the intonation will jump.

## Sync

`ffprobe` each clip; set each scene `durationInFrames = ceil(seconds*fps) + ~20`. Remember
`<TransitionSeries>` shortens the total by the sum of transition durations — set the Composition
length to the exact total.

## Commit etiquette

Don't push unless asked. Don't add `node_modules/`, `out/`, `*.mp4`, `*.mp3`, or `.env` (see
`.gitignore`). Keep `README.md` the human-facing doc; keep this file the agent-facing one.
