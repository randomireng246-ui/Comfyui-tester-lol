"""Downloader model Civitai & Hugging Face (dengan dukungan Colab Secrets & tqdm)."""

import argparse
import os
import re
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import requests
from huggingface_hub import hf_hub_download
from tqdm.auto import tqdm

DEFAULT_COMFY_DIR = "/content/ComfyUI"


def get_secret(name: str) -> str:
    try:
        from google.colab import userdata
        return (userdata.get(name) or "").strip()
    except Exception:
        return os.environ.get(name, "").strip()


def _safe_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("_") or "model.safetensors"


def _civitai_url(url: str, api_key: str) -> str:
    parsed = urlparse(url.strip())
    qs = parse_qs(parsed.query)
    if api_key and "token" not in qs:
        qs["token"] = [api_key]
    return urlunparse(parsed._replace(query=urlencode(qs, doseq=True)))


def download_civitai(url: str, dest_dir: str, api_key: str = "") -> str:
    """Download 1 file model/LoRA dari Civitai dengan progress bar tqdm."""
    os.makedirs(dest_dir, exist_ok=True)
    key = (api_key or get_secret("CIVITAI_API_KEY")).strip()
    dl_url = _civitai_url(url, key)
    headers = {"User-Agent": "Mozilla/5.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"

    with requests.get(dl_url, headers=headers, stream=True, allow_redirects=True, timeout=60) as r:
        if r.status_code in (401, 403):
            raise PermissionError(f"Akses ditolak ({r.status_code}). Cek CIVITAI_API_KEY.")
        r.raise_for_status()
        cd = r.headers.get("Content-Disposition", "")
        m = re.search(r'filename="?([^";]+)"?', cd)
        fname = _safe_filename(m.group(1)) if m else _safe_filename(os.path.basename(urlparse(r.url).path))
        if not fname.endswith((".safetensors", ".ckpt", ".pt", ".bin")):
            fname += ".safetensors"

        target = os.path.join(dest_dir, fname)
        total = int(r.headers.get("Content-Length", 0))
        info = f" ({total / (1024**2):.1f} MB)" if total else ""
        print(f"Downloading Civitai: {fname}{info}")
        with open(target, "wb") as f, tqdm(
            total=total or None,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            desc=fname[:35],
        ) as pbar:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
        print(f"✅ Saved: {target}")
        return target


def download_hf(repo_id: str, filename: str, dest_dir: str, hf_token: str = "") -> str:
    """Download 1 file spesifik dari Hugging Face tanpa mengunduh seluruh repo."""
    os.makedirs(dest_dir, exist_ok=True)
    token = (hf_token or get_secret("HF_TOKEN")).strip() or None
    print(f"Downloading HF: {repo_id} / {filename}")
    path = hf_hub_download(
        repo_id=repo_id.strip(),
        filename=filename.strip(),
        local_dir=dest_dir,
        token=token,
    )
    print(f"✅ Saved: {path}")
    return path


def download_anima_support(comfy_dir: str = DEFAULT_COMFY_DIR, hf_token: str = "") -> dict:
    """Download komponen wajib Anima (text encoder + VAE) dari circlestone-labs/Anima."""
    te_path = download_hf(
        "circlestone-labs/Anima",
        "split_files/text_encoders/qwen_3_06b_base.safetensors",
        os.path.join(comfy_dir, "models", "text_encoders"),
        hf_token,
    )
    vae_path = download_hf(
        "circlestone-labs/Anima",
        "split_files/vae/qwen_image_vae.safetensors",
        os.path.join(comfy_dir, "models", "vae"),
        hf_token,
    )
    return {"text_encoder": te_path, "vae": vae_path}


def download_wan22_5b(comfy_dir: str = DEFAULT_COMFY_DIR, hf_token: str = "") -> str:
    """Download diffusion model Wan 2.2 TI2V-5B versi ComfyUI repack (~10 GB)."""
    return download_hf(
        "Comfy-Org/Wan_2.2_ComfyUI_Repackaged",
        "split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors",
        os.path.join(comfy_dir, "models", "diffusion_models"),
        hf_token,
    )


def _cli():
    parser = argparse.ArgumentParser(description="Downloader model untuk ComfyUI di Colab.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_civ = sub.add_parser("civitai", help="Download 1 file dari Civitai")
    p_civ.add_argument("--url", required=True)
    p_civ.add_argument("--dest", required=True, help="Subfolder model atau path absolut")
    p_civ.add_argument("--api-key", default="")

    p_hf = sub.add_parser("hf", help="Download 1 file dari Hugging Face")
    p_hf.add_argument("--repo", required=True)
    p_hf.add_argument("--filename", required=True)
    p_hf.add_argument("--dest", required=True, help="Subfolder model atau path absolut")
    p_hf.add_argument("--token", default="")

    p_an = sub.add_parser("anima-support", help="Download Qwen3 0.6B + Qwen-Image VAE untuk Anima")
    p_an.add_argument("--comfy-dir", default=DEFAULT_COMFY_DIR)
    p_an.add_argument("--token", default="")

    p_wan = sub.add_parser("wan22-5b", help="Download Wan 2.2 TI2V-5B (ComfyUI repack, ~10 GB)")
    p_wan.add_argument("--comfy-dir", default=DEFAULT_COMFY_DIR)
    p_wan.add_argument("--token", default="")

    args = parser.parse_args()
    if args.cmd == "civitai":
        dest = args.dest if os.path.isabs(args.dest) else os.path.join(DEFAULT_COMFY_DIR, "models", args.dest)
        download_civitai(args.url, dest, args.api_key)
    elif args.cmd == "hf":
        dest = args.dest if os.path.isabs(args.dest) else os.path.join(DEFAULT_COMFY_DIR, "models", args.dest)
        download_hf(args.repo, args.filename, dest, args.token)
    elif args.cmd == "anima-support":
        download_anima_support(args.comfy_dir, args.token)
    elif args.cmd == "wan22-5b":
        download_wan22_5b(args.comfy_dir, args.token)


if __name__ == "__main__":
    _cli()
