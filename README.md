# Project Colab Comfy — Modular Scripts (GitHub-Ready)

Kumpulan script Python modular untuk menjalankan **ComfyUI** ringan di **Google Colab T4** hanya dengan **1 cell** — dilengkapi **Civicomfy** (Civitai + HF downloader di dalam UI), **tabel pilihan model interaktif** sebelum instalasi, dan **menu terminal** untuk memilih mode **Iframe** atau **Pinggy**.

## Fitur Utama
- **1-Cell Runner (`run.py`)**: menyatukan seluruh alur (pilih model → setup → ComfyUI-Manager → Civicomfy → cek model → menu `iframe`/`pinggy`).
- **Cek Otomatis & Skip Download Ulang (`models_check.py`, `comfy_setup.py`)**: jika ComfyUI sudah pernah terpasang, script otomatis melewati clone/pip install dan langsung menawarkan opsi **lanjut jalankan ComfyUI** atau **download preset yang belum ada saja** (jika Wan sudah ada, tidak akan diunduh ulang, begitu pula Anima).
- **Tabel Pilihan Model (`comfy_setup.py`)**: pada run pertama, tampilkan tabel paket model tambahan lengkap dengan kolom status:
  | No | Pilihan | Komponen | Estimasi |
  |---|---|---|---|
  | 1 | Tanpa tambahan | Hanya ComfyUI + Manager + Civicomfy | - |
  | 2 | Anima support | `qwen_3_06b_base.safetensors` + `qwen_image_vae.safetensors` | ~1,5 GB |
  | 3 | Wan 2.2 TI2V-5B | `wan2.2_ti2v_5B_fp16.safetensors` | ~10 GB |
  | 4 | Keduanya | Anima support + Wan 2.2 TI2V-5B | ~11,5 GB |
- **Civicomfy Terintegrasi**: download model Civitai & Hugging Face langsung dari toolbar atas ComfyUI (`MoonGoblinDev/Civicomfy`).
- **Optimasi VRAM T4**: menyetel `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` dan default `--lowvram`.
- **Integrasi Google Drive & Secrets**: symlink otomatis `output` dan `user/default/workflows` ke `/content/drive/MyDrive/project_colab_comfy`, serta ekspor `HF_TOKEN` dari Colab Secrets ke environment server.
- **Downloader CLI (`downloader.py`)**: mendukung unduhan Civitai (`tqdm` live progress bar + `CIVITAI_API_KEY`) dan Hugging Face (`hf_hub_download` + `HF_TOKEN`), termasuk preset `anima-support` dan `wan22-5b`.
- **Launcher Interaktif (`launcher.py`)**: membersihkan sisa proses lama, polling socket port `8188`, lalu menyediakan dua mode akses:
  - **`[1] iframe`** — tampil langsung di Colab dengan toolbar `800px` / `1100px` / `↻ Refresh` / `⛶ Maximize` (CSS).
  - **`[2] pinggy`** — link publik SSH tunnel `free.pinggy.io` lewat port `443` (tab baru).

## Struktur Folder
- `run.py` — entry-point 1-cell Colab.
- `comfy_setup.py` — instalasi/update ComfyUI, `ComfyUI-Manager`, `Civicomfy`, symlink Google Drive, dan tabel pilihan model tambahan.
- `downloader.py` — downloader model Civitai & Hugging Face (CLI & modul).
- `models_check.py` — menampilkan daftar & ukuran model terpasang di `ComfyUI/models/`.
- `launcher.py` — launcher ComfyUI dengan menu interaktif mode `iframe` / `pinggy`.
- `PROGRESS.md` — catatan progres, masalah yang sudah teratasi, dan rencana pengembangan.
- `requirements.txt` & `.gitignore` — file pendukung repository GitHub.

## 1. Siapkan Colab Secrets (Opsional)
Di Google Colab, buka ikon **kunci (Secrets)** di kiri lalu tambahkan (dan nyalakan **Notebook access**):
- `HF_TOKEN` — otomatis diekspor ke environment server agar terbaca oleh **Civicomfy** & downloader Hugging Face.
- `CIVITAI_API_KEY` — untuk CLI/fungsi `downloader.py` *(untuk Civicomfy UI, bisa diisi di menu **Accounts** di dalam Civicomfy dengan izin **download models** saja, tanpa spend Buzz)*.

## 2. Jalankan di Google Colab (Cukup 1 Cell!)
Pilih **Runtime → Change runtime type → T4 GPU**, lalu paste dan jalankan **1 cell ini saja**:

```python
REPO_URL = "https://github.com/randomireng246-ui/Comfyui-tester-lol.git"
REPO_DIR = "/content/comfy_scripts"

!rm -rf {REPO_DIR}
!git clone --depth 1 {REPO_URL} {REPO_DIR}
%run {REPO_DIR}/run.py
```

### Apa yang Terjadi Saat Cell Berjalan
1. Muncul **tabel pilihan model tambahan** (`1` tanpa tambahan, `2` Anima, `3` Wan 2.2 TI2V-5B, `4` keduanya; default `1`).
2. Setup ringan ComfyUI + **ComfyUI-Manager** + **Civicomfy** + link Google Drive (`output` & `user/default/workflows`).
3. Mengunduh model tambahan sesuai pilihanmu (bila memilih `2`, `3`, atau `4`).
4. Menampilkan daftar model terpasang.
5. Muncul menu interaktif mode akses:
   ```text
   Pilih mode akses ComfyUI:
     [1] iframe  — tampil langsung di Colab (CSS Maximize)
     [2] pinggy  — link publik SSH port 443 (tab baru)
   Masukkan pilihan [1/2] (default 1):
   ```
6. Ketik `1` (iframe) atau `2` (Pinggy), lalu tekan Enter — ComfyUI langsung berjalan.

> **Penting:** Gunakan `%run` (bukan `!python3`) saat memilih mode **`1` (iframe)** agar tombol/iframe bisa langsung dirender di output Colab.

## 3. Opsi Flag Tambahan (Opsional)
Tambahkan flag setelah `run.py` untuk melewati prompt interaktif:
- Langsung pilih paket model: `--models 1` (`none`), `--models 2` (`anima`), `--models 3` (`wan22`), atau `--models 4` (`both`)
- Langsung pilih mode akses: `--mode iframe` atau `--mode pinggy`
- Lewati Anima (alias lama): `--skip-anima`
- Paksa update/reinstall ComfyUI & pip walau sudah terpasang: `--force-setup`
- Tanpa mount Google Drive: `--no-drive`
- Tanpa Civicomfy: `--no-civicomfy`
- Tanpa ComfyUI-Manager: `--no-manager`

Contoh:
```python
%run {REPO_DIR}/run.py --models 2 --mode iframe
```

## 4. Cara Download Model dari Dalam ComfyUI (Civicomfy)
1. Setelah ComfyUI terbuka, klik tombol **`Civicomfy`** di toolbar atas.
2. Cari model dari **Civitai** atau **Hugging Face**, atau paste URL model.
3. Klik download — file otomatis masuk ke folder `ComfyUI/models/...` yang benar.

*(Untuk download manual **Wan 2.2 TI2V-5B** ~10 GB, kamu juga bisa menjalankan `!python3 /content/comfy_scripts/downloader.py wan22-5b`.)*

## Catatan Keamanan
ComfyUI & Civicomfy tidak memiliki login bawaan. Jika memakai mode **Pinggy** (link publik), **jangan** gunakan API key Civitai yang memiliki izin *spend Buzz* — cukup izin *download models*.
