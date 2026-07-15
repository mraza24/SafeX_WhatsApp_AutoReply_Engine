"""SafeX Automated Reply Engine — FastAPI integration layer.

This package is a thin HTTP wrapper around the ``reply_engine`` package.
All matching/business logic lives there; nothing here should reimplement
it — routes just validate input, call the engine, and serialize output.
"""
