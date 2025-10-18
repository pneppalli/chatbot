
import os
import sys
import argparse

try:
    import openai
except Exception:  # pragma: no cover - handled at runtime
    openai = None


def make_openai_client():
    """Return a client object compatible with both openai<1 and openai>=1.

    - If openai has OpenAI class (v1+), return openai.OpenAI()
    - Otherwise return the openai module (legacy API)
    """
    if openai is None:
        return None
    if hasattr(openai, "OpenAI"):
        try:
            return openai.OpenAI()
        except Exception:
            # fall back to module if instantiation fails
            return openai
    return openai


def _extract_chat_content(resp):
    # Try multiple paths to get textual reply from different OpenAI client versions
    try:
        # new client: resp.choices[0].message.content
        return resp.choices[0].message.content
    except Exception:
        pass
    try:
        return resp.choices[0].message["content"]
    except Exception:
        pass
    try:
        return resp.choices[0].text
    except Exception:
        pass
    # last resort: string representation
    return str(resp)


def get_api_key():
    """Read API key from OPENAI_API_KEY environment variable.

    Exits the process with a user-friendly message if not present.
    """
    import os
    import sys
    import argparse

    try:
        import openai
    except Exception:  # pragma: no cover - handled at runtime
        openai = None


    def get_api_key():
        """Read API key from OPENAI_API_KEY environment variable.

        Exits the process with a user-friendly message if not present.
        """
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            print("ERROR: OPENAI_API_KEY environment variable is not set.", file=sys.stderr)
            print("Set it in your shell before running, e.g. in PowerShell: ` $env:OPENAI_API_KEY=\"sk-...\"`", file=sys.stderr)
            sys.exit(1)
        return key


    def chat_loop(model: str = "gpt-3.5-turbo", use_basic: bool = False):
        """Run a simple blocking CLI chat loop against OpenAI's chat completion API.

        Inputs:
          - model: model name to call (defaults to gpt-3.5-turbo)

        Behavior:
          - Reads OPENAI_API_KEY from env
          - Maintains a short conversation history in-memory
          - Prints assistant replies to stdout
        """
        if openai is None:
            print("The 'openai' package is not installed. Install it (see README).", file=sys.stderr)
            sys.exit(1)

        openai.api_key = get_api_key()
        client = make_openai_client()

        system_msg = {"role": "system", "content": "You are a helpful assistant."}
        messages = [system_msg]

        print("Simple OpenAI Chatbot — type 'exit' or Ctrl-C to quit")
        while True:
            try:
                user_input = input("You: ")
            except (KeyboardInterrupt, EOFError):
                print("\nExiting.")
                return

            if not user_input:
                continue
            if user_input.strip().lower() in ("exit", "quit"):
                print("Goodbye!")
                return

            messages.append({"role": "user", "content": user_input})

            try:
                if use_basic:
                    # Use the older Completion API (single prompt). We construct a simple prompt from the conversation.
                    prompt = "\n".join([f"{m['role'].capitalize()}: {m['content']}" for m in messages]) + "\nAssistant:"
                    completion_model = model or "text-davinci-003"
                    if hasattr(client, "completions"):
                        # openai v1+ client
                        resp = client.completions.create(model=completion_model, prompt=prompt, max_tokens=250, temperature=0.7)
                    else:
                        resp = openai.Completion.create(model=completion_model, prompt=prompt, max_tokens=250, temperature=0.7)
                    content = _extract_chat_content(resp).strip()
                else:
                    if hasattr(client, "chat"):
                        # openai v1+ client
                        resp = client.chat.completions.create(model=model, messages=messages)
                    else:
                        resp = openai.ChatCompletion.create(model=model, messages=messages)
                    content = _extract_chat_content(resp).strip()

                print("Assistant:", content)
                messages.append({"role": "assistant", "content": content})
            except Exception as exc:
                print("API request error:", str(exc), file=sys.stderr)
                # On error, don't lose history; continue or allow the user to decide
                cont = input("Retry? (y/N): ")
                if cont.strip().lower() != "y":
                    return


    def main():
        parser = argparse.ArgumentParser(description="Simple OpenAI-based CLI chatbot")
        parser.add_argument("--model", default="gpt-3.5-turbo", help="OpenAI model to use (default: gpt-3.5-turbo)")
        parser.add_argument("--basic", action="store_true", help="Use the older Completion API (basic GPT, e.g. text-davinci-003)")
        args = parser.parse_args()

        chat_loop(model=args.model, use_basic=args.basic)


    if __name__ == "__main__":
        main()
