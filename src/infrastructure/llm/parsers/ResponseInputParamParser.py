from typing import Literal
from openai.types.responses import ResponseInputParam


class ResponseInputParamParser:
    def parse(self, role: Literal['system', 'developer', 'user', 'assistant'], text: str) -> ResponseInputParam:
        response_input_param: ResponseInputParam = [
            {
                "role": role,
                "content": text
            }
        ]

        return response_input_param
