"""Демонстраційний прогін агента паркінгу: 3 діалоги українською.

Автор: Кушнір Андрій Назарович, група КН-31.
"""

import asyncio

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types

from parking_agent.agent import root_agent

load_dotenv("parking_agent/.env")

QUESTIONS = [
    "Скільки коштує паркування легкового авто на 3 години?",
    "А вантажівка вагою 8 тонн на 5 годин?",
    "Порахуй, будь ласка, стоянку легковика на 1.5 години.",
]


async def ask(runner, session_id, q):
    content = types.Content(role="user", parts=[types.Part(text=q)])
    async for event in runner.run_async(
        user_id="student", session_id=session_id, new_message=content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.function_call:
                    print(
                        f"  [tool call] {part.function_call.name}"
                        f"({dict(part.function_call.args)})"
                    )
                if part.function_response:
                    print(f"  [tool result] {part.function_response.response}")
                if part.text and event.is_final_response():
                    print(f"Агент: {part.text.strip()}")


async def main() -> None:
    runner = InMemoryRunner(agent=root_agent, app_name="parking")
    session = await runner.session_service.create_session(
        app_name="parking", user_id="student"
    )
    for i, q in enumerate(QUESTIONS, 1):
        print(f"\n=== Діалог {i} ===")
        print(f"Користувач: {q}")
        for attempt in range(6):  # ретраї на тимчасові 503/429
            try:
                await ask(runner, session.id, q)
                break
            except Exception as e:
                msg = str(e)
                if ("503" in msg or "UNAVAILABLE" in msg or "429" in msg) and attempt < 5:
                    await asyncio.sleep(5 * (attempt + 1))
                    continue
                raise


if __name__ == "__main__":
    asyncio.run(main())
