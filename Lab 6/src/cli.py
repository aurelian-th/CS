"""Interactive console and command-line interface for hash functions and digital signatures."""

import argparse
import os
import subprocess
import sys

from .hash_algorithms import compute_md4, compute_md5, select_hash_index
from .lab2_message import load_lab2_message
from .signatures import (
    ELGAMAL_G,
    ELGAMAL_P,
    elgamal_sign_md4,
    elgamal_verify_md4,
    generate_elgamal_keypair,
    generate_rsa_keypair,
    rsa_sign_md5,
    rsa_verify_md5,
)


def _preview_int(value: int, edge: int = 24) -> str:
    """Format large integers cleanly using prefix...suffix notation."""
    text = str(value)
    if len(text) <= edge * 2 + 3:
        return text
    return f"{text[:edge]}...{text[-edge:]} ({len(text)} digits, {value.bit_length()} bits)"


def show_message_and_hashes(message: str) -> None:
    """Display Lab 2 message summary and MD5/MD4 digests."""
    idx = select_hash_index(25)
    md5_hex, md5_dec = compute_md5(message)
    md4_hex, md4_dec = compute_md4(message)

    print(f"Selected hash index i = (25 mod 24) + 1 = {idx}")
    print(f"  Task 2 algorithm: MD5")
    print(f"  Task 3 algorithm: MD4")
    print(f"Message length: {len(message)} characters, {len(message.encode('utf-8'))} UTF-8 bytes")
    print(f"Message preview: {message[:72]}...")
    print(f"MD5 hex: {md5_hex}")
    print(f"MD5 dec: {md5_dec}")
    print(f"MD4 hex: {md4_hex}")
    print(f"MD4 dec: {md4_dec}")


def run_rsa_workflow(message: str, include_tamper: bool = False) -> None:
    """Execute 3072-bit RSA key generation, MD5 signing, and verification."""
    print("Generating 3072-bit RSA key pair...")
    keys = generate_rsa_keypair(modulus_bits=3072)
    md5_hex, h_dec, signature = rsa_sign_md5(message, keys)
    result = rsa_verify_md5(message, signature, keys.e, keys.n)

    print("RSA digital signature with MD5:")
    print(f"  Prime p:         {_preview_int(keys.p)}")
    print(f"  Prime q:         {_preview_int(keys.q)}")
    print(f"  Modulus n:       {_preview_int(keys.n)}")
    print(f"  Totient phi(n):  {_preview_int(keys.phi)}")
    print(f"  Public exponent: {keys.e}")
    print(f"  Private key d:   {_preview_int(keys.d)}")
    print(f"  MD5 hex:         {md5_hex}")
    print(f"  Hash decimal h:  {h_dec}")
    print(f"  Signature s:     {_preview_int(signature)}")
    print(f"  Recovered hash:  {result.recovered_hash}")
    print(f"  Valid:           {result.valid}")

    if include_tamper:
        tampered = "X" + message[1:]
        tamper_res = rsa_verify_md5(tampered, signature, keys.e, keys.n)
        print(f"  Tampered hash:   {tamper_res.hash_dec}")
        print(f"  Tamper valid:    {tamper_res.valid}")


def run_elgamal_workflow(message: str, include_tamper: bool = False) -> None:
    """Execute 2048-bit ElGamal key generation, MD4 signing, and verification."""
    keys = generate_elgamal_keypair(p=ELGAMAL_P, g=ELGAMAL_G)
    md4_hex, h_dec, k, r, s = elgamal_sign_md4(message, keys)
    result = elgamal_verify_md4(message, r, s, keys.y, keys.p, keys.g, k=k)

    print("ElGamal digital signature with MD4:")
    print(f"  Prime p:         {_preview_int(keys.p)}")
    print(f"  Generator g:     {keys.g}")
    print(f"  Private key x:   {_preview_int(keys.x)}")
    print(f"  Public key y:    {_preview_int(keys.y)}")
    print(f"  Ephemeral k:     {_preview_int(k)}")
    print(f"  MD4 hex:         {md4_hex}")
    print(f"  Hash decimal h:  {h_dec}")
    print(f"  Signature r:     {_preview_int(r)}")
    print(f"  Signature s:     {_preview_int(s)}")
    print(f"  Check v1:        {_preview_int(result.v1)}")
    print(f"  Check v2:        {_preview_int(result.v2)}")
    print(f"  Bounds valid:    {result.bounds_valid}")
    print(f"  Valid:           {result.valid}")

    if include_tamper:
        tampered = "X" + message[1:]
        tamper_res = elgamal_verify_md4(tampered, r, s, keys.y, keys.p, keys.g, k=k)
        print(f"  Tampered hash:   {tamper_res.hash_dec}")
        print(f"  Tamper v2:       {_preview_int(tamper_res.v2)}")
        print(f"  Tamper valid:    {tamper_res.valid}")


def run_wolfram_script() -> None:
    """Execute the Wolfram Mathematica script if wolframscript is installed."""
    lab_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    script_path = os.path.join(lab_dir, "wolfram", "lab6_signatures.wl")
    if not os.path.exists(script_path):
        print(f"Error: Wolfram script not found at {script_path}.")
        return
    try:
        completed = subprocess.run(
            ["wolframscript", "-file", script_path],
            check=False,
        )
        if completed.returncode != 0:
            print(f"Error: wolframscript exited with status {completed.returncode}.")
    except FileNotFoundError:
        print("Error: wolframscript executable was not found in PATH.")


def _prompt_message(default_message: str) -> str:
    """Prompt user for a custom message or keep the Lab 2 message."""
    try:
        raw = input("Enter custom message or press enter to use Lab 2 plaintext: ")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting")
        sys.exit(0)
    return raw if raw else default_message


def run_interactive() -> None:
    """Run the interactive console menu."""
    active_message = load_lab2_message()

    while True:
        print("\nHash functions and digital signatures")
        print("  1. Generate RSA keys, sign and verify with MD5")
        print("  2. Generate ElGamal keys, sign and verify with MD4")
        print("  3. Run both RSA and ElGamal workflows")
        print("  4. Run tamper detection check")
        print("  5. Show message and decimal hash digests")
        print("  6. Change active message")
        print("  7. Run Wolfram Mathematica script")
        print("  0. Exit")

        try:
            choice = input("\nSelect option: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting")
            break

        if choice == "1":
            print()
            run_rsa_workflow(active_message)
        elif choice == "2":
            print()
            run_elgamal_workflow(active_message)
        elif choice == "3":
            print()
            run_rsa_workflow(active_message)
            print()
            run_elgamal_workflow(active_message)
        elif choice == "4":
            print()
            run_rsa_workflow(active_message, include_tamper=True)
            print()
            run_elgamal_workflow(active_message, include_tamper=True)
        elif choice == "5":
            print()
            show_message_and_hashes(active_message)
        elif choice == "6":
            active_message = _prompt_message(load_lab2_message())
            print(f"Active message updated ({len(active_message)} characters).")
        elif choice == "7":
            print()
            run_wolfram_script()
        elif choice == "0":
            break
        else:
            print("Invalid selection, please try again.")


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="Digital signature generation and verification using MD5/RSA and MD4/ElGamal"
    )
    parser.add_argument("--rsa", action="store_true", help="Run Task 2 RSA-MD5 signature workflow")
    parser.add_argument("--elgamal", action="store_true", help="Run Task 3 ElGamal-MD4 signature workflow")
    parser.add_argument("--all", action="store_true", help="Run both RSA and ElGamal workflows")
    parser.add_argument("--hashes", action="store_true", help="Print MD5 and MD4 digests of the message")
    parser.add_argument("--tamper", action="store_true", help="Include tampered message verification check")
    parser.add_argument("--wolfram", action="store_true", help="Execute Wolfram Mathematica script")
    parser.add_argument("--message", "-m", type=str, help="Custom message string instead of Lab 2 plaintext")

    args = parser.parse_args()

    if not any([args.rsa, args.elgamal, args.all, args.hashes, args.wolfram]):
        run_interactive()
        return

    message = args.message if args.message is not None else load_lab2_message()

    if args.hashes:
        show_message_and_hashes(message)
        if args.rsa or args.elgamal or args.all or args.wolfram:
            print()

    if args.all or args.rsa:
        run_rsa_workflow(message, include_tamper=args.tamper)
        if args.all or args.elgamal or args.wolfram:
            print()

    if args.all or args.elgamal:
        run_elgamal_workflow(message, include_tamper=args.tamper)
        if args.wolfram:
            print()

    if args.wolfram:
        run_wolfram_script()
