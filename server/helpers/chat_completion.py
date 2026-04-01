from dotenv import load_dotenv
from prompts.chat_prompt import system_prompt
from services import chunk_service
from schemas.chat_schemas import ChatResponse
from core.llm_client import client as LLMClient
from core.exceptions import AppException

load_dotenv()


class ChatCompletion:
    def __init__(self):
        self.client = LLMClient
        self.model = "gemini-2.5-flash"

    def reply(self, message: str, tenant_id: int):

        chunks = chunk_service.retrieve_relevant_chunks(message, tenant_id)

        try:
            response = self.client.chat.completions.parse(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "system",
                        "content": f"Tenant Documents Context:\n{chunks}",
                    },
                    {
                        "role": "user",
                        "content": message,
                    },
                ],
                response_format=ChatResponse,
            )
            return response.choices[0].message.parsed
        except Exception as e:
            raise AppException(message=e.body["message"], status_code=e.body["code"])
