#!/usr/bin/env python3
"""
SquelchAI Offline Voice Copilot (Local Whisper STT -> ChromaDB RAG -> Ollama Llama -> Optional TTS).

Push-to-Talk in your terminal with 100% offline Speech-to-Text using faster-whisper.
Uses system `ffmpeg` (PulseAudio/PipeWire) or `arecord` for rock-solid Linux mic capture
without requiring PyAudio / PortAudio C headers.

Usage:
    python3 scripts/voice_copilot.py
    python3 scripts/voice_copilot.py --speak                     # Read answers aloud (piper / spd-say)
    python3 scripts/voice_copilot.py --whisper-model small.en    # Higher accuracy STT
    python3 scripts/voice_copilot.py --radio "Baofeng UV-5R"     # Filter RAG to a specific radio
    python3 scripts/voice_copilot.py --file test_question.wav    # Transcribe & answer from an audio file
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import query_rag  # noqa: E402

# Domain vocabulary prompt dramatically improves Whisper accuracy on radio terms & model names
RADIO_WHISPER_PROMPT = (
    "GMRS, FRS, MURS, FCC Part 95, Baofeng UV-5R, UV-5G Plus, Wouxun KG-935G Plus, "
    "KG-UV9G Pro, KG-1000G Plus, BTECH GMRS-PRO, GMRS-50V2, Midland MXT275, MXT575, "
    "GXT1000VP4, Radioddity GM-30, Tidradio TD-H3, Rocky Talkie, Rugged Radios GMR45, "
    "CTCSS, DCS, squelch, repeater, +5 MHz offset, 141.3 Hz travel tone, simplex, duplex, "
    "wideband, narrowband, 462.675 MHz, SWR, coax, LMR-400, NMO, CHIRP, NanoVNA, TinySA."
)


def detect_recorder() -> str:
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    if shutil.which("arecord"):
        return "arecord"
    raise RuntimeError("Neither 'ffmpeg' nor 'arecord' was found. Install ffmpeg or alsa-utils.")


def record_push_to_talk(out_wav: Path, recorder: str, audio_device: str | None = None) -> bool:
    """Record 16 kHz mono WAV until user presses Enter."""
    if recorder == "ffmpeg":
        # PipeWire/PulseAudio default capture on Linux
        inp = audio_device or "default"
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "pulse",
            "-i",
            inp,
            "-ac",
            "1",
            "-ar",
            "16000",
            str(out_wav),
        ]
    else:
        cmd = [
            "arecord",
            "-q",
            "-f",
            "S16_LE",
            "-c",
            "1",
            "-r",
            "16000",
        ]
        if audio_device:
            cmd.extend(["-D", audio_device])
        cmd.append(str(out_wav))

    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        input("  [REC] Listening... press ENTER to stop recording > ")
    except (KeyboardInterrupt, EOFError):
        proc.terminate()
        proc.wait(timeout=3)
        return False

    proc.send_signal(signal.SIGINT)
    try:
        _, stderr_bytes = proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, stderr_bytes = proc.communicate()

    if not out_wav.exists() or out_wav.stat().st_size < 1000:
        err_msg = (stderr_bytes or b"").decode("utf-8", errors="ignore").strip()
        if err_msg:
            print(f"  Recorder error: {err_msg}", file=sys.stderr)
        return False
    return True


def load_whisper_model(model_name: str, device: str, compute_type: str):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "Error: faster-whisper is not installed.\n"
            "Install voice dependencies with:\n"
            "  pip install -r requirements-voice.txt",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Loading local Whisper model '{model_name}' (device={device}, compute={compute_type})...")
    return WhisperModel(model_name, device=device, compute_type=compute_type)


def load_audio_float32(audio_path: Path, sample_rate: int = 16000):
    """Load audio into a 16 kHz mono float32 NumPy array (bypasses PyAV version incompatibilities)."""
    import numpy as np

    if audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                if wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == sample_rate:
                    pcm = wf.readframes(wf.getnframes())
                    return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
        except wave.Error:
            pass

    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required to decode non-16kHz-WAV audio files.")

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(audio_path),
        "-f",
        "s16le",
        "-acodec",
        "pcm_s16le",
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", errors="ignore").strip()
        raise RuntimeError(f"ffmpeg failed to decode audio '{audio_path}': {err}")
    return np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe_audio(model, audio_path: Path, language: str = "en") -> str:
    audio_np = load_audio_float32(audio_path, sample_rate=16000)
    segments, _info = model.transcribe(
        audio_np,
        language=language,
        beam_size=5,
        vad_filter=True,
        initial_prompt=RADIO_WHISPER_PROMPT,
    )
    text = " ".join(seg.text.strip() for seg in segments).strip()
    return text


def strip_markdown_for_speech(text: str) -> str:
    clean = re.sub(r"```[\s\S]*?```", " code block omitted. ", text)
    clean = re.sub(r"`([^`]+)`", r"\1", clean)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    clean = re.sub(r"[#*_>|]", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def speak_text(text: str, piper_model: str | None = None) -> None:
    spoken = strip_markdown_for_speech(text)
    if not spoken:
        return

    if piper_model and shutil.which("piper") and shutil.which("aplay"):
        try:
            p1 = subprocess.Popen(
                ["piper", "--model", piper_model, "--output-raw"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
            p2 = subprocess.Popen(
                ["aplay", "-q", "-r", "22050", "-f", "S16_LE", "-t", "raw", "-"],
                stdin=p1.stdout,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            assert p1.stdin is not None
            p1.stdin.write(spoken.encode("utf-8"))
            p1.stdin.close()
            p2.wait()
            p1.wait()
            return
        except OSError:
            pass

    if shutil.which("spd-say"):
        subprocess.run(["spd-say", "-w", spoken], check=False)
    elif shutil.which("espeak-ng"):
        subprocess.run(["espeak-ng", spoken], check=False)
    elif shutil.which("espeak"):
        subprocess.run(["espeak", spoken], check=False)
    else:
        print("  (TTS unavailable: install piper-tts, speech-dispatcher, or espeak-ng)", file=sys.stderr)


def collect_ollama_answer(question: str, args: argparse.Namespace) -> str:
    import json
    import requests

    hits = []
    if not args.no_rag:
        try:
            hits = query_rag.retrieve_chunks(
                query=question,
                chroma_dir=args.chroma_dir,
                collection_name=args.collection,
                ollama_host=args.ollama_host,
                embed_model=args.embed_model,
                top_k=args.top_k,
                radio_filter=args.radio,
                category_filter=args.category,
            )
        except Exception as exc:
            print(f"  [Note] RAG index not available ({exc}); falling back to direct Ollama model.\n")

    if hits:
        print("\nRetrieved Sources:")
        for idx, hit in enumerate(hits, start=1):
            meta = hit["metadata"]
            score = 1.0 - float(hit["distance"])
            print(
                f"  [{idx}] sim={score:.3f} | {meta.get('radio_model', 'General')} | "
                f"{meta.get('section_heading', '')}"
            )

    context_blocks = []
    for idx, hit in enumerate(hits, start=1):
        meta = hit["metadata"]
        header = (
            f"--- SOURCE {idx}: {meta.get('title', 'Unknown')} | "
            f"Radio: {meta.get('radio_model', 'General')} | "
            f"Section: {meta.get('section_heading', '')} ---"
        )
        context_blocks.append(f"{header}\n{hit['text']}")

    if context_blocks:
        user_prompt = (
            f"Knowledge Base Context:\n\n" + "\n\n".join(context_blocks) + f"\n\nUser Question:\n{question}"
        )
    else:
        user_prompt = question

    system_prompt = query_rag.RAG_SYSTEM_PROMPT
    if args.speak:
        system_prompt += "\nKeep the answer concise and easy to follow when read aloud over a speaker."

    payload = {
        "model": args.model,
        "stream": True,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    print(f"\nSquelchAI ({args.model}):\n" + "-" * 60)
    full_response: list[str] = []
    with requests.post(
        f"{args.ollama_host.rstrip('/')}/api/chat",
        json=payload,
        stream=True,
        timeout=180,
    ) as resp:
        if resp.status_code != 200:
            raise RuntimeError(
                f"Ollama chat error ({resp.status_code}): {resp.text}\n"
                f"Check available models with 'ollama list' or pass --model."
            )
        for line in resp.iter_lines(decode_unicode=True):
            if not line:
                continue
            data = json.loads(line)
            token = data.get("message", {}).get("content", "")
            if token:
                print(token, end="", flush=True)
                full_response.append(token)
            if data.get("done"):
                break
    print("\n")
    return "".join(full_response)


def main() -> int:
    parser = argparse.ArgumentParser(description="SquelchAI Offline Push-to-Talk Voice Copilot (Whisper + Ollama RAG).")
    parser.add_argument("--whisper-model", default=os.getenv("WHISPER_MODEL", "base.en"), help="Whisper model (tiny.en, base.en, small.en).")
    parser.add_argument("--whisper-device", default=os.getenv("WHISPER_DEVICE", "cpu"), help="Whisper device (cpu, cuda, auto).")
    parser.add_argument("--compute-type", default=os.getenv("WHISPER_COMPUTE", "int8"), help="CTranslate2 compute type (int8, float16, float32).")
    parser.add_argument("--audio-device", default=None, help="Optional PulseAudio source or ALSA device name.")
    parser.add_argument("--file", type=Path, default=None, help="Transcribe and answer from an existing audio file instead of mic.")
    parser.add_argument("--transcribe-only", action="store_true", help="Only transcribe speech to text (do not call Ollama).")
    parser.add_argument("--speak", action="store_true", help="Read answers aloud using Piper TTS or spd-say.")
    parser.add_argument("--piper-model", default=os.getenv("PIPER_MODEL"), help="Optional path to a Piper .onnx voice model.")
    parser.add_argument("--no-rag", action="store_true", help="Skip ChromaDB retrieval and query Ollama directly.")
    parser.add_argument("--radio", type=str, default=None, help="Filter RAG retrieval to a specific radio_model.")
    parser.add_argument("--category", type=str, default=None, help="Filter RAG retrieval to a specific category.")
    parser.add_argument("--top-k", type=int, default=int(os.getenv("TOP_K", "5")), help="Number of RAG chunks to retrieve.")
    parser.add_argument("--model", type=str, default=os.getenv("OLLAMA_CHAT_MODEL", "llama3.2:latest"), help="Ollama chat model.")
    parser.add_argument("--embed-model", type=str, default=os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"), help="Ollama embedding model.")
    parser.add_argument("--ollama-host", type=str, default=os.getenv("OLLAMA_HOST", "http://localhost:11434"), help="Ollama base URL.")
    parser.add_argument("--chroma-dir", type=Path, default=REPO_ROOT / os.getenv("CHROMA_DIR", "data/chroma_db"), help="ChromaDB directory.")
    parser.add_argument("--collection", type=str, default=os.getenv("CHROMA_COLLECTION", "gmrs_radio_kb"), help="ChromaDB collection.")
    args = parser.parse_args()

    whisper_model = load_whisper_model(args.whisper_model, args.whisper_device, args.compute_type)

    if args.file:
        if not args.file.exists():
            print(f"Error: Audio file not found: {args.file}", file=sys.stderr)
            return 1
        transcript = transcribe_audio(whisper_model, args.file)
        print(f"\nHeard: \"{transcript}\"")
        if args.transcribe_only or not transcript:
            return 0
        answer = collect_ollama_answer(transcript, args)
        if args.speak:
            speak_text(answer, args.piper_model)
        return 0

    recorder = detect_recorder()
    print("\nSquelchAI Offline Voice Copilot Ready")
    print(f"  STT: faster-whisper ({args.whisper_model}) | Recorder: {recorder} | LLM: {args.model}")
    print("  Press ENTER to talk, type a question manually, or type 'q' to quit.\n")

    while True:
        try:
            cmd = input("Press ENTER to Push-to-Talk (or type question / 'q') > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Voice Copilot.")
            break

        if cmd.lower() in {"q", "quit", "exit"}:
            break

        if cmd:
            transcript = cmd
        else:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = Path(tmp.name)
            try:
                ok = record_push_to_talk(tmp_path, recorder=recorder, audio_device=args.audio_device)
                if not ok:
                    print("  (No audio captured — try again.)\n")
                    continue
                print("  Transcribing locally...")
                transcript = transcribe_audio(whisper_model, tmp_path)
            finally:
                tmp_path.unlink(missing_ok=True)

            print(f"  You said: \"{transcript}\"")
            if not transcript:
                print("  (Could not detect speech — try speaking a bit closer to the mic.)\n")
                continue

        if args.transcribe_only:
            continue

        try:
            answer = collect_ollama_answer(transcript, args)
            if args.speak:
                speak_text(answer, args.piper_model)
        except Exception as exc:
            print(f"Error querying Ollama: {exc}\n", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
