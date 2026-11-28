# FAQ

## Does J.A.R.V.I.S need an internet connection?

Only for the first launch, when the Whisper, Qwen and Kokoro models are downloaded and cached by
Hugging Face. After that the wake word, speech-to-text, language model and text-to-speech run
locally and work offline.

## Does it send my audio or transcripts anywhere?

No. There is no cloud API in the pipeline. Audio and transcripts stay in memory on the machine;
the HUD only receives text and level events over `127.0.0.1`.

## Can it run without an NVIDIA GPU?

Yes, but expect slower replies. With a GPU the 3B model is loaded in 4-bit; if that fails the
assistant falls back to `Qwen/Qwen2.5-1.5B-Instruct`. A 4 GB card is the tested target.

## Do I need espeak-ng?

Yes for the Kokoro voice. Install the Windows `.msi` from the
[espeak-ng releases](https://github.com/espeak-ng/espeak-ng/releases). Without it, speech falls
back to `pyttsx3` when that package is installed.

## How do I change the wake word?

Set `WAKE_WORD` at the top of `jarvis.py` to an openWakeWord model name. The default,
`hey_jarvis`, is the bundled one. You can also tune `WAKE_THRESHOLD` (lower is more sensitive).

## How do I stop it listening?

Say "go to sleep", "stop listening", "standby" or "sleep mode" (the `SLEEP_PHRASES` list), or
close the terminal. The wake word starts it again.

## Why does it keep responding after a command?

That is `ALWAYS_LISTEN = True`, the default. It keeps the session open until a sleep phrase. Set
it to `False` for a one-shot follow-up window.

## Why is there no HUD?

The HUD opens in Edge app mode and falls back to the default browser. If neither opens, copy the
`HUD: http://127.0.0.1:<port>` URL printed at startup into a browser, and confirm `hud.html` is
next to `hud.py`. `--no-hud` disables it on purpose.

## Does the HUD need extra packages?

No. Only the CPU/RAM panel needs `psutil`; everything else uses the standard library.

## Can I use a different language model?

Yes, set `LLM_MODEL` to another Hugging Face instruct model. The `SYSTEM` prompt expects the model
to answer with a single JSON object, so models that follow that format work best.

## Can I run it on macOS or Linux?

Not as-is. The assistant relies on Windows behaviour: `pygetwindow`, Edge app mode for the HUD,
PowerShell helper scripts and Windows key names. Porting would mean replacing those pieces.

## Is it safe to let it control my PC?

The model can only choose from the fixed `ACTIONS` whitelist; there is no arbitrary shell action.
`close_window` refuses `PROTECTED_TITLES`, the elevated shell uses the normal UAC prompt, and
`pyautogui.FAILSAFE` lets you abort by slamming the mouse into a corner. See
[SECURITY.md](../SECURITY.md) for the full model.

## Where are the models stored?

In the Hugging Face cache (usually under your user profile). They are downloaded once and reused
on later launches.

## How do I add a new ability?

Follow [Adding an action](ADDING-ACTIONS.md): write a handler, register it in `ACTIONS`, and
describe it in the `SYSTEM` prompt.

## Something else is broken

Check the [troubleshooting table](../README.md#troubleshooting) and the
[development guide](DEVELOPMENT.md). Run `.\run.ps1 --text` to rule out the microphone, and
`python -m py_compile jarvis.py hud.py` to rule out a syntax error.
