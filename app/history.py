

percakapan = {}

def ambil_history(session_id):
    """Mengambil list pesan milik satu sesi. Jika belum ada, dibuatkan list kosong."""
    return percakapan.setdefault(session_id, [])


def simpan_pesan(session_id, role, content):
    """Menambah satu pesan ke history, lalu memangkas jika terlalu panjang."""
    history = ambil_history(session_id)
    history.append({"role": role, "content": content})
    # Hanya simpan MAX_HISTORY pesan terakhir supaya context window & biaya terkendali
    if len(history) > MAX_HISTORY:
        del history[:-MAX_HISTORY]