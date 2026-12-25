"""Utilitas menampilkan daftar & status model yang terpasang di ComfyUI/models."""

import os

DEFAULT_COMFY_DIR = "/content/ComfyUI"
MODEL_FOLDERS = (
    "checkpoints",
    "diffusion_models",
    "text_encoders",
    "vae",
    "loras",
    "controlnet",
    "upscale_models",
    "embeddings",
)

PRESET_REQUIRED_FILES = {
    "anima": (
        ("text_encoders", "qwen_3_06b_base.safetensors"),
        ("vae", "qwen_image_vae.safetensors"),
    ),
    "wan22": (
        ("diffusion_models", "wan2.2_ti2v_5B_fp16.safetensors"),
    ),
}


def is_comfy_installed(comfy_dir: str = DEFAULT_COMFY_DIR) -> bool:
    """Cek apakah ComfyUI sudah terpasang (main.py tersedia)."""
    return os.path.isfile(os.path.join(comfy_dir, "main.py"))


def find_model_file(comfy_dir: str, subfolder: str, filename: str) -> str:
    """Cari file model secara rekursif di ComfyUI/models/<subfolder> (ukuran > 0 byte)."""
    folder = os.path.join(comfy_dir, "models", subfolder)
    if not os.path.isdir(folder):
        return ""
    for root, _, fnames in os.walk(folder):
        if filename in fnames:
            full = os.path.join(root, filename)
            try:
                if os.path.getsize(full) > 0:
                    return full
            except OSError:
                continue
    return ""


def get_preset_status(comfy_dir: str = DEFAULT_COMFY_DIR) -> dict:
    """Kembalikan status instalasi tiap preset model (anima, wan22)."""
    status = {}
    for preset, items in PRESET_REQUIRED_FILES.items():
        present = []
        missing = []
        for subfolder, filename in items:
            found = find_model_file(comfy_dir, subfolder, filename)
            if found:
                present.append(filename)
            else:
                missing.append(filename)
        status[preset] = {
            "installed": len(missing) == 0,
            "present": present,
            "missing": missing,
        }
    return status


def list_models(comfy_dir: str = DEFAULT_COMFY_DIR) -> dict:
    """Print dan kembalikan dict daftar file model beserta ukurannya (MB)."""
    models_root = os.path.join(comfy_dir, "models")
    summary = {}
    for sub in MODEL_FOLDERS:
        folder = os.path.join(models_root, sub)
        if not os.path.isdir(folder):
            continue
        files = []
        for root, _, fnames in os.walk(folder):
            for fname in fnames:
                if fname.endswith((".safetensors", ".ckpt", ".pt", ".bin", ".pth")):
                    full = os.path.join(root, fname)
                    rel = os.path.relpath(full, folder)
                    size_mb = os.path.getsize(full) / (1024**2)
                    files.append((rel, round(size_mb, 1)))
        files.sort()
        summary[sub] = files
        print(f"[{sub}] ({len(files)} file)")
        for rel, size_mb in files:
            print(f"  - {rel} ({size_mb:.1f} MB)")
    return summary


if __name__ == "__main__":
    list_models()
