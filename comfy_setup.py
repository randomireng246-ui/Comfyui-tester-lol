"""Setup ringan ComfyUI, ComfyUI-Manager, Civicomfy, Google Drive, dan pilihan model pintar."""

import os
import shutil
import subprocess

from downloader import download_anima_support, download_wan22_5b, get_secret
from models_check import get_preset_status, is_comfy_installed

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

DEFAULT_COMFY_DIR = "/content/ComfyUI"
DEFAULT_DRIVE_DIR = "/content/drive/MyDrive/project_colab_comfy"

MODEL_SUBDIRS = (
    "checkpoints",
    "diffusion_models",
    "text_encoders",
    "vae",
    "loras",
    "controlnet",
    "upscale_models",
    "embeddings",
)

MODEL_PRESETS = {
    "1": ("none", "Tanpa tambahan", "Hanya ComfyUI + Manager + Civicomfy", "-"),
    "2": ("anima", "Anima support", "qwen_3_06b_base + qwen_image_vae", "~1,5 GB"),
    "3": ("wan22", "Wan 2.2 TI2V-5B", "wan2.2_ti2v_5B_fp16.safetensors", "~10 GB"),
    "4": ("both", "Keduanya", "Anima support + Wan 2.2 TI2V-5B", "~11,5 GB"),
}

_PRESET_ALIASES = {
    "1": "none",
    "none": "none",
    "2": "anima",
    "anima": "anima",
    "3": "wan22",
    "wan22": "wan22",
    "4": "both",
    "both": "both",
}


def resolve_model_preset(preset: str) -> str:
    """Normalisasi input pilihan model ('1'..'4' atau 'none'/'anima'/'wan22'/'both')."""
    key = (preset or "").strip().lower()
    return _PRESET_ALIASES.get(key, "")


def _status_label(preset_key: str, status: dict) -> str:
    if preset_key == "none":
        return "-"
    if preset_key == "both":
        a = status["anima"]["installed"]
        w = status["wan22"]["installed"]
        if a and w:
            return "Terpasang"
        if a or w:
            return "Sebagian"
        return "Belum"
    info = status.get(preset_key, {})
    if info.get("installed"):
        return "Terpasang"
    if info.get("present"):
        return "Sebagian"
    return "Belum"


def print_model_table(comfy_dir: str = DEFAULT_COMFY_DIR):
    """Tampilkan tabel pilihan model tambahan beserta status instalasi saat ini."""
    status = get_preset_status(comfy_dir)
    print("\n=== Pilihan Model Tambahan ===")
    print("+----+------------------+------------------------------------+----------+-----------+")
    print("| No | Pilihan          | Komponen                           | Estimasi | Status    |")
    print("+----+------------------+------------------------------------+----------+-----------+")
    for num, (code, label, desc, size) in MODEL_PRESETS.items():
        st = _status_label(code, status)
        print(f"| {num:<2} | {label:<16} | {desc:<34} | {size:<8} | {st:<9} |")
    print("+----+------------------+------------------------------------+----------+-----------+")


def prompt_model_preset(
    preset: str = "",
    default: str = "1",
    comfy_dir: str = DEFAULT_COMFY_DIR,
) -> str:
    """Cek model yang sudah terpasang; jika sudah ada, tawarkan lanjut running atau download yang belum."""
    resolved = resolve_model_preset(preset)
    if resolved:
        return resolved

    comfy_ready = is_comfy_installed(comfy_dir)
    status = get_preset_status(comfy_dir)
    anima_ok = status["anima"]["installed"]
    wan_ok = status["wan22"]["installed"]

    if comfy_ready:
        print("\n=== Status Instalasi Saat Ini ===")
        print(f"- ComfyUI          : Terpasang ({comfy_dir})")
        print(f"- Anima support    : {'Terpasang' if anima_ok else 'Belum'}")
        print(f"- Wan 2.2 TI2V-5B  : {'Terpasang' if wan_ok else 'Belum'}")

        if anima_ok and wan_ok:
            print("✅ Semua preset model sudah terpasang! Melewati download & langsung lanjut ke launcher.")
            return "none"

        options = {"1": ("none", "Langsung jalankan ComfyUI (skip setup & download)")}
        if not anima_ok:
            options["2"] = ("anima", "Download Anima support (~1,5 GB)")
        if not wan_ok:
            options["3"] = ("wan22", "Download Wan 2.2 TI2V-5B (~10 GB)")
        if not anima_ok and not wan_ok:
            options["4"] = ("both", "Download keduanya (~11,5 GB)")

        print("\nPilih tindakan:")
        for key in sorted(options.keys()):
            print(f"  [{key}] {options[key][1]}")
        choices_str = "/".join(sorted(options.keys()))
        try:
            raw = input(f"Masukkan pilihan [{choices_str}] (default 1): ").strip()
        except EOFError:
            raw = "1"
        if not raw:
            raw = "1"
        if raw in options:
            return options[raw][0]
        print(f"Pilihan '{raw}' tidak tersedia, langsung lanjut menjalankan ComfyUI.")
        return "none"

    print_model_table(comfy_dir)
    try:
        raw = input(f"Masukkan pilihan [1/2/3/4] (default {default}): ").strip()
    except EOFError:
        raw = default
    if not raw:
        raw = default

    resolved = resolve_model_preset(raw)
    if not resolved:
        print(f"Pilihan '{raw}' tidak dikenal, menggunakan default [{default}].")
        resolved = resolve_model_preset(default)
    return resolved


def export_colab_secrets_to_env():
    """Ekspor HF_TOKEN ke environment server agar terbaca oleh Civicomfy & huggingface_hub."""
    hf_tok = get_secret("HF_TOKEN")
    if hf_tok and not os.environ.get("HF_TOKEN"):
        os.environ["HF_TOKEN"] = hf_tok
        print("Info: HF_TOKEN dari Colab Secrets dimuat ke environment.")


def _clone_or_update(repo_url: str, dest_dir: str, label: str):
    if not os.path.isdir(dest_dir):
        print(f"Installing {label}...")
        subprocess.run(["git", "clone", "--depth", "1", repo_url, dest_dir], check=True)
    else:
        print(f"{label} already exists, pulling latest...")
        subprocess.run(["git", "-C", dest_dir, "pull", "--ff-only"], check=False)

    req_file = os.path.join(dest_dir, "requirements.txt")
    if os.path.isfile(req_file):
        subprocess.run(["pip", "install", "-q", "-r", req_file], check=False)


def download_missing_presets(
    comfy_dir: str = DEFAULT_COMFY_DIR,
    download_anima: bool = False,
    download_wan22: bool = False,
):
    """Unduh preset yang diminta hanya jika belum terpasang di ComfyUI/models."""
    status = get_preset_status(comfy_dir)

    if download_anima:
        if status["anima"]["installed"]:
            print("⏭️  Anima support sudah terpasang, skip download.")
        else:
            print("\n=== Download komponen wajib Anima (Qwen3 0.6B + Qwen-Image VAE) ===")
            download_anima_support(comfy_dir=comfy_dir)

    if download_wan22:
        if status["wan22"]["installed"]:
            print("⏭️  Wan 2.2 TI2V-5B sudah terpasang, skip download.")
        else:
            print("\n=== Download Wan 2.2 TI2V-5B (ComfyUI repack, ~10 GB) ===")
            download_wan22_5b(comfy_dir=comfy_dir)

    if not download_anima and not download_wan22:
        print("\nInfo: Tidak ada model tambahan yang diunduh.")


def setup_comfyui(
    comfy_dir: str = DEFAULT_COMFY_DIR,
    install_manager: bool = True,
    install_civicomfy: bool = True,
    mount_drive: bool = True,
    drive_base_dir: str = DEFAULT_DRIVE_DIR,
    download_anima: bool = True,
    download_wan22: bool = False,
    model_preset: str = "",
    skip_setup_if_installed: bool = False,
) -> str:
    """Install/update ComfyUI, Manager, Civicomfy, link Drive, dan model tambahan yang belum ada."""
    resolved = resolve_model_preset(model_preset)
    if resolved == "none":
        download_anima, download_wan22 = False, False
    elif resolved == "anima":
        download_anima, download_wan22 = True, False
    elif resolved == "wan22":
        download_anima, download_wan22 = False, True
    elif resolved == "both":
        download_anima, download_wan22 = True, True

    export_colab_secrets_to_env()

    if skip_setup_if_installed and is_comfy_installed(comfy_dir):
        print(f"✅ ComfyUI sudah terpasang di {comfy_dir}, melewati clone/update & pip install.")
        download_missing_presets(comfy_dir=comfy_dir, download_anima=download_anima, download_wan22=download_wan22)
        return comfy_dir

    print("=== Checking GPU ===")
    subprocess.run(["nvidia-smi"], check=False)

    if mount_drive:
        try:
            from google.colab import drive
            drive.mount("/content/drive")
            print(f"Google Drive mounted: {drive_base_dir}")
        except Exception as e:
            print(f"Drive mount skipped: {e}")
            mount_drive = False

    if not os.path.isdir(comfy_dir):
        print("Cloning ComfyUI...")
        subprocess.run(
            ["git", "clone", "--depth", "1", "https://github.com/comfyanonymous/ComfyUI.git", comfy_dir],
            check=True,
        )
    else:
        print("ComfyUI already exists, pulling latest...")
        subprocess.run(["git", "-C", comfy_dir, "pull", "--ff-only"], check=False)

    print("Installing ComfyUI Python requirements...")
    subprocess.run(["pip", "install", "-q", "-r", os.path.join(comfy_dir, "requirements.txt")], check=True)
    subprocess.run(
        ["pip", "install", "-q", "tqdm", "requests", "markdown-it-py", "huggingface_hub>=0.25.0,<2.0"],
        check=True,
    )

    if install_manager:
        _clone_or_update(
            "https://github.com/ltdrdata/ComfyUI-Manager.git",
            os.path.join(comfy_dir, "custom_nodes", "ComfyUI-Manager"),
            "ComfyUI-Manager",
        )

    if install_civicomfy:
        _clone_or_update(
            "https://github.com/MoonGoblinDev/Civicomfy.git",
            os.path.join(comfy_dir, "custom_nodes", "Civicomfy"),
            "Civicomfy (Civitai + HF Downloader UI)",
        )

    for sub in MODEL_SUBDIRS:
        os.makedirs(os.path.join(comfy_dir, "models", sub), exist_ok=True)

    if mount_drive:
        for folder in ("output", "user/default/workflows"):
            drive_path = os.path.join(drive_base_dir, folder)
            local_path = os.path.join(comfy_dir, folder)
            os.makedirs(drive_path, exist_ok=True)
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            if os.path.islink(local_path):
                os.unlink(local_path)
            elif os.path.isdir(local_path):
                shutil.rmtree(local_path)
            os.symlink(drive_path, local_path)
            print(f"Linked {local_path} -> {drive_path}")

    download_missing_presets(comfy_dir=comfy_dir, download_anima=download_anima, download_wan22=download_wan22)

    print("\n✅ Setup selesai!")
    return comfy_dir


if __name__ == "__main__":
    selected = prompt_model_preset()
    setup_comfyui(model_preset=selected, skip_setup_if_installed=True)
