import openai
import os
import json
import logging

openai.api_key = os.environ.get("OPENAI_API_KEY", "dummy_key")
logger = logging.getLogger(__name__)

def check_semantic_duplicate(incoming_text: str, recent_messages: list) -> bool:
    """
    Uses an LLM (GPT-4o mini) to identify and group duplicate notifications 
    (e.g., the same alert sent to both Slack and Email).
    
    `recent_messages` is a list of dicts with 'content' and 'source' for the last N minutes.
    """
    if not recent_messages:
        return False
        
    prompt = f"""
    You are an AI de-duplication engine. Compare the incoming message with recent messages.
    If the incoming message conveys the exact same core alert/information as any of the recent messages, output {{"is_duplicate": true}}.
    Otherwise output {{"is_duplicate": false}}.
    
    Incoming: "{incoming_text}"
    
    Recent Messages:
    {json.dumps(recent_messages, indent=2)}
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": prompt}],
            temperature=0.0
        )
        result = json.loads(response.choices[0].message.content)
        return result.get("is_duplicate", False)
    except Exception as e:
        logger.error(f"Semantic de-dup error: {e}")
        return False
