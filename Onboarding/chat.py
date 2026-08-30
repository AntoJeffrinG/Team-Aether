import asyncio
import json
from service import handle_message


async def main():
    session_id = "terminal-session"
    print("\n" + "=" * 50)
    print(" 🌟 AETHER ONBOARDING BOT (Interactive Terminal)")
    print("=" * 50)
    print("Type your message and press Enter. Type 'exit' to quit.\n")

    # Initial greeting trigger
    first_resp = await handle_message(session_id, "Hello! I am ready to start onboarding.")
    print(f"🤖 Aether: {first_resp.message}\n")

    while True:
        try:
            user_input = input("👤 You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "q"):
                print("\nGoodbye! Exiting onboarding.")
                break

            response = await handle_message(session_id, user_input)

            print(f"\n🤖 Aether: {response.message}")
            print("-" * 50)
            print(f"📊 Progress: {response.completion_percentage}% | Complete: {response.onboarding_complete}")
            print("📋 Extracted Profile:")
            print(json.dumps(response.profile.model_dump(exclude_none=True), indent=2))
            print("-" * 50 + "\n")

            if response.onboarding_complete:
                print("🎉 Onboarding Completed Successfully! Here is your final profile:")
                print(json.dumps(response.profile.model_dump(exclude_none=True), indent=2))
                break

        except (KeyboardInterrupt, EOFError):
            print("\nSession ended.")
            break


if __name__ == "__main__":
    asyncio.run(main())
