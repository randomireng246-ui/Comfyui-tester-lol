"""Entry-point 1-cell untuk Google Colab: cek instalasi, pilih model/lanjut, lalu jalankan ComfyUI."""

import argparse
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from comfy_setup import (
    DEFAULT_COMFY_DIR,
    DEFAULT_DRIVE_DIR,
    prompt_model_preset,
    setup_comfyui,
)
from launcher import prompt_mode_and_launch
from models_check import list_models


def main():
    parser = argparse.ArgumentParser(
        description="All-in-one ComfyUI Colab runner (cek otomatis, pilihan model, menu iframe/pinggy)."
    )
    parser.add_argument("--comfy-dir", default=DEFAULT_COMFY_DIR)
    parser.add_argument("--drive-dir", default=DEFAULT_DRIVE_DIR)
    parser.add_argument("--no-manager", action="store_true")
    parser.add_argument("--no-civicomfy", action="store_true")
    parser.add_argument("--no-drive", action="store_true")
    parser.add_argument("--force-setup", action="store_true", help="Paksa update/reinstall ComfyUI & pip")
    parser.add_argument(
        "--models",
        choices=["", "1", "2", "3", "4", "none", "anima", "wan22", "both"],
        default="",
        help="Pilihan model: 1/none, 2/anima, 3/wan22, 4/both (kosongkan untuk menu interaktif)",
    )
    parser.add_argument("--skip-anima", action="store_true", help="Alias lama untuk melewati Anima")
    parser.add_argument("--mode", choices=["iframe", "pinggy", ""], default="", help="Kosongkan untuk pilih di terminal")
    parser.add_argument("--port", type=int, default=8188)
    parser.add_argument("--vram-mode", choices=["default", "normalvram", "lowvram", "novram"], default="lowvram")
    parser.add_argument("--fp32-vae", action="store_true")
    parser.add_argument("--iframe-height", type=int, default=820)
    args = parser.parse_args()

    if args.skip_anima and not args.models:
        selected_models = "none"
    else:
        selected_models = prompt_model_preset(args.models, comfy_dir=args.comfy_dir)

    setup_comfyui(
        comfy_dir=args.comfy_dir,
        install_manager=not args.no_manager,
        install_civicomfy=not args.no_civicomfy,
        mount_drive=not args.no_drive,
        drive_base_dir=args.drive_dir,
        model_preset=selected_models,
        skip_setup_if_installed=not args.force_setup,
    )

    print("\n=== Model Terpasang ===")
    list_models(args.comfy_dir)

    prompt_mode_and_launch(
        comfy_dir=args.comfy_dir,
        port=args.port,
        vram_mode=args.vram_mode,
        fp32_vae=args.fp32_vae,
        iframe_height=args.iframe_height,
        mode=args.mode,
    )


if __name__ == "__main__":
    main()
