import os
import openai
import logging
from typing import List

logger = logging.getLogger(__name__)

openai.api_key = os.environ.get("OPENAI_API_KEY", "dummy_key")

def generate_embedding(text: str) -> List[float]:
    """
    Generates an embedding vector for the given text using OpenAI API (text-embedding-3-small/ada-002)
    or a local model depending on cost configuration.
    """
    try:
        response = openai.Embedding.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response["data"][0]["embedding"]
    except Exception as e:
        logger.error(f"Failed to generate embedding: {e}")
        # Return empty/dummy vector for safety if failing
        return [0.0] * 1536

def index_message_rag(content: str, message_id: str):
    """
    Workflow for updating the most recent 1000 messages.
    Invoked by the celery worker once a message is standardized.
    """
    embedding = generate_embedding(content)
    # The actual db insertion is handled by the worker where Prisma is instantiated.
    return embedding
