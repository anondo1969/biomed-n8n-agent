"""
title: BioMed n8n Agent
author: BioMed Project
version: 1.0.0
description: Connect OpenWebUI to n8n BioMed Research Agent
"""

from typing import Optional, Callable, Awaitable
from pydantic import BaseModel, Field
import requests
import time


class Pipe:
    """BioMed n8n Agent - Connects to n8n workflow for biomedical research."""
    
    class Valves(BaseModel):
        """Configuration - Edit these in OpenWebUI Admin > Functions > Settings"""
        
        # IMPORTANT: Use 'n8n' (Docker container name), NOT 'localhost'
        n8n_url: str = Field(
            default="http://n8n:5678/webhook/biomed-agent",
            description="n8n webhook URL (use 'n8n' for Docker)"
        )
        
        # Just the token, NOT 'Bearer token'
        # Must match N8N_WEBHOOK_BEARER_TOKEN in .env
        n8n_bearer_token: str = Field(
            default="",
            description="Webhook auth token (from .env, without 'Bearer' prefix)"
        )
        
        timeout: int = Field(
            default=120,
            description="Request timeout in seconds"
        )

    def __init__(self):
        self.type = "pipe"
        self.id = "biomed_n8n_agent"
        self.name = "🧬 BioMed Research Agent"
        self.valves = self.Valves()

    async def pipe(
        self,
        body: dict,
        __user__: dict = None,
        __event_emitter__: Callable[[dict], Awaitable[None]] = None
    ) -> str:
        """Process user message through n8n BioMed Agent."""
        
        # Get user message
        messages = body.get("messages", [])
        if not messages:
            return "Please enter a biomedical query."
        
        user_message = messages[-1].get("content", "").strip()
        if not user_message:
            return "Please enter a biomedical query."
        
        # Generate session ID for conversation memory
        user_id = __user__.get("id", "anon") if __user__ else "anon"
        session_id = f"{user_id}-{int(time.time())}"
        
        # Build request
        headers = {"Content-Type": "application/json"}
        if self.valves.n8n_bearer_token:
            headers["Authorization"] = f"Bearer {self.valves.n8n_bearer_token}"
        
        payload = {
            "chatInput": user_message,
            "sessionId": session_id
        }
        
        # Status update
        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {"status": "in_progress", "description": "🔬 Searching biomedical databases...", "done": False}
            })
        
        # Make request to n8n
        try:
            response = requests.post(
                self.valves.n8n_url,
                json=payload,
                headers=headers,
                timeout=self.valves.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"status": "complete", "description": "✅ Done", "done": True}
                })
            
            return result.get("output", str(result))
            
        except requests.exceptions.Timeout:
            return "⏱️ Request timed out. Try a simpler query."
        except requests.exceptions.ConnectionError:
            return "🔌 Cannot connect to n8n. Check if services are running."
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                return "🔐 Authentication failed. Check bearer token in settings."
            elif e.response.status_code == 404:
                return "🔍 Webhook not found. Check if workflow is active in n8n."
            return f"❌ HTTP Error: {e.response.status_code}"
        except Exception as e:
            return f"❌ Error: {str(e)}"