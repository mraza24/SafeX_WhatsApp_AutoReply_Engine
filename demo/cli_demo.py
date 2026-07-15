"""Interactive command-line demo for the SafeX Automated Reply Engine.

Run with:
    python demo/cli_demo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Allow running directly from a checkout without installing the package.
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from reply_engine import build_default_engine  # noqa: E402

BANNER = """
==========================================================
 SafeX WhatsApp Auto-Reply Bot - Reply Engine (CLI Demo)
 Type a question about SafeX. Type 'exit' to quit.
==========================================================
"""


def main() -> None:
    engine = build_default_engine()
    print(BANNER)
    print(f"Loaded {len(engine.knowledge_base)} FAQ entries.\n")

    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not message:
            continue
        if message.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        response = engine.get_reply(message)
        print(f"Bot: {response.reply}")
        print(
            f"     [matched={response.matched} "
            f"faq_id={response.matched_faq_id} "
            f"confidence={response.confidence:.2f} "
            f"method={response.method_used}]\n"
        )


if __name__ == "__main__":
    main()
