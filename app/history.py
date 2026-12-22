
import json
try:
    with open("history_list.json", "r") as f:
        percakapan = json.load(f)
except FileNotFoundError:
    percakapan = {}

def get_conversation_history(prompt_id):
    """Mengambil list pesan milik satu sesi. Jika belum ada, dibuatkan list kosong."""
    return percakapan.get(prompt_id, [])[-12:]


def save_conversation(prompt_id, promptt, answerr):
    """Menambah satu pesan ke history, lalu memangkas jika terlalu panjang."""
    history = get_conversation_history(prompt_id) # Get the current history for the prompt_id
    history.append({"role": "user", "content": promptt}) # Add the user's prompt to the history
    history.append({"role": "assistant", "content": answerr}) # Add the assistant's answer to the history
    # Hanya simpan 20 pesan terakhir supaya context window & biaya terkendali
    if len(history) > 20:
        history = history[-20:]  # Keep only the last 20 messages
    percakapan[prompt_id] = history # Update the history for the prompt_id

    try:
        with open("history_list.json", "w") as f:
            json.dump(percakapan, f)
    except Exception as e:
        print(f"Error saving conversation history: {e}")