"""Launcher ComfyUI untuk Google Colab — mode Iframe (CSS Maximize) dan Pinggy."""

import argparse
import os
import re
import shutil
import socket
import subprocess
import threading
import time

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

DEFAULT_COMFY_DIR = "/content/ComfyUI"


def _cleanup_processes():
    subprocess.run(["pkill", "-f", "python3 main.py --listen"], check=False)
    subprocess.run(["pkill", "-f", "pinggy.io"], check=False)
    time.sleep(1)


def _start_comfy(
    comfy_dir: str = DEFAULT_COMFY_DIR,
    port: int = 8188,
    vram_mode: str = "lowvram",
    fp32_vae: bool = False,
) -> subprocess.Popen:
    args = ["python3", "main.py", "--listen", "127.0.0.1", "--port", str(port), "--enable-cors-header"]
    if vram_mode != "default":
        args.append(f"--{vram_mode}")
    if fp32_vae:
        args.append("--fp32-vae")

    print("Starting ComfyUI:", " ".join(args))
    proc = subprocess.Popen(
        args,
        cwd=comfy_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    def _stream():
        for line in proc.stdout:
            print("[ComfyUI]", line, end="")

    threading.Thread(target=_stream, daemon=True).start()

    print(f"Menunggu ComfyUI siap di port {port}...")
    for _ in range(180):
        if proc.poll() is not None:
            raise RuntimeError(f"ComfyUI berhenti sebelum siap (exit code {proc.returncode}).")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                print("✅ ComfyUI siap!")
                return proc
        except OSError:
            time.sleep(1)

    proc.terminate()
    raise TimeoutError(f"ComfyUI tidak merespons di port {port} dalam 180 detik.")


def launch_iframe(
    comfy_dir: str = DEFAULT_COMFY_DIR,
    port: int = 8188,
    vram_mode: str = "lowvram",
    fp32_vae: bool = False,
    iframe_height: int = 820,
):
    """Jalankan ComfyUI di dalam iframe Colab dengan toolbar Refresh & CSS Maximize."""
    from google.colab.output import eval_js
    from IPython.display import HTML, display

    _cleanup_processes()
    comfy_proc = _start_comfy(comfy_dir, port, vram_mode, fp32_vae)
    proxy_url = eval_js(f"google.colab.kernel.proxyPort({port})")

    display(HTML(f"""
<div id="comfy-wrap" style="border:1px solid #444;border-radius:8px;overflow:hidden;background:#111;margin-top:8px;">
  <div id="comfy-bar" style="display:flex;align-items:center;justify-content:space-between;padding:8px 12px;background:#1f2937;color:#f3f4f6;font-family:sans-serif;font-size:13px;">
    <span><strong>ComfyUI</strong> — Iframe Mode</span>
    <div style="display:flex;gap:6px;align-items:center;">
      <button onclick="document.getElementById('comfy-frame').style.height='800px'"
              style="padding:5px 9px;background:#374151;color:#fff;border:none;border-radius:5px;cursor:pointer;font-size:12px;">800px</button>
      <button onclick="document.getElementById('comfy-frame').style.height='1100px'"
              style="padding:5px 9px;background:#374151;color:#fff;border:none;border-radius:5px;cursor:pointer;font-size:12px;">1100px</button>
      <button onclick="document.getElementById('comfy-frame').src='{proxy_url}'"
              style="padding:5px 10px;background:#374151;color:#fff;border:none;border-radius:5px;cursor:pointer;font-weight:600;font-size:12px;">
        ↻ Refresh
      </button>
      <button id="comfy-fs-btn" onclick="(function(){{
        const w = document.getElementById('comfy-wrap');
        const f = document.getElementById('comfy-frame');
        const b = document.getElementById('comfy-fs-btn');
        const isMax = w.dataset.max === '1';
        if (!isMax) {{
          w.dataset.max = '1';
          w.style.position = 'fixed';
          w.style.inset = '0';
          w.style.width = '100vw';
          w.style.height = '100vh';
          w.style.zIndex = '999999';
          w.style.margin = '0';
          w.style.borderRadius = '0';
          f.style.height = 'calc(100vh - 44px)';
          b.textContent = '✕ Kecilkan';
          b.style.background = '#dc2626';
        }} else {{
          w.dataset.max = '0';
          w.style.position = 'static';
          w.style.width = 'auto';
          w.style.height = 'auto';
          w.style.zIndex = 'auto';
          w.style.marginTop = '8px';
          w.style.borderRadius = '8px';
          f.style.height = '{int(iframe_height)}px';
          b.textContent = '⛶ Maximize';
          b.style.background = '#2563eb';
        }}
      }})()"
              style="padding:5px 12px;background:#2563eb;color:#fff;border:none;border-radius:5px;cursor:pointer;font-weight:600;font-size:12px;">
        ⛶ Maximize
      </button>
    </div>
  </div>
  <iframe id="comfy-frame" src="{proxy_url}"
          style="width:100%;height:{int(iframe_height)}px;border:0;background:#111;"
          allow="clipboard-read; clipboard-write"></iframe>
</div>"""))

    try:
        while comfy_proc.poll() is None:
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nMenghentikan ComfyUI...")
    finally:
        if comfy_proc.poll() is None:
            comfy_proc.terminate()


def launch_pinggy(
    comfy_dir: str = DEFAULT_COMFY_DIR,
    port: int = 8188,
    vram_mode: str = "lowvram",
    fp32_vae: bool = False,
):
    """Jalankan ComfyUI + SSH tunnel Pinggy (port 443) untuk akses link di tab baru."""
    if not shutil.which("ssh"):
        subprocess.run(
            ["bash", "-c", "apt-get -qq update && apt-get -qq install -y openssh-client > /dev/null"],
            check=False,
        )

    _cleanup_processes()
    comfy_proc = _start_comfy(comfy_dir, port, vram_mode, fp32_vae)

    print("Membuka Pinggy SSH tunnel (port 443)...")
    pinggy_proc = subprocess.Popen(
        [
            "ssh",
            "-p", "443",
            "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            "-o", "ServerAliveInterval=30",
            "-o", "ExitOnForwardFailure=yes",
            "-o", "BatchMode=yes",
            f"-R0:127.0.0.1:{port}",
            "free.pinggy.io",
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    url_found = False
    ansi_re = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
    url_re = re.compile(r"https://(?!dashboard\.)[a-zA-Z0-9.-]+\.(?:pinggy-free\.link|pinggy\.link|pinggy\.net)")

    try:
        for line in pinggy_proc.stdout:
            clean = ansi_re.sub("", line).strip()
            if not clean:
                continue
            m = url_re.search(clean)
            if m and not url_found:
                url_found = True
                print("\n" + "=" * 60)
                print("🚀 BUKA COMFYUI DI LINK PINGGY:")
                print("   ", m.group(0))
                print("   (Catatan: hindari API key Civitai izin Spend Buzz di link publik)")
                print("=" * 60 + "\n")
            elif not url_found or "failed" in clean.lower() or "error" in clean.lower():
                if not clean.startswith("RB:"):
                    print("[Pinggy]", clean)
    except KeyboardInterrupt:
        print("\nMenghentikan ComfyUI & Pinggy...")
    finally:
        if pinggy_proc.poll() is None:
            pinggy_proc.terminate()
        if comfy_proc.poll() is None:
            comfy_proc.terminate()


def prompt_mode_and_launch(
    comfy_dir: str = DEFAULT_COMFY_DIR,
    port: int = 8188,
    vram_mode: str = "lowvram",
    fp32_vae: bool = False,
    iframe_height: int = 820,
    mode: str = "",
):
    """Tampilkan menu interaktif di terminal untuk memilih iframe atau pinggy."""
    choice = (mode or "").strip().lower()
    if choice not in ("iframe", "pinggy"):
        print("\n" + "=" * 50)
        print("Pilih mode akses ComfyUI:")
        print("  [1] iframe  — tampil langsung di Colab (CSS Maximize)")
        print("  [2] pinggy  — link publik SSH port 443 (tab baru)")
        print("=" * 50)
        while True:
            raw = input("Masukkan pilihan [1/2] (default 1): ").strip().lower()
            if raw in ("", "1", "iframe"):
                choice = "iframe"
                break
            if raw in ("2", "pinggy"):
                choice = "pinggy"
                break
            print("Pilihan tidak valid. Ketik 1 atau 2.")

    if choice == "iframe":
        launch_iframe(comfy_dir, port, vram_mode, fp32_vae, iframe_height)
    else:
        launch_pinggy(comfy_dir, port, vram_mode, fp32_vae)


def _cli():
    parser = argparse.ArgumentParser(description="Launcher ComfyUI untuk Google Colab.")
    parser.add_argument("--mode", choices=["iframe", "pinggy", ""], default="")
    parser.add_argument("--comfy-dir", default=DEFAULT_COMFY_DIR)
    parser.add_argument("--port", type=int, default=8188)
    parser.add_argument("--vram-mode", choices=["default", "normalvram", "lowvram", "novram"], default="lowvram")
    parser.add_argument("--fp32-vae", action="store_true")
    parser.add_argument("--iframe-height", type=int, default=820)
    args = parser.parse_args()

    prompt_mode_and_launch(
        comfy_dir=args.comfy_dir,
        port=args.port,
        vram_mode=args.vram_mode,
        fp32_vae=args.fp32_vae,
        iframe_height=args.iframe_height,
        mode=args.mode,
    )


if __name__ == "__main__":
    _cli()
