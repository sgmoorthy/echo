from datetime import datetime
from schemas import PlatformSource, normalize_payload, NexusMessage

def test_discord_normalization():
    payload = {
        "id": "12345",
        "content": "Hello world",
        "author": {"id": "user1", "username": "testuser"},
        "timestamp": "2026-03-16T14:00:00Z"
    }
    # Adjusting format for test (schemas.py expects datetime object for Discord timestamp in some parts)
    # But Pydantic handles string to datetime conversion automatically
    result = normalize_payload(payload, PlatformSource.DISCORD)
    
    assert isinstance(result, NexusMessage)
    assert result.content == "Hello world"
    assert result.source == PlatformSource.DISCORD
    assert result.author_id == "user1"

def test_slack_normalization():
    payload = {
        "client_msg_id": "slack_123",
        "text": "Slack message",
        "user": "U12345",
        "ts": "1710595200.000000" # Some fixed timestamp
    }
    result = normalize_payload(payload, PlatformSource.SLACK)
    
    assert result.content == "Slack message"
    assert result.provider_id == "slack_123"
    assert result.source == PlatformSource.SLACK
