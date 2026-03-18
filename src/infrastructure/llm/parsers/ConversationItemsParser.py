from typing import Dict, List
from openai.types.conversations import ConversationItem, Message
from openai.types.responses import ResponseInputText, ResponseOutputText

from src.config.logger_config import setup_logger
logger = setup_logger(name="ConversationItemsParser")


class ConversationItemsParser:
    def parse(self, items: List[ConversationItem]) -> List[Dict[str, str]]:
        if not items:
            logger.info("ConversationItemsParser: Lista de mensagens vazia recebida para parse.")
            return []

        assembled: List[Dict[str, str]] = []

        for item in items:
            if not isinstance(item, Message):
                continue

            if item.role not in {"user", "assistant"}:
                continue

            if item.content and (isinstance(item.content[0], ResponseInputText) or isinstance(item.content[0], ResponseOutputText)):
                assembled.append(
                    {"role": item.role, "content": item.content[0].text})

        return assembled
