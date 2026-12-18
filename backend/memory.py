
import os
from functools import lru_cache

from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()


@lru_cache(maxsize=1)
def get_client():
    api_key = os.getenv("HINDSIGHT_API_KEY")
    base_url = os.getenv("HINDSIGHT_BASE_URL")

    if not api_key or not base_url:
        raise ValueError("Hindsight credentials are missing")

    return Hindsight(
        base_url=base_url,
        api_key=api_key
    )


def get_bank_id():
    bank_id = os.getenv("HINDSIGHT_BANK_ID")

    if not bank_id:
        raise ValueError("Hindsight bank ID is missing")

    return bank_id


def store_memory(content, context="FORESIGHT prediction"):
    return get_client().retain(
        bank_id=get_bank_id(),
        content=content,
        context=context
    )


def recall_memory(query):
    result = get_client().recall(
        bank_id=get_bank_id(),
        query=query
    )

    return [
        {
            "text": memory.text,
            "type": memory.type
        }
        for memory in result.results
    ]


def reflect_memory(query):
    result = get_client().reflect(
        bank_id=get_bank_id(),
        query=query
    )

    return result.text
