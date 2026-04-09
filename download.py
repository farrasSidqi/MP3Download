"""
YouTube to MP3 Downloader
Membaca daftar URL dari file txt dan mengunduh audio dalam format MP3
"""

import os
import subprocess
import sys
from pathlib import Path


def install_package(package):
    """Install package using pip"""
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", package])
        return True
    except Exception as e:
        print(f"❌ Gagal install {package}: {e}")
        return False


def check_and_install_dependencies():
    """Check if required dependencies are installed, install if missing"""

    # Cek dan install yt-dlp
    try:
        import yt_dlp
        print("✓ yt-dlp sudah terinstall")
        return True
    except ImportError:
        print("📦 yt-dlp tidak ditemukan. Menginstall...")
        if install_package("yt-dlp"):
            print("✓ yt-dlp berhasil diinstall")
            return True
        else:
            print("❌ Gagal menginstall yt-dlp")
            return False


def check_ffmpeg():
    """Check if ffmpeg is installed"""
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        print("✓ ffmpeg sudah terinstall")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("\n⚠️ PERINGATAN: ffmpeg tidak ditemukan!")
        print("Audio conversion TIDAK akan berfungsi tanpa ffmpeg.")
        print("\nCara install ffmpeg:")
        print("  • Windows: Download dari https://ffmpeg.org/download.html")
        print("  • macOS: brew install ffmpeg")
        print("  • Linux: sudo apt install ffmpeg")
        print("\nAtau install melalui pip (alternatif):")
        print("  pip install ffmpeg-python")
        return False


def download_as_mp3(url, output_dir="downloads"):
    """
    Download audio dari YouTube dan konversi ke MP3

    Args:
        url (str): URL video YouTube
        output_dir (str): Direktori output untuk file MP3

    Returns:
        bool: True jika berhasil, False jika gagal
    """
    # Import yt_dlp di dalam fungsi setelah dipastikan sudah terinstall
    try:
        import yt_dlp
    except ImportError:
        print("❌ yt-dlp tidak terinstall")
        return False

    # Buat direktori output jika belum ada
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Konfigurasi untuk yt-dlp
    ydl_opts = {
        'format': 'bestaudio/best',  # Ambil kualitas audio terbaik
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',  # Konversi ke MP3
            # Kualitas 192kbps (balance size & quality)
            'preferredquality': '192',
        }],
        # Template nama file
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'quiet': False,  # Tampilkan progress
        'no_warnings': False,
        'extract_flat': False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"\n🎵 Memproses: {url}")
            # Dapatkan info video dulu
            info = ydl.extract_info(url, download=False)
            video_title = info.get('title', 'Unknown')
            print(f"📹 Judul: {video_title}")
            print(f"⏳ Mendownload dan mengkonversi...")

            # Download dan konversi
            ydl.download([url])

        print(f"✅ Berhasil: {video_title}")
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def load_urls_from_file(filename="urls.txt"):
    """
    Load daftar URL dari file teks

    Args:
        filename (str): Nama file yang berisi URL (satu per baris)

    Returns:
        list: Daftar URL yang valid
    """
    urls = []

    if not os.path.exists(filename):
        print(f"❌ File '{filename}' tidak ditemukan!")
        print(f"\n📝 Contoh format file '{filename}':")
        print("# Ini komentar - akan diabaikan")
        print("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        print("https://youtu.be/jNQXAC9IVRw")
        return []

    with open(filename, 'r', encoding='utf-8') as file:
        for line_num, line in enumerate(file, 1):
            url = line.strip()
            # Skip baris kosong dan komentar
            if url and not url.startswith('#'):
                if 'youtube.com' in url or 'youtu.be' in url:
                    urls.append(url)
                else:
                    print(
                        f"⚠️ Baris {line_num}: Bukan URL YouTube - {url[:50]}...")

    return urls


def save_failed_urls(failed_urls, filename="failed_urls.txt"):
    """Simpan URL yang gagal ke file untuk dicoba ulang"""
    if failed_urls:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write("# URL yang gagal - bisa dicoba ulang\n")
            for url in failed_urls:
                file.write(url + '\n')
        print(f"\n💾 {len(failed_urls)} URL gagal disimpan ke '{filename}'")


def create_example_file():
    """Membuat contoh file urls.txt jika tidak ada"""
    example_content = """# Daftar URL YouTube
# Satu URL per baris, baris yang diawali # adalah komentar

https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://youtu.be/jNQXAC9IVRw

# Tambahkan URL Anda di bawah ini
"""
    with open("urls.txt", "w", encoding='utf-8') as f:
        f.write(example_content)
    print("📝 File contoh 'urls.txt' telah dibuat!")


def main():
    """Fungsi utama"""
    print("=" * 60)
    print("🎵 YouTube to MP3 Downloader")
    print("=" * 60)

    # Cek dependencies
    print("\n🔍 Memeriksa dependencies...")
    if not check_and_install_dependencies():
        print("\n❌ Gagal mempersiapkan dependencies. Jalankan:")
        print("   pip install yt-dlp")
        return

    has_ffmpeg = check_ffmpeg()

    if not has_ffmpeg:
        print("\n⚠️ Anda tetap bisa melanjutkan, tapi konversi ke MP3 akan GAGAL.")
        response = input("\nLanjutkan? (y/n): ").strip().lower()
        if response != 'y':
            print("❌ Dibatalkan.")
            return

    # Nama file input
    print("\n" + "-" * 40)
    input_file = input("📁 Nama file teks (default: urls.txt): ").strip()
    if not input_file:
        input_file = "urls.txt"

    # Cek apakah file ada
    if not os.path.exists(input_file):
        print(f"\n⚠️ File '{input_file}' tidak ditemukan!")
        create = input("Buat file contoh? (y/n): ").strip().lower()
        if create == 'y':
            create_example_file()
            print(
                f"\nSilakan edit file '{input_file}' dan isi dengan URL YouTube.")
            print("Kemudian jalankan script ini lagi.")
        return

    # Load URLs dari file
    urls = load_urls_from_file(input_file)

    if not urls:
        print("\n❌ Tidak ada URL valid untuk diproses.")
        return

    print(f"\n📊 Ditemukan {len(urls)} URL untuk diproses:")
    for i, url in enumerate(urls, 1):
        # Tampilkan preview URL
        short_url = url if len(url) <= 60 else url[:57] + "..."
        print(f"  {i}. {short_url}")

    # Konfirmasi sebelum mulai
    print()
    confirm = input("🚀 Mulai download? (y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ Dibatalkan.")
        return

    # Output directory
    output_dir = input("📂 Direktori output (default: downloads): ").strip()
    if not output_dir:
        output_dir = "downloads"

    # Proses setiap URL
    print("\n" + "=" * 60)
    print("🎬 Memulai proses download...")
    print("=" * 60)

    successful = []
    failed = []

    for i, url in enumerate(urls, 1):
        print(f"\n{'='*40}")
        print(f"📌 PROGRESS: [{i}/{len(urls)}]")
        print(f"{'='*40}")

        if download_as_mp3(url, output_dir):
            successful.append(url)
        else:
            failed.append(url)

    # Ringkasan hasil
    print("\n" + "=" * 60)
    print("📊 RINGKASAN HASIL")
    print("=" * 60)
    print(f"✅ Berhasil: {len(successful)} file")
    print(f"❌ Gagal: {len(failed)} file")

    if successful:
        # Dapatkan path absolut folder output
        abs_path = os.path.abspath(output_dir)
        print(f"\n📁 File MP3 tersimpan di: '{abs_path}/'")

        # List file yang berhasil didownload
        if len(successful) <= 10:
            print("\n📋 File yang berhasil didownload:")
            for file in os.listdir(output_dir):
                if file.endswith('.mp3'):
                    print(f"  🎵 {file}")

    # Simpan URL yang gagal
    if failed:
        save_failed_urls(failed)
        print("\n💡 Tips mengatasi kegagalan:")
        print("  1. Pastikan koneksi internet stabil")
        print("  2. Cek apakah video masih tersedia")
        print("  3. Install ffmpeg untuk konversi audio")
        print("  4. Coba update yt-dlp: pip install -U yt-dlp")

    print("\n✨ Selesai!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Proses dihentikan oleh user.")
    except Exception as e:
        print(f"\n❌ Error tidak terduga: {str(e)}")
        print("\n📌 Solusi cepat:")
        print("  1. Install yt-dlp: pip install yt-dlp")
        print("  2. Install ffmpeg (lihat petunjuk di atas)")
        print("  3. Jalankan ulang script")
