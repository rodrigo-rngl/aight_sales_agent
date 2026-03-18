import os
from openai import AsyncOpenAI

from src.exceptions.FailedAsyncOpenAIClientConnectionException import FailedAsyncOpenAIClientConnectionException


class OpenAIAPIConnectionHandler:
    def __init__(self):
        self.__api_key = os.getenv("OPENAI_API_KEY")

        self.client = self.__create_api_client()

    def __create_api_client(self) -> AsyncOpenAI:
        try:
            return AsyncOpenAI(
                api_key=self.__api_key
            )
        except Exception as e:
            raise FailedAsyncOpenAIClientConnectionException(
                'Exceção ao gerar conexão assíncrona com a API da OpenAI.') from e

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.client.close()
