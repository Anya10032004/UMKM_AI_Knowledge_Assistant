def terjemahkan_error(e):
    """
    Mengubah error dari SDK menjadi (pesan ramah, status code HTTP).
    Urutan pengecekan penting: yang paling spesifik dicek lebih dulu.
    """
    if isinstance(e, APITimeoutError):
        return "AI terlalu lama merespons. Coba lagi sebentar lagi.", 504
    if isinstance(e, APIConnectionError):
        return "Tidak bisa terhubung ke layanan AI. Periksa koneksi internet server.", 503
    if isinstance(e, AuthenticationError):
        return "API key DeepSeek tidak valid. Periksa file .env di server.", 500
    if isinstance(e, RateLimitError):
        return "Terlalu banyak permintaan. Tunggu sebentar lalu coba lagi.", 429
    if isinstance(e, APIStatusError):
        if e.status_code == 402:
            return "Saldo DeepSeek habis. Hubungi admin.", 503
        return f"Layanan AI sedang bermasalah (kode {e.status_code}).", 502
    return "Terjadi kesalahan tak terduga di server.", 500