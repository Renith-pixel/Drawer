import httpx


class AIClient:

    def __init__(self, timeout=120):
        self.timeout = timeout

    async def claude(
        self,
        api_key,
        model,
        messages,
        system,
        max_tokens=1024
    ):

        if not api_key:
            raise ValueError("Claude API key is missing.")

        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": messages
        }

        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:

            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload
            )

            response.raise_for_status()
            data = response.json()

        return "".join(
            block["text"]
            for block in data["content"]
            if block["type"] == "text"
        )

    async def local(
        self,
        base_url,
        api_key,
        model,
        messages,
        system,
        max_tokens=None
    ):

        if not base_url or not model:
            raise ValueError(
                "Local AI URL or model name is missing."
            )

        headers = {
            "Authorization": f"Bearer {api_key or 'local'}"
        }

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": system
                },
                *messages
            ],
            "stream": False
        }

        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:

            response = await client.post(
                f"{base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload
            )

            response.raise_for_status()
            data = response.json()

        return data["choices"][0]["message"]["content"]

    async def openrouter(
        self,
        api_key,
        model,
        messages,
        system,
        max_tokens=1024
    ):

        if not api_key:
            raise ValueError("OpenRouter API key is missing.")

        if not model:
            raise ValueError("OpenRouter model is missing.")

        return await self.local(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            model=model,
            messages=messages,
            system=system,
            max_tokens=max_tokens
        )
