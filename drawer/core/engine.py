import os

from dotenv import load_dotenv

from drawer.core.client import AIClient
from drawer.core.context import ConversationContext
from drawer.core.prompts import SYSTEM_PROMPT


load_dotenv()


class DrawerEngine:

    def __init__(self):

        self.client = AIClient()
        self.context = ConversationContext()

        self.provider = os.getenv(
            "AI_PROVIDER", "local"
        ).lower()

        self.max_tokens = int(
            os.getenv("MAX_TOKENS", "1024")
        )

    async def generate(self, prompt):

        prompt = prompt.strip()

        if not prompt:
            return ""

        self.context.add_user(prompt)

        try:

            messages = self.context.get_messages()

            if self.provider == "claude":

                answer = await self.client.claude(
                    api_key=os.getenv("ANTHROPIC_API_KEY"),
                    model=os.getenv("CLAUDE_MODEL"),
                    messages=messages,
                    system=SYSTEM_PROMPT,
                    max_tokens=self.max_tokens
                )

            elif self.provider == "local":

                answer = await self.client.local(
                    base_url=os.getenv("LOCAL_BASE_URL"),
                    api_key=os.getenv("LOCAL_API_KEY"),
                    model=os.getenv("LOCAL_MODEL"),
                    messages=messages,
                    system=SYSTEM_PROMPT
                )

            else:
                raise ValueError(
                    f"Unsupported provider: {self.provider}"
                )

            self.context.add_assistant(answer)

            return answer

        except Exception:
            self.context.messages.pop()
            raise

    def new_conversation(self):
        self.context.clear()

    def switch_provider(self, provider):

        provider = provider.lower()

        if provider not in ("claude", "local"):
            raise ValueError("Invalid AI provider.")

        self.provider = provider
