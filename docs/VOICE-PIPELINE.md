# Voice pipeline

This is a deeper look at what happens between saying "Hey Jarvis" and hearing a reply. The
high-level diagram lives in the [README](../README.md#voice-pipeline); this page covers the
constants, the ordering and the failure paths.

## Stages

```text
microphone (16 kHz, mono)
   │  80 ms frames
   ▼
openWakeWord  ── score ≥ WAKE_THRESHOLD ──▶ wake
   │
   ▼
calibration (first second of audio)
   │
   ▼
record until 1.2 s of silence (max 10 s)
   │
   ▼
faster-whisper (CPU, int8) ──▶ transcript
   │
   ▼
Qwen (GPU, 4-bit) ──▶ {"say": ..., "actions": [...]}
   │
   ├──▶ ACTIONS dispatcher (whitelist)
   └──▶ Kokoro (24 kHz) or pyttsx3 fallback
```

Everything up to the language model runs on the CPU, which keeps the GPU free for Qwen on a
4 GB card.

## Timing constants

| Constant | Default | Effect |
| --- | --- | --- |
| `WAKE_THRESHOLD` | `0.5` | Wake-word score needed to trigger. Lower is more sensitive. |
| `CHUNK` | `1280` | Samples per frame (80 ms at 16 kHz). |
| `FOLLOWUP_SECONDS` | `8` | How long speech may take to start when `ALWAYS_LISTEN` is on. |
| `SILENCE_SECONDS` | `1.2` | Quiet time that ends a recording. |
| `MAX_RECORD_SECONDS` | `10` | Hard cap on a single recording. |

When `ALWAYS_LISTEN` is `False` the follow-up window is 4 seconds instead of 8. The values live
near the top of `jarvis.py`; see [Configuration](CONFIGURATION.md) for the full list.

## Step by step

1. **Wake word.** openWakeWord scores every 80 ms frame. Scores above `0.15` are printed so you
   can see how close a near miss was. A score at or above `WAKE_THRESHOLD` starts a command.
2. **Calibration.** The first second of microphone audio sets the voice threshold to
   `max(300, mean × 2.5)`. This adapts to the room instead of relying on a fixed amplitude.
3. **Recording.** Audio is captured until `SILENCE_SECONDS` of quiet or `MAX_RECORD_SECONDS`,
   whichever comes first.
4. **Transcription.** faster-whisper (`WHISPER_MODEL`, default `small`) runs on the CPU with
   `int8`. `base` is faster; `small` copes better with accents.
5. **Planning.** The transcript and the `SYSTEM` prompt go to Qwen, which must answer with one
   JSON object: a short `say` string and an `actions` array.
6. **Dispatch.** `run_command()` walks the actions in order. `exit` is reserved and returns
   `False` to shut down; every other name must be a key in `ACTIONS`.
7. **Speech.** `speak()` prints the reply, sets the HUD to `speaking`, then plays it through
   Kokoro segment by segment (24 kHz), falling back to `pyttsx3` if Kokoro is unavailable.

## Staying awake

With `ALWAYS_LISTEN = True` (the default) Jarvis keeps accepting commands after the wake word
until a phrase in `SLEEP_PHRASES` matches ("go to sleep", "stop listening", "standby", "sleep
mode"). With it set to `False`, the follow-up window is a single one-shot timeout.

The microphone is stopped while Jarvis speaks, so he cannot transcribe his own voice.

## Failure paths

| Situation | Behaviour |
| --- | --- |
| Wake word never fires | Nothing happens; raise sensitivity by lowering `WAKE_THRESHOLD`. |
| No speech after the wake word | Recording times out; Jarvis returns to idle. |
| Whisper returns an empty transcript | The command is ignored and the loop continues. |
| Qwen returns invalid JSON | The parse error is printed, the HUD shows `error`, and Jarvis says it did not catch that. |
| Model emits an unknown action | The name is printed and skipped; the remaining actions still run. |
| An action raises | The exception is printed and the loop continues with the next action. |
| Kokoro import fails | `pyttsx3` is used when installed. |

## Debugging without a microphone

```powershell
.\run.ps1 --text
```

`--text` skips the wake word, calibration, recording and transcription stages and feeds typed
lines straight into planning and dispatch. Use it to isolate whether a problem is audio or
reasoning.

## Related pages

- [Configuration](CONFIGURATION.md) — every setting and where it lives.
- [HUD](HUD.md) — how the state and level events reach the interface.
- [Adding an action](ADDING-ACTIONS.md) — extending the dispatcher.
