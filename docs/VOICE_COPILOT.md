# SquelchAI Offline Voice Copilot (Local Whisper STT + Ollama RAG)

Talk to **SquelchAI** hands-free with **100% offline Speech-to-Text** powered by [`faster-whisper`](https://github.com/SYSTRAN/faster-whisper) (CTranslate2 `int8` quantized for fast CPU inference on laptops, Raspberry Pi 5, or NVIDIA Jetson).

---

## 1. Install Voice Dependencies

Activate your virtual environment and install both core and voice requirements:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-voice.txt
```

Make sure `ffmpeg` (or `arecord` from `alsa-utils`) is installed on Linux:
```bash
which ffmpeg arecord
```

---

## 2. Run the Push-to-Talk Voice Copilot

```bash
# Default: Push-to-Talk voice input + text output
python3 scripts/voice_copilot.py

# Speak answers back aloud (uses Piper neural TTS if configured, or system spd-say/espeak-ng)
python3 scripts/voice_copilot.py --speak

# Filter answers to a specific radio
python3 scripts/voice_copilot.py --radio "Baofeng UV-5R"

# Use a specific local Ollama model
python3 scripts/voice_copilot.py --model llama3.2:latest
```

### Controls
- Press **Enter** to start recording from your microphone.
- Speak your radio question (e.g., *"What is the max power on GMRS channel 12 vs channel 20?"*).
- Press **Enter** again to stop recording and transcribe locally.
- You can also type a question directly at the prompt, or type `q` to exit.

---

## 3. Choosing a Whisper Model Size

`faster-whisper` automatically downloads the chosen model once into your local Hugging Face cache (`~/.cache/huggingface/hub/`), and runs **100% offline** afterward:

| Model | Disk Size | CPU Speed | Best For |
| --- | --- | --- | --- |
| `tiny.en` | ~75 MB | Very fast | Raspberry Pi / low-power field box |
| `base.en` *(default)* | ~145 MB | Fast | Everyday laptop / truck mini-PC |
| `small.en` | ~480 MB | Moderate | Noisy truck cabs / highest radio jargon accuracy |

> **Radio Jargon Boost**: `scripts/voice_copilot.py` automatically seeds Whisper with a GMRS/RF vocabulary prompt (`Baofeng UV-5R`, `Wouxun`, `CTCSS`, `DCS`, `squelch`, `141.3 Hz`, `LMR-400`, `CHIRP`, etc.) so radio terms transcribe cleanly without internet.

---

## 4. Optional: Neural Offline Text-to-Speech (Piper)

By default, `--speak` uses Ubuntu's built-in `spd-say` (or `espeak-ng`). For a much more natural offline voice:

```bash
pip install piper-tts
# Download an English Piper voice (.onnx + .onnx.json) from https://github.com/rhasspy/piper
python3 scripts/voice_copilot.py --speak --piper-model /path/to/en_US-lessac-medium.onnx
```
