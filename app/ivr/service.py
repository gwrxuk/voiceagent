"""Conversational IVR - dialogue state and response logic."""
import logging
import re
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)


class IVRState(str, Enum):
    """IVR conversation states."""
    GREETING = "greeting"
    MAIN_MENU = "main_menu"
    HANDLING_REQUEST = "handling_request"
    GOODBYE = "goodbye"


class IVRService:
    """Simple conversational IVR with state machine."""

    def __init__(self):
        self.state = IVRState.GREETING
        self._intent: Optional[str] = None

    def reset(self) -> None:
        """Reset IVR to initial state."""
        self.state = IVRState.GREETING
        self._intent = None

    def process(self, user_text: str) -> str:
        """Process user input and return agent response."""
        text = user_text.lower().strip()
        if not text:
            return self._get_prompt()

        if self.state == IVRState.GREETING:
            self.state = IVRState.MAIN_MENU
            return (
                "Hello! I'm your voice assistant. "
                "You can ask me for help, say 'menu' for options, or 'goodbye' to end. How can I help you?"
            )

        if self.state == IVRState.MAIN_MENU or self.state == IVRState.HANDLING_REQUEST:
            if self._is_goodbye(text):
                self.state = IVRState.GOODBYE
                return "Goodbye! Have a great day."
            if "menu" in text or "options" in text or "help" in text:
                self.state = IVRState.MAIN_MENU
                return (
                    "Main menu. You can say: 'help' for assistance, "
                    "'repeat' to hear this again, or 'goodbye' to end the call."
                )
            if "repeat" in text:
                return self._get_prompt()

            self.state = IVRState.HANDLING_REQUEST
            return self._handle_intent(text)

        if self.state == IVRState.GOODBYE:
            return "The call has ended. Goodbye."

        return "I didn't catch that. Could you please repeat?"

    def _is_goodbye(self, text: str) -> bool:
        return bool(
            re.search(r"\b(goodbye|bye|exit|quit|end call|hang up)\b", text)
        )

    def _handle_intent(self, text: str) -> str:
        """Map user intent to response."""
        if re.search(r"\b(hello|hi|hey)\b", text):
            return "Hi there! What can I do for you?"
        if re.search(r"\b(thanks|thank you)\b", text):
            return "You're welcome! Anything else?"
        if re.search(r"\b(time|what time)\b", text):
            from datetime import datetime
            return f"The current time is {datetime.now().strftime('%I:%M %p')}."
        if re.search(r"\b(weather|temperature)\b", text):
            return "I don't have access to weather data. You could try a weather app or website."
        return (
            f"I heard you say: '{text}'. "
            "I'm a simple demo agent. For production, connect me to an LLM or custom logic."
        )

    def _get_prompt(self) -> str:
        if self.state == IVRState.GREETING:
            return "Hello! Welcome. How can I help you today?"
        return "How can I help you?"
