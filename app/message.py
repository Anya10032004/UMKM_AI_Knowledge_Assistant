# Each chatbox will be in each session
# Each session will be:
# {
#   "session-abc": [
#       {"role": "user", "content": "Halo"},
#       {"role": "assistant", "content": "Halo juga!"},
#   ]
# }

def susun_messages(session_id):
    """Menyusun messages untuk dikirim ke LLM: system prompt + seluruh history."""
    return [{"role": "system", "content": SYSTEM_PROMPT}] + ambil_history(session_id)

# Validtion input
def baca_input():
    """
    Membaca & memvalidasi body request.
    Mengembalikan (session_id, pesan, error). Jika error tidak None, request ditolak.
    """
    data = request.get_json(silent=True) or {}
    pesan = str(data.get("message", "")).strip()
    # Jika client tidak mengirim session_id, kita buatkan yang baru
    session_id = str(data.get("session_id") or uuid.uuid4())

    if not pesan:
        return session_id, None, "Field 'message' wajib diisi."
    if len(pesan) > MAX_PANJANG_PESAN:
        return session_id, None, f"Pesan terlalu panjang (maksimal {MAX_PANJANG_PESAN} karakter)."
    return session_id, pesan, None
