import os
import traceback
from typing import List, Tuple, Optional, Dict, Any

import gradio as gr

from app import make_openai_client, get_api_key, _extract_chat_content


def _build_messages_from_history(history: Optional[List[Any]]) -> List[dict]:
    """Normalize Gradio history into a list of role/content dicts for the OpenAI chat call.

    Accepts two formats that may arrive from different Gradio versions:
    - list of tuples [(user, assistant), ...]
    - list of messages [{'role': 'user'|'assistant', 'content': '...'}, ...]
    """
    messages = [{"role": "system", "content": "You are a helpful assistant."}]
    if not history:
        return messages

    # If history is a list of tuples (user, assistant)
    if isinstance(history, list) and len(history) > 0 and isinstance(history[0], (list, tuple)):
        for user, assistant in history:
            messages.append({"role": "user", "content": user})
            if assistant:
                messages.append({"role": "assistant", "content": assistant})
        return messages

    # Assume it's already in messages format (list of dicts)
    for item in history:
        try:
            role = item.get("role") if isinstance(item, dict) else None
            content = item.get("content") if isinstance(item, dict) else None
        except Exception:
            role = None
            content = None
        if role and content is not None:
            messages.append({"role": role, "content": content})
    return messages


def handle_message(user_message: str, history: Optional[List[Dict[str, Any]]], mode: str, model: str, temperature: float = 0.7):
    """Gradio handler for sending a message and updating chat history.

    Accepts history either as a list of tuples [(user, assistant), ...]
    or as Gradio 'messages' [{'role':..., 'content':...}, ...].
    Returns updated history (messages format) and an empty string to clear the input box.
    """
    if history is None:
        history = []

    try:
        # ensure API key is present
        try:
            get_api_key()
        except Exception as e:
            # return an assistant error message
            history.append({"role": "user", "content": user_message})
            history.append({"role": "assistant", "content": f"ERROR: {e}"})
            return history, ""

        client = make_openai_client()

        # BASIC (completion) mode: construct a simple prompt from history
        if mode == "basic":
            prompt_parts = []
            # handle tuple-style history
            if len(history) > 0 and isinstance(history[0], (list, tuple)):
                for u, a in history:
                    prompt_parts.append(f"User: {u}")
                    if a:
                        prompt_parts.append(f"Assistant: {a}")
            else:
                # assume messages format
                for item in history:
                    if not isinstance(item, dict):
                        continue
                    r = item.get("role")
                    c = item.get("content", "")
                    if r == "user":
                        prompt_parts.append(f"User: {c}")
                    elif r == "assistant":
                        prompt_parts.append(f"Assistant: {c}")

            prompt_parts.append(f"User: {user_message}")
            prompt_parts.append("Assistant:")
            prompt = "\n".join(prompt_parts)

            if hasattr(client, "completions"):
                resp = client.completions.create(model=model or "text-davinci-003", prompt=prompt, max_tokens=300, temperature=temperature)
            else:
                import openai
                resp = openai.Completion.create(model=model or "text-davinci-003", prompt=prompt, max_tokens=300, temperature=temperature)

            reply = _extract_chat_content(resp).strip()

        else:
            # CHAT mode: use normalized messages
            messages = _build_messages_from_history(history)
            messages.append({"role": "user", "content": user_message})

            if hasattr(client, "chat"):
                resp = client.chat.completions.create(model=model or "gpt-3.5-turbo", messages=messages, temperature=temperature)
            else:
                import openai
                resp = openai.ChatCompletion.create(model=model or "gpt-3.5-turbo", messages=messages, temperature=temperature)

            reply = _extract_chat_content(resp).strip()

        # append messages in Gradio 'messages' format and return
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": reply})
        return history, ""

    except Exception as exc:
        tb = traceback.format_exc()
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": f"ERROR: {exc}\n{tb}"})
        return history, ""


def launch_ui():
    # Simple, clean CSS for modern chat bubbles and layout
    css = """
    body { background: linear-gradient(180deg, #ffffff 0%, #f7fbff 100%); }
    .gradio-container { max-width:1100px; margin: 0 auto }
    .chatbox .user { background:linear-gradient(90deg,#e8f4ff,#d7ecff); color:#03396c; padding:12px 16px; border-radius:18px; display:inline-block; max-width:78%;}
    .chatbox .assistant { background:linear-gradient(90deg,#ffffff,#f3f6fb); color:#111; padding:12px 16px; border-radius:18px; display:inline-block; max-width:78%;}
    .gr-row { gap: 12px }
    .controls { background: rgba(255,255,255,0.6); padding:12px; border-radius:10px; box-shadow: 0 6px 18px rgba(12,34,63,0.06) }
    .clear-btn { background:#fff; border:1px solid #ddd }
    """

    theme = gr.themes.Soft()
    with gr.Blocks(theme=theme, css=css, title="Local OpenAI Chatbot") as demo:
        # Header (text-only; image removed)
        gr.Markdown("### Local OpenAI Chatbot")

        gr.Markdown("""<div style='margin-top:8px;margin-bottom:18px;color:#334155'>A clean local chat interface. Your OpenAI key must be set in the environment.</div>""", elem_id="sub")

        with gr.Row():
            with gr.Column(scale=3):
                # use the 'messages' format (role/content dicts) to avoid deprecated 'tuples' default
                chatbot = gr.Chatbot(elem_id="chatbox", label="Conversation", height=420, type="messages")
                with gr.Row():
                    txt = gr.Textbox(show_label=False, placeholder="Ask a question... Press Enter to send", lines=2, elem_id="input-box")
                    send = gr.Button("Send")
            with gr.Column(scale=1):
                # right column info panel (simplified layout)
                gr.Markdown("**Info**")
                status = gr.Textbox(label="Status", value="Make sure OPENAI_API_KEY is set in your environment", interactive=False)
                clear = gr.Button("Clear History")

        def submit(msg, history):
            # fixed to chat mode and default model for a clean UI
            return handle_message(msg, history, "chat", "gpt-3.5-turbo", temperature=0.7)

        send.click(fn=submit, inputs=[txt, chatbot], outputs=[chatbot, txt])
        txt.submit(fn=submit, inputs=[txt, chatbot], outputs=[chatbot, txt])

        def do_clear():
            return []

        clear.click(fn=do_clear, outputs=[chatbot])

    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)


if __name__ == "__main__":
    launch_ui()
