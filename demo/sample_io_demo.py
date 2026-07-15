"""Runs a fixed batch of sample messages through the Reply Engine.

Produces deterministic, screenshot-friendly input/output pairs for the
progress report and documentation.

Run with:
    python demo/sample_io_demo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from reply_engine import build_default_engine  # noqa: E402

SAMPLE_MESSAGES = [
    "What is SafeX Solutions?",
    "How long does the internship last?",
    "Is this internship paid?",
    "Do we get a certificate at the end?",
    "How much is the registration fee?",
    "Who is my mentor?",
    "I forgot my portal password, help!",
    "asdkj random gibberish message xyz",
]


def main() -> None:
    engine = build_default_engine()
    kb = engine.knowledge_base

    print(f"Loaded {len(kb)} FAQ entries from {kb.csv_path.name}\n")
    print("=" * 70)

    for message in SAMPLE_MESSAGES:
        response = engine.get_reply(message)
        print(f"INPUT : {message}")
        print(f"OUTPUT: {response.reply}")
        print(
            f"        (matched={response.matched}, "
            f"faq_id={response.matched_faq_id}, "
            f"confidence={response.confidence:.2f}, "
            f"method={response.method_used})"
        )
        print("-" * 70)


if __name__ == "__main__":
    main()
