# Render Blender Paralel

Repo publik untuk render episode video vertikal dengan Blender di GitHub Actions.
Frame dipecah jadi banyak job paralel, lalu digabung jadi MP4.

## Cara pakai
1. Buka tab **Actions** > **Render Blender Paralel** > **Run workflow**.
2. Pilih engine (EEVEE / Cycles / Workbench), total frame, dan jumlah pecahan job.
3. Tunggu selesai, unduh artifact **hasil-render**.

Scene uji bawaan: Robot Ngantuk ESP32, 90 frame, 720x1280, 30 fps.
Untuk episode baru, ganti `scene.py` (harus menerima argumen
`--engine --start --end --output` setelah `--`).

Catatan: repo publik, jangan taruh token/API key/file pribadi di sini.
