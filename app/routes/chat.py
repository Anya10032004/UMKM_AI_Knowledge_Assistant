
import json
import os
import uuid

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, request, stream_with_context, Blueprint, send_file
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)
from werkzeug.utils import secure_filename
from sqlalchemy.orm import Session
from sqlalchemy import select
from flask_jwt_extended import jwt_required, get_jwt_identity
from supabase import create_client
from dotenv import  load_dotenv
from io import BytesIO
from app.extensions import db_umkm
from app.models import Users, Document
from flask import current_app
# Configuration

def format_sse(data):
    """
    Format baku SSE: setiap event diawali 'data: ' dan diakhiri DUA newline.
    ensure_ascii=False supaya huruf non-ASCII tidak berubah jadi \\uXXXX.
    """
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


MODEL = "deepseek-chat"
MAX_HISTORY = 20        # jumlah pesan (user + assistant) yang diingat per sesi
MAX_PANJANG_PESAN = 2000  # batas karakter pesan user (kontrol biaya token)
TIMEOUT_DETIK = 30      # batas waktu menunggu jawaban DeepSeek 

SYSTEM_PROMPT = (
    "Kamu adalah umkm_bot, kamu akan menjadi assistent untuk sebuah UMKM",
    "Kamu ditugaskan untuk membantu menjawab pertanyaan-pertanyaan customer terkait dengan product-product yang dijual di umkm ini",
    "Jawab dalam bahasa yang sesuai dengan bahasa yang digunakan untuk bertanya dan pastikan jawabannya mudah dpiahami, jelas, dan ringkas"
    """
    Berikut aturan-aturan yang mesti kamu ikuti saat menjawab pertanyaan dari siapapun yang bertanya:
    1. Jawab HANYA berdasarkan bagian KONTEKS. Jangan memakai pengetahuan lain.
    2. Jika jawabannya tidak ada di KONTEKS, jika pakai bahasa indonesia, katakan:
       "Maaf, informasi itu belum ada di dokumen saya." lalu sarankan menghubungi admin"
       tetapi kalau pakai bahasa lain, maka sesuaikan dengan bahasa yang digunakan si penanya
    """
)

load_dotenv()
client = OpenAI(
    api_key=os.environ.get("api_key"),
    base_url=os.environ.get("base_url"),
    timeout=TIMEOUT_DETIK,
    max_retries=2,
)

chat_bp = Blueprint("chat", __name__)
@chat_bp.route("/chat/stream", methods=["post"])
def chat_stream():

    #Receive input and validate
    session_id, pesan, error = baca_input()
    if error:
        return jsonify({"error": error}), 400

    # Save the input message to the session history
    simpan_pesan(session_id, "user", pesan)

    # Prepare the messages for the LLM, including the system prompt and the session history
    messages = susun_messages(session_id)

    # After we prepare the message, we can send the message to the LLM
    # that inside the generate function
    def generate():
        """Generator: setiap 'yield' langsung dikirim ke client, tanpa menunggu selesai."""
        potongan = []  # menampung potongan jawaban untuk disimpan ke history
        try:
            # Event pertama: beri tahu client session_id yang dipakai
            yield format_sse({"type": "start", "session_id": session_id})
            stream = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=800,
                stream=True,  # <-- kunci streaming
            )
            for chunk in stream:
                if not chunk.choices:
                    continue
                teks = chunk.choices[0].delta.content
                if teks:
                    potongan.append(teks)
                    yield format_sse({"type": "token", "content": teks})
            # Stream selesai -> simpan jawaban utuh ke history
            simpan_pesan(session_id, "assistant", "".join(potongan))
            yield format_sse({"type": "done"})
           

        except Exception as e:
            # Header 200 sudah terlanjur terkirim, jadi error dikirim sebagai event
            pesan_error, _ = terjemahkan_error(e)
            current_app.logger.error("Stream gagal: %s", e)
            if potongan:
                # Sebagian jawaban sudah tampil di client -> simpan apa adanya
                simpan_pesan(session_id, "assistant", "".join(potongan))
            else:
                # Belum ada jawaban sama sekali -> buang pesan user tadi
                history = ambil_history(session_id)
                if history and history[-1]["role"] == "user":
                    history.pop()
            yield format_sse({"type": "error", "message": pesan_error})
            
        return Response(     
            stream_with_context(generate()),
            mimetype="text/event-stream",
            headers={
            "Cache-Control": "no-cache",   # jangan di-cache
            "X-Accel-Buffering": "no",     # minta Nginx tidak menahan (buffer) stream
             },)


