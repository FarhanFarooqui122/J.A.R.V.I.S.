# Troubleshooting

Start with the two cheap checks: the environment doctor and text mode.

```powershell
python doctor.py          # reports missing packages, espeak-ng, GPU and HUD port
.\run.ps1 --text          # bypasses wake word, mic and transcription
python -m py_compile jarvis.py hud.py
```

If `--text` works but voice does not, the problem is in the audio path. If neither works, it is in
model loading, planning, dispatch or speech.

## Wake word

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Never triggers | `WAKE_THRESHOLD` too high, wrong mic, or noisy room | Lower `WAKE_THRESHOLD` in `jarvis.py` (try `0.35`), make the right microphone the Windows default, and watch the printed scores. |
| Triggers constantly | Threshold too low or background speech | Raise `WAKE_THRESHOLD` (try `0.65`). |
| Triggers once then stops | A `SLEEP_PHRASES` match, or `ALWAYS_LISTEN = False` with a timeout | Check the console for the sleep phrase and set `ALWAYS_LISTEN = True` if you want continuous commands. |
| Works only with `--text` | Microphone permission or device selection | Settings → Privacy → Microphone → allow desktop apps, then choose the correct input device. |

Near-miss scores above `0.15` are printed, which is the quickest way to tune the threshold.

## Microphone and recording

| Symptom | Fix |
| --- | --- |
| Console shows no level | Confirm the default input in Windows sound settings and that no other app holds the device exclusively. |
| Recording cuts off immediately | The room is too quiet for calibration or the voice threshold is too high. Speak normally during the first second. |
| Recording never ends | Background noise keeps the level above the threshold; reduce noise or lower `SILENCE_SECONDS`. |
| Follow-up command missed | Speech must start within `FOLLOWUP_SECONDS` (8 s with `ALWAYS_LISTEN`, 4 s otherwise). |

## Transcription

| Symptom | Fix |
| --- | --- |
| Empty or garbled transcript | Try `WHISPER_MODEL = "small"` instead of `base`; speak closer to the mic. |
| Wrong language | Whisper auto-detects; a very short or noisy clip can misdetect. Repeat with a full sentence. |
| Very slow transcription | Whisper runs on CPU by design. A smaller model is faster; a faster CPU helps more than a GPU here. |

## Model loading and GPU

| Symptom | Fix |
| --- | --- |
| `4-bit load ... failed` | Install or upgrade `bitsandbytes` (`pip install -U bitsandbytes`). Jarvis falls back to `Qwen/Qwen2.5-1.5B-Instruct` automatically. |
| `CUDA out of memory` | Close other GPU apps or set `LLM_MODEL` to the 1.5B model. |
| First launch is very slow | Models are downloading and caching. Later launches reuse the Hugging Face cache. |
| No GPU detected | Check the NVIDIA driver; run `python -c "import torch; print(torch.cuda.is_available())"`. |

## Speech output

| Symptom | Fix |
| --- | --- |
| No sound at all | Check the Windows output device and volume; run the doctor script to confirm `sounddevice`. |
| `espeak-ng` error | Install the official Windows `.msi` from the [espeak-ng releases](https://github.com/espeak-ng/espeak-ng/releases). |
| Robotic fallback voice | Kokoro failed to import or initialise, so `pyttsx3` took over. Check the startup traceback. |
| Speech is choppy | Long replies are synthesised segment by segment; close CPU-heavy apps or switch to a smaller Whisper model. |
| Jarvis transcribes himself | The mic is stopped during speech by design; if it still happens, check for a second audio device or loopback input. |

## Actions

| Symptom | Fix |
| --- | --- |
| App not recognised | Add an alias to `APPS` at the top of `jarvis.py` and restart. |
| Window not found | Use a distinctive part of the title; add an entry to `WINDOW_ALIASES`. |
| `Unknown action` | The model named something absent from `ACTIONS` and the `SYSTEM` prompt. Check both lists match. |
| `close_window` refuses | The title matches `PROTECTED_TITLES` (PowerShell, Command Prompt, Windows Terminal, VS Code, Jarvis). This is intentional. |
| Typing goes to the wrong window | Add a `wait` action before `type_text`, or focus the target window first. |
| Instagram profile does nothing | Set `INSTAGRAM_USER` in `jarvis.py`. |

## HUD

| Symptom | Fix |
| --- | --- |
| No window | Open the `HUD: http://127.0.0.1:<port>` URL printed at startup. |
| Blank page | `hud.html` must sit next to `hud.py`. |
| No live updates | Check the browser console for `/events` errors; a proxy or extension can block SSE. |
| CPU/RAM panel empty | Install `psutil`. |
| HUD not wanted | Run with `--no-hud`. |

The HUD is covered in more depth in [HUD](HUD.md).

## Performance

| Symptom | Fix |
| --- | --- |
| Replies take too long | Use the 1.5B model, `WHISPER_MODEL = "base"`, and close GPU-heavy apps. |
| High CPU while idle | Wake-word detection runs continuously; that is expected. Use a sleep phrase or close the app when not in use. |
| High RAM | The models stay resident after loading; restart to release them. |

## When asking for help

Include:

- The output of `python doctor.py`.
- The exact command you said or typed.
- The console lines around the failure (transcript, JSON plan, traceback).
- Whether `.\run.ps1 --text` reproduces the problem.
- Windows version, Python version, GPU and VRAM.

Open a bug report with the template in `.github/ISSUE_TEMPLATE/` and remove personal information
from logs first.
