# Progress — Project Colab Comfy (`Comfyui-tester-lol`)

Tanggal update: 27 Desember 2026

## Ringkasan Integrasi (Siap GitHub, 1-Cell Colab)
1. **Entry-point 1-cell (`run.py`):**
   - Menyatukan seluruh alur (pilih preset model → setup → ComfyUI-Manager → Civicomfy → cek model → menu terminal `iframe`/`pinggy`) sehingga di Colab cukup **1 cell saja**.
2. **Setup & Civicomfy (`comfy_setup.py`):**
   - Menyetel `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` untuk mengurangi fragmentasi VRAM di T4.
   - Clone/update ComfyUI, **ComfyUI-Manager**, dan **Civicomfy** (`MoonGoblinDev/Civicomfy` — Civitai + Hugging Face downloader langsung di toolbar atas ComfyUI).
   - Otomatis mengekspor `HF_TOKEN` dari Colab Secrets ke environment server agar terbaca Civicomfy.
   - Tabel pilihan model tambahan interaktif (`1`: tanpa tambahan, `2`: Anima support, `3`: Wan 2.2 TI2V-5B, `4`: keduanya) dengan pengecekan otomatis agar preset yang sudah terpasang tidak diunduh ulang.
   - Symlink `output` dan `user/default/workflows` ke Google Drive (`/content/drive/MyDrive/project_colab_comfy`).
3. **Downloader (`downloader.py`):**
   - Mendukung **Civitai** (`tqdm` live progress bar, auto baca `CIVITAI_API_KEY`) dan **Hugging Face** (`hf_hub_download`, auto baca `HF_TOKEN`).
   - Preset `download_anima_support()` dan `download_wan22_5b()` (`wan2.2_ti2v_5B_fp16.safetensors` ~10 GB).
4. **Cek model (`models_check.py`):**
   - Menampilkan semua file `.safetensors`, `.ckpt`, `.pt`, `.bin`, `.pth` beserta ukurannya di tiap subfolder `ComfyUI/models/`.
5. **Launcher interaktif (`launcher.py`):**
   - Membersihkan sisa proses `main.py` & `pinggy.io`, memakai `--enable-cors-header` & default `--lowvram`, polling socket port `8188`.
   - Menu terminal `prompt_mode_and_launch()` untuk memilih:
     - **`[1] iframe`** — tampil di Colab dengan toolbar `800px` / `1100px` / `↻ Refresh` / `⛶ Maximize` (CSS).
     - **`[2] pinggy`** — SSH tunnel ke `free.pinggy.io` lewat **port 443** (`BatchMode=yes`, `stdin=DEVNULL`), mengecualikan `dashboard.pinggy.io`, menyaring spam `RB: 0, SB: 0`.

## Masalah yang Pernah Terjadi & Sudah Diatasi
- **`connection refused` di tunnel:** polling socket ke `127.0.0.1:8188` sebelum tunnel dibuka.
- **Tailscale `SSL_ERROR_INTERNAL_ERROR_ALERT` & pipe deadlock:** di versi modular ini dialihkan ke `iframe` + `pinggy` agar jauh lebih ringan.
- **Popup `window.open(proxy_url)` menghasilkan `404 Not Found`:** diganti **CSS Maximize** di dalam container iframe.
- **Pinggy tidak mencetak link / menangkap `dashboard.pinggy.io`:** pakai `-p 443`, `free.pinggy.io`, dan negative lookahead `(?!dashboard\.)`.
- **Anima `AnimaVaeDecoderStep` OOM di notebook Diffusers lama:** diatasi dengan VAE tiling (`512×512`) dan `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.

## Catatan Keamanan
- ComfyUI & Civicomfy tidak punya login bawaan. Jika memakai mode **Pinggy** (link publik), **jangan** gunakan API key Civitai yang memiliki izin *spend Buzz* — cukup izin *download models*.

## Rencana Berikutnya
- [x] Copy/push repo ke GitHub (`randomireng246-ui/Comfyui-tester-lol`).
- [ ] Uji end-to-end 1-cell runner (`run.py`) di Google Colab T4.
- [ ] Uji download checkpoint Anima langsung lewat tombol **Civicomfy** di toolbar atas ComfyUI.
- [ ] Uji workflow **Anima** (3 node loader) dan **Wan 2.2 TI2V-5B** di resolusi kecil.
