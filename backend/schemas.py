from pydantic import BaseModel, Field
from typing import Any, Dict, Optional
from enum import Enum
from datetime import datetime

class PlatformSource(str, Enum):
    DISCORD = "DISCORD"
    SLACK = "SLACK"
    WHATSAPP = "WHATSAPP"
    EMAIL = "EMAIL"

class BaseIngestPayload(BaseModel):
    provider_id: str
    source: PlatformSource
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)

# Distinct provider shapes for validation
class DiscordMessageCreate(BaseModel):
    id: str
    content: str
    author: Dict[str, Any]
    embeds: list = []
    timestamp: datetime

class SlackEventCallback(BaseModel):
    client_msg_id: str
    text: str
    user: str
    ts: str # Slack timestamps are often string floats
    blocks: list = []

class WhatsAppMessage(BaseModel):
    id: str
    from_: str = Field(alias="from")
    timestamp: str
    text: Dict[str, str]

class NexusMessage(BaseModel):
    provider_id: str
    source: PlatformSource
    content: str
    author_id: str
    timestamp: datetime
    metadata: Dict[str, Any]

def normalize_payload(payload: Dict[str, Any], source: PlatformSource) -> NexusMessage:
    if source == PlatformSource.DISCORD:
        discord_msg = DiscordMessageCreate(**payload)
        return NexusMessage(
            provider_id=discord_msg.id,
            source=source,
            content=discord_msg.content,
            author_id=discord_msg.author.get("id", "unknown"),
            timestamp=discord_msg.timestamp,
            metadata={"embeds": discord_msg.embeds, "author": discord_msg.author}
        )
    elif source == PlatformSource.SLACK:
        slack_msg = SlackEventCallback(**payload)
        return NexusMessage(
            provider_id=slack_msg.client_msg_id,
            source=source,
            content=slack_msg.text,
            author_id=slack_msg.user,
            timestamp=datetime.fromtimestamp(float(slack_msg.ts)),
            metadata={"blocks": slack_msg.blocks}
        )
    elif source == PlatformSource.WHATSAPP:
        wa_msg = WhatsAppMessage(**payload)
        return NexusMessage(
            provider_id=wa_msg.id,
            source=source,
            content=wa_msg.text.get("body", ""),
            author_id=wa_msg.from_,
            timestamp=datetime.fromtimestamp(int(wa_msg.timestamp)),
            metadata={}
        )
    else:
        raise ValueError(f"Unsupported platform source: {source}")
