from flask import Blueprint, request, jsonify
from app.llm import generate_answer
from app.history import get_conversation_history, save_conversation
from app.rag import get_business_context
chat_bp = Blueprint("chat", __name__)

@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    prompt = (data.get("prompt") or "").strip()
    prompt_id = (data.get("prompt_id") or "").strip()

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400
    #     # Get the business context from the files we uploaded(Retrival)
         # Get the business context from the files we uploaded(Retrival)
    context = get_business_context(prompt)
        # context = ""

        # get the history of the conversation if prompt_id is provided
    history = get_conversation_history(prompt_id) 

        # Generate the answer using the LLM
    answer = generate_answer(prompt, context["context"], history)

        # Save the conversation to the database
    save_conversation(prompt_id, prompt, answer)

    return jsonify({
            "id_prompt": prompt_id,
            "Prompt": prompt,
            "answer": answer
        })
    # try:
    #     # Get the business context from the files we uploaded(Retrival)
    #     context = get_business_context(prompt)
    #     # context = ""

    #     # get the history of the conversation if prompt_id is provided
    #     history = get_conversation_history(prompt_id) 

    #     # Generate the answer using the LLM
    #     answer = generate_answer(prompt, context["context"], history)

    #     # Save the conversation to the database
    #     save_conversation(prompt_id, prompt, answer)

    #     return jsonify({
    #         "id_prompt": prompt_id,
    #         "Prompt": prompt,
    #         "answer": answer
    #     })


    # except Exception as e:
    #     return jsonify({"error": str(e)}), 500
   
