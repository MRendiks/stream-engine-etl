from openai import AsyncOpenAI


class LLMAPIService:

    def __init__(self, *args, **kwargs):
        self.base_url = kwargs.get("llm_api_url")
        self.client = AsyncOpenAI(api_key=kwargs.get("api_key"), base_url=self.base_url, timeout=60)

    async def get(self, sys_prompt, user_prompt, model="Qwen2.5-14B", **kwargs):
        messages = [
            {
                "role": "system",
                "content": sys_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]

        response = await self.client.chat.completions.create(
            messages=messages,
            model=model,
            max_tokens=kwargs.get("max_tokens", 512),
            temperature=kwargs.get("temperature", 0)
        )
        content = response.choices[0].message.content

        return content
