# ComfyUI Tester (Colab)

Script buat jalanin ComfyUI di Google Colab T4 cukup dari 1 cell. Udah termasuk ComfyUI-Manager, Civicomfy, link ke Google Drive, dan pilihan akses via iframe atau Pinggy.

## Cara Pakai di Colab

Set runtime ke **T4 GPU**, lalu jalankan cell ini:

```python
REPO_URL = "https://github.com/randomireng246-ui/Comfyui-tester-lol.git"
REPO_DIR = "/content/comfy_scripts"

!rm -rf {REPO_DIR}
!git clone --depth 1 {REPO_URL} {REPO_DIR}
%run {REPO_DIR}/run.py
```

Pakai `%run`, jangan `!python3`, supaya mode `iframe` bisa langsung muncul di output Colab.

Saat dijalankan, bakal muncul pilihan:
1. **Paket model tambahan** (kalau sudah ada, otomatis di-skip):
   - `1` — tanpa tambahan (default)
   - `2` — Anima support (`qwen_3_06b_base.safetensors` + `qwen_image_vae.safetensors`, ~1,5 GB)
   - `3` — Wan 2.2 TI2V-5B (`wan2.2_ti2v_5B_fp16.safetensors`, ~10 GB)
   - `4` — keduanya (~11,5 GB)
2. **Mode akses**:
   - `1` — `iframe` (langsung di Colab, ada tombol ukuran & maximize)
   - `2` — `pinggy` (link publik lewat SSH port 443)

Kalau ComfyUI sudah pernah terpasang, proses clone/install bakal dilewati.

## Flag Opsional

Bisa ditambah setelah `run.py` kalau mau langsung skip menu:

- `--models 1|2|3|4` (atau `none`, `anima`, `wan22`, `both`)
- `--mode iframe|pinggy`
- `--force-setup` — paksa reinstall/update
- `--no-drive` — tanpa mount Google Drive
- `--no-civicomfy` — tanpa Civicomfy
- `--no-manager` — tanpa ComfyUI-Manager

Contoh:

```python
%run {REPO_DIR}/run.py --models 2 --mode iframe
```

## Secrets (Opsional)

Tambahkan di menu **Secrets** Colab dan nyalakan akses notebook:

- `HF_TOKEN` — untuk download dari Hugging Face (termasuk lewat Civicomfy)
- `CIVITAI_API_KEY` — untuk CLI `downloader.py`

## File

- `run.py` — entry point 1-cell
- `comfy_setup.py` — setup ComfyUI, Manager, Civicomfy, dan symlink Drive (`MyDrive/project_colab_comfy`)
- `downloader.py` — downloader Civitai/Hugging Face (bisa dipakai manual juga, misal `!python3 /content/comfy_scripts/downloader.py wan22-5b`)
- `models_check.py` — cek file model yang sudah terpasang
- `launcher.py` — jalankan server (`--lowvram`) dan buka via iframe atau Pinggy
- `PROGRESS.md` — catatan progres

## Catatan

ComfyUI dan Civicomfy tidak pakai login bawaan. Kalau pakai link publik dari Pinggy, pakai API key Civitai yang izinnya **download models** saja (tanpa izin spend Buzz).
