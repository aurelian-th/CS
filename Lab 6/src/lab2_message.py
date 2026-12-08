"""Loader for the decrypted plaintext message m obtained in Laboratory Work 2."""

import os
import sys

_SRC_DIR = os.path.dirname(os.path.abspath(__file__))
_LAB6_DIR = os.path.dirname(_SRC_DIR)
_LAB2_DIR = os.path.join(os.path.dirname(_LAB6_DIR), "Lab 2")
_DATA_MESSAGE_PATH = os.path.join(_LAB6_DIR, "data", "message_m.txt")


def load_lab2_message() -> str:
    """Load the Variant 25 decrypted plaintext obtained in Laboratory Work 2."""
    if os.path.exists(_DATA_MESSAGE_PATH):
        with open(_DATA_MESSAGE_PATH, "r", encoding="utf-8") as handle:
            return handle.read()

    if os.path.isdir(_LAB2_DIR):
        if _LAB2_DIR not in sys.path:
            sys.path.insert(0, _LAB2_DIR)
        from src.solver import ORIGINAL_DECODE, SubstitutionState  # type: ignore
        from src.variants import get_variant  # type: ignore

        ciphertext, _, _ = get_variant(25)
        return SubstitutionState(ORIGINAL_DECODE).decode_clean_plaintext(ciphertext)

    raise FileNotFoundError("Could not locate Laboratory Work 2 plaintext message.")
