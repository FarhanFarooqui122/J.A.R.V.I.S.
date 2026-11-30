# Models

J.A.R.V.I.S uses four local models. All of them are downloaded on first use and cached by Hugging
Face; after that the assistant runs offline.

## What runs where

| Stage | Model | Device | Notes |
| --- | --- | --- | --- |
| Wake word | openWakeWord `hey_jarvis` (ONNX) | CPU | Continuous, lightweight. |
| Speech-to-text | faster-whisper `small` | CPU, `int8` | `base` is faster and less accurate. |
| Planning | `Qwen/Qwen2.5-3B-Instruct` | GPU, 4-bit | Falls back to `Qwen/Qwen2.5-1.5B-Instruct`. |
| Speech | Kokoro (`TTS_VOICE`, default `bm_george`) | CPU | `pyttsx3` is the fallback. |

Keeping Whisper and the wake word on the CPU leaves the GPU for Qwen. That is what makes a 4 GB
card workable.

## VRAM guidance

| Card | Suggested configuration |
| --- | --- |
| 4 GB (tested: RTX 3050) | Default 3B 4-bit, Whisper `small` on CPU. |
| 6–8 GB | Default configuration; more headroom for other apps. |
| 2 GB or integrated | Set `LLM_MODEL` to the 1.5B model and close GPU-heavy apps. |
| No GPU | The 1.5B fallback runs, but replies are slower. |

If the 4-bit load fails (often a missing or mismatched `bitsandbytes`), Jarvis prints the error and
continues with the 1.5B model instead of exiting.

## Changing the models

Models are constants at the top of `jarvis.py`:

```python
WHISPER_MODEL = "small"
LLM_MODEL = "Qwen/Qwen2.5-3B-Instruct"
FALLBACK_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
TTS_VOICE = "bm_george"
```

Guidance:

- **Whisper**: `base`, `small`, `medium` and larger are valid faster-whisper sizes. Bigger is more
  accurate and slower on CPU.
- **LLM**: any Hugging Face instruct model that reliably returns a single JSON object works. The
  `SYSTEM` prompt is tuned for Qwen; other families may need prompt tweaks.
- **Voice**: Kokoro voice names such as `bm_lewis` (British male) or `am_adam` (American male).

Restart after changing a constant; nothing is hot-reloaded.

## Downloads and cache

The first launch downloads whichever models are missing. The cache is the standard Hugging Face
location:

- Windows: `%USERPROFILE%\.cache\huggingface\hub`
- Linux/macOS: `~/.cache/huggingface/hub`

Deleting a model directory forces a fresh download. To move the cache, set `HF_HOME` before
launching:

```powershell
$env:HF_HOME = "D:\models"
.\run.ps1
```

## PyTorch

PyTorch is not in `requirements.txt` because the correct wheel depends on the machine. Install the
CUDA build explicitly:

```powershell
pip install torch --index-url https://download.pytorch.org/whl/cu126
```

A CPU-only machine can install the default wheel, but expect much slower planning.

## Verifying the setup

```powershell
python doctor.py
```

The doctor reports each package, whether CUDA is visible, the detected GPU and free VRAM, and
whether `espeak-ng` is on `PATH`. It does not load the models, so it is quick.
