import os
import re
import subprocess
import tempfile
import time
import wave
from pathlib import Path

import gradio as gr
import numpy as np

ROOT = Path(__file__).resolve().parent
SCENE = ROOT / "scene.py"

def make_soundtrack(path: Path, duration: float = 12.0):
    sr = 44100
    n = int(sr * duration)
    t = np.arange(n, dtype=np.float32) / sr
    rng = np.random.default_rng(23)
    # Low cinematic drone with a slow pulse.
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * 0.22 * t)
    bass = 0.13 * np.sin(2 * np.pi * 48 * t) + 0.055 * np.sin(2 * np.pi * 73 * t)
    pad = 0.035 * np.sin(2 * np.pi * (110 + 3 * np.sin(2 * np.pi * 0.08 * t)) * t)
    audio = (bass * pulse + pad).astype(np.float32)

    # Designed cinematic impacts / whooshes at key action beats.
    for at, strength in [(3.7, 0.85), (5.1, 1.0), (7.2, 0.72), (9.3, 0.9)]:
        start = int(at * sr)
        length = min(int(0.65 * sr), n - start)
        if length <= 0:
            continue
        x = np.arange(length, dtype=np.float32) / sr
        noise = rng.normal(0, 1, length).astype(np.float32)
        envelope = np.exp(-x * 7.5)
        thump = np.sin(2 * np.pi * (62 - 28 * x) * x)
        audio[start:start+length] += strength * (0.23 * noise * envelope + 0.45 * thump * envelope)

    # Short rising whooshes before two impacts.
    for at in [3.25, 6.75]:
        start = int(at * sr)
        length = min(int(0.55 * sr), n - start)
        x = np.arange(length, dtype=np.float32) / sr
        noise = rng.normal(0, 1, length).astype(np.float32)
        env = (x / max(x.max(), 1e-5)) ** 1.7
        audio[start:start+length] += 0.09 * noise * env

    # Gentle fade-in/out and safe peak.
    fade = int(0.4 * sr)
    audio[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
    audio[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    peak = max(float(np.max(np.abs(audio))), 1e-6)
    audio = np.clip(audio / max(1.0, peak / 0.88), -1, 1)
    stereo = np.stack([audio, audio], axis=1)
    pcm = (stereo * 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

def render_movie(progress=gr.Progress()):
    work = Path(tempfile.mkdtemp(prefix="action-cinema-"))
    silent = work / "silent.mp4"
    soundtrack = work / "cinematic_audio.wav"
    final = work / "THE_HERO_RESCUE_12s.mp4"
    env = os.environ.copy()
    env["ACTION_CINEMA_OUT"] = str(silent)
    env["ACTION_CINEMA_RES_PERCENT"] = "67"
    progress(0.04, desc="Preparing the 3D scene")
    cmd = ["blender", "-b", "--python", str(SCENE)]
    try:
        progress(0.08, desc="Rendering 3D frames with Blender (this may take time on free CPU)")
        process = subprocess.Popen(
            cmd, cwd=str(ROOT), env=env, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            bufsize=1
        )
        log_tail = []
        for line in process.stdout:
            log_tail.append(line.rstrip())
            if len(log_tail) > 80:
                log_tail.pop(0)
            match = re.search(r"Fra:\\s*(\\d+)", line)
            if match:
                frame = min(288, int(match.group(1)))
                progress(0.08 + 0.78 * frame / 288, desc=f"Rendering frame {frame}/288")
        return_code = process.wait(timeout=60 * 60)
        if return_code != 0 or not silent.exists():
            raise RuntimeError("Blender render failed. Log:\\n" + "\\n".join(log_tail[-45:]))
        progress(0.88, desc="Creating cinematic soundtrack")
        make_soundtrack(soundtrack)
        progress(0.94, desc="Combining video and sound")
        subprocess.run([
            "ffmpeg", "-y", "-i", str(silent), "-i", str(soundtrack),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
        progress(1.0, desc="Finished")
        return str(final), str(final), "ভিডিও তৈরি সম্পন্ন হয়েছে। Preview দেখুন অথবা MP4 ডাউনলোড করুন।"
    except subprocess.TimeoutExpired:
        return None, None, "রেন্ডার ৬০ মিনিটের সময়সীমা অতিক্রম করেছে। ফ্রি CPU পরিবেশে রেন্ডার সীমাবদ্ধ হতে পারে।"
    except Exception as exc:
        return None, None, f"রেন্ডার ব্যর্থ হয়েছে: {exc}"

with gr.Blocks(title="ACTION CINEMA | 3D Video Renderer", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        "# 🎬 ACTION CINEMA\n"
        "### 3D action short film renderer\n"
        "১২ সেকেন্ডের 9:16 অ্যাকশন দৃশ্য। Blender দিয়ে ভিডিও তৈরি হবে এবং শেষে সাউন্ড যুক্ত হবে।"
    )
    with gr.Row():
        render_btn = gr.Button("▶ Render Video", variant="primary", size="lg")
    status = gr.Markdown("**প্রস্তুত।** Render Video চাপলে রেন্ডার শুরু হবে। ফ্রি CPU-তে সময় লাগতে পারে।")
    preview = gr.Video(label="ভিডিও Preview", autoplay=False)
    download = gr.File(label="MP4 Download")
    render_btn.click(
        fn=render_movie,
        inputs=[],
        outputs=[preview, download, status],
        concurrency_limit=1
    )
    gr.Markdown(
        "---\n"
        "**নোট:** এটি প্রাথমিক ক্লাউড রেন্ডার পরীক্ষামূলক সংস্করণ। ফ্রি CPU-তে গতি ও রেন্ডার-সীমা থাকতে পারে। "
        "বর্তমান চরিত্রগুলো procedural 3D model; photorealistic human model নয়।"
    )

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch(server_name="0.0.0.0", server_port=7860)
