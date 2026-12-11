def filter_available_models(
    model_list: list[str], gemini_api_key: str | None, openai_api_key: str | None
) -> list[str]:
    """Keep configured models whose provider has an API key available."""
    available_models = []
    for model in model_list:
        if model.startswith("gemini-"):
            if gemini_api_key and gemini_api_key.strip():
                available_models.append(model)
        elif model.startswith("gpt-"):
            if openai_api_key and openai_api_key.strip():
                available_models.append(model)
        else:
            raise ValueError(f"Cannot determine provider for model: {model}")
    return available_models


def generate_duckdb_query(
    system_prompt: str, user_prompt: str, explain_results: bool, model_list: list[str]
) -> dict:
    """Generate a DuckDB SQL query using an available model provider."""
    if not model_list:
        raise ValueError("model_list must contain at least one model")

    import os
    import time
    import random
    import re 
    from itertools import cycle
    from dotenv import load_dotenv
    load_dotenv()  # Load environment variables from .env file

    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
    available_models = filter_available_models(
        model_list, gemini_api_key, openai_api_key
    )
    if not available_models:
        raise ValueError(
            "None of the configured models have a matching API key; "
            "set GEMINI_API_KEY and/or OPENAI_API_KEY."
        )

    if any(model.startswith("gemini-") for model in available_models):
        from google import genai

        gemini_client = genai.Client(api_key=gemini_api_key)
    else:
        gemini_client = None

    if any(model.startswith("gpt-") for model in available_models):
        from openai import OpenAI

        openai_client = OpenAI(api_key=openai_api_key)
    else:
        openai_client = None

    for model in cycle(available_models):
        try:
            if model.startswith("gemini-"):
                config = {
                    "tools": [
                        {
                            "function_declarations": [
                                {"name": "ping", "description": "Return pong"}
                            ]
                        }
                    ]
                }
                response = gemini_client.models.generate_content(
                    model=model,
                    contents=system_prompt + "\n\n" + user_prompt,
                    config=config,
                )
                response_text = response.text
            else:
                response = openai_client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                response_text = response.choices[0].message.content
                if response_text is None:
                    raise ValueError(f"Model {model} returned no text")
            break
        except Exception as e:
            print(f"Error with model {model}: {e}")
            time_delay = random.uniform(1, 3)  # Random delay between 1 and 3 seconds
            print(f"Retrying with next model after {time_delay:.2f} seconds...")
            time.sleep(time_delay)
            continue

    pattern = r"```(?:sql)?\s*\n(.*?)\n```"
    m = re.search(pattern, response_text, re.DOTALL | re.IGNORECASE)

    if m:
        duckdb_query = m.group(1).strip()
        response_dict = {"query": duckdb_query, "response_text": response_text}
    else:
        response_dict = {"query": "", "response_text": response_text}
    return response_dict