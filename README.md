# Spotify Account Creator Bot

Script Python otomatis untuk membuat akun Spotify secara massal dengan fitur anti-deteksi dan mode headless.

## Fitur

- **Stealth Mode** - Menggunakan `undetected-chromedriver` untuk bypass deteksi bot
- **Headless/Visible** - Pilih mode headless atau tampilkan browser
- **Batch Mode** - Buat banyak akun sekaligus dengan delay otomatis
- **Interactive CLI** - Sistem tanya jawab yang mudah digunakan
- **Custom Domain** - Domain email bisa dikonfigurasi via `config.json`
- **Auto-Save** - Akun langsung disimpan ke file sebagai backup
- **Fast Redirect Detection** - Multi-method detection untuk deteksi sukses lebih cepat
- **Real-time Log** - Log aktivitas dengan timestamp

## Requirements

- Python 3.x
- Google Chrome

## Instalasi

```bash
pip install -r requirements.txt
```

## Konfigurasi

Edit `config.json` untuk mengatur domain email:

```json
{
    "email_domain": "@domain.com"
}
```

## Penggunaan

```bash
python bot.py
```

Bot akan menanyakan:
1. Jumlah akun yang mau dibuat
2. Tampilkan browser? (y/n)
3. Delay minimum antar akun (jika batch)
4. Delay maksimum antar akun (jika batch)
5. Konfirmasi sebelum mulai

Tekan Enter untuk menggunakan nilai default.

## Output

Akun tersimpan di `akun_spotify.txt`:

```
==================================================
Email: username123@domain.com
Password: xY9#kLm2pQ
Nama: John Doe
TTL: 15 Maret 1995
Status: BERHASIL
==================================================
```

## Disclaimer

Script ini untuk tujuan edukasi. Penggunaan untuk spam atau melanggar ToS Spotify adalah tanggung jawab pengguna.
