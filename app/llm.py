# import os

# from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI

# load_dotenv()

# DEFAULT_MODEL_NAME = "gemini-2.5-flash"


# def get_llm(temperature: float | None = None):
#     api_key = os.getenv("GOOGLE_API_KEY")
#     if not api_key:
#         raise RuntimeError(
#             "GOOGLE_API_KEY is not set. Copy .env.example to .env and add your key."
#         )

#     model = os.getenv("GEMINI_MODEL_NAME", DEFAULT_MODEL_NAME)
#     max_tokens = int(os.getenv("GEMINI_MAX_TOKENS", "4096"))

#     # let the caller override temperature per-agent; fall back to env default
#     if temperature is None:
#         temperature = float(os.getenv("GEMINI_TEMPERATURE", "0.2"))

#     return ChatGoogleGenerativeAI(
#         model=model,
#         google_api_key=api_key,
#         temperature=temperature,
#         max_output_tokens=max_tokens,
#     )


import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

DEFAULT_MODEL_NAME = "llama-3.3-70b-versatile"


def get_llm(temperature: float | None = None):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your key."
        )

    model = os.getenv("GROQ_MODEL_NAME", DEFAULT_MODEL_NAME)
    max_tokens = int(os.getenv("GROQ_MAX_TOKENS", "2048"))

    if temperature is None:
        temperature = float(os.getenv("GROQ_TEMPERATURE", "0.2"))

    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        temperature=temperature,
        max_tokens=max_tokens,
    )





# import os

# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI

# load_dotenv()

# DEFAULT_MODEL_NAME = "deepseek-v4-pro"


# def get_llm(temperature: float | None = None):
#     api_key = os.getenv("DEEPSEEK_API_KEY")
#     if not api_key:
#         raise RuntimeError(
#             "DEEPSEEK_API_KEY is not set. Copy .env.example to .env and add your key."
#         )

#     model = os.getenv("DEEPSEEK_MODEL_NAME", DEFAULT_MODEL_NAME)
#     max_tokens = int(os.getenv("DEEPSEEK_MAX_TOKENS", "2048"))

#     if temperature is None:
#         temperature = float(os.getenv("DEEPSEEK_TEMPERATURE", "0.2"))

#     return ChatOpenAI(
#         model=model,
#         api_key=api_key,
#         base_url="https://api.deepseek.com",
#         temperature=temperature,
#         max_tokens=max_tokens,
#     )