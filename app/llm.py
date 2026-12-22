import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
DEEPSEEK_API_KEY = os.getenv("api_key")
DEEPSEEK_MODEL = os.getenv("model")
DEEPSEEK_BASE_URL = os.getenv("base_url")

def generate_answer(question, context, history=None):
    if not DEEPSEEK_API_KEY or not DEEPSEEK_MODEL:
        raise ValueError("DEEPSEEK_API_KEY and DEEPSEEK_MODEL must be set in environment variables.")

    # set up the model:
    client = OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL
        )

    # This is the system prompt that will be used to guide the model's responses. 
    # It includes a business context that can be customized based on the provided context.

    if context is None:
        context = "No file for context provided."
    system_prompt = """
    You are a helpful assistant.

    BUSINESS CONTEXT:
    """ + context 

    # We will set up the messages for the chat completion. 
    # The first message is the system prompt
    messages = [{"role": "system", "content": system_prompt}]
    # followed by any history of previous interactions, and finally the user's question.
    messages.extend(history or [])

    # Finally, we add the user's question to the messages.
    messages.append({"role": "user", "content": question})

    # Now we can call the OpenAI API to generate a response based on the messages we've set up.
    response = client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=messages
    )
    return response.choices[0].message.content