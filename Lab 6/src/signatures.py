"""RSA (>= 3072-bit) and ElGamal (2048-bit) digital signature schemes."""

from dataclasses import dataclass
import math
import secrets
from typing import Tuple

from .hash_algorithms import compute_md4, compute_md5

# Assigned 2048-bit safe prime p (RFC 3526 MODP Group 14) and generator g = 2
ELGAMAL_P = int(
    "323170060713110073001535134778251633624880571334890751745884"
    "34139269806834136210002792056362640164685458556357935330816928"
    "82902308057347262527355474246124574102620252791657297286270630"
    "03252634282131457669314142236542209411113486299916574782680342"
    "30553086349050635557712219187890332729569696129743856241741236"
    "23722519734640269185579776797682301462539793305801522685873076"
    "11975324364674758554607150438968449403661304976978128542959586"
    "59597567051283852132784468522925504568272879113720098931873959"
    "14337417583782600027803497319855206060753323412260325468408812"
    "0031105907484281003994966956119696956248629032338072839127039"
)
ELGAMAL_G = 2

_SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
    61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
)


def _is_probable_prime(n: int, rounds: int = 40) -> bool:
    """Check primality using trial division followed by Miller-Rabin."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    for p in _SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False

    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def generate_prime(bits: int) -> int:
    """Generate a probable prime with the exact requested bit length."""
    while True:
        candidate = secrets.randbits(bits)
        candidate |= (1 << (bits - 1)) | 1
        if _is_probable_prime(candidate):
            return candidate


@dataclass
class RSAKeyPair:
    """RSA key pair parameters for digital signature generation and verification."""

    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int


@dataclass
class RSASignatureResult:
    """Intermediate and final outputs for an RSA-MD5 digital signature."""

    md5_hex: str
    hash_dec: int
    signature: int
    recovered_hash: int
    valid: bool


@dataclass
class ElGamalKeyPair:
    """ElGamal key pair parameters over the assigned 2048-bit prime p and g = 2."""

    p: int
    g: int
    x: int
    y: int


@dataclass
class ElGamalSignatureResult:
    """Intermediate and final outputs for an ElGamal-MD4 digital signature."""

    md4_hex: str
    hash_dec: int
    k: int
    r: int
    s: int
    v1: int
    v2: int
    bounds_valid: bool
    valid: bool


def generate_rsa_keypair(modulus_bits: int = 3072, e: int = 65537) -> RSAKeyPair:
    """Generate an RSA key pair with n having at least modulus_bits bits."""
    prime_bits = modulus_bits // 2
    while True:
        p = generate_prime(prime_bits)
        q = generate_prime(modulus_bits - prime_bits)
        if p == q:
            continue
        n = p * q
        if n.bit_length() < modulus_bits:
            continue
        phi = (p - 1) * (q - 1)
        if math.gcd(e, phi) != 1:
            continue
        d = pow(e, -1, phi)
        return RSAKeyPair(p=p, q=q, n=n, phi=phi, e=e, d=d)


def rsa_sign_md5(message: str, keys: RSAKeyPair) -> Tuple[str, int, int]:
    """Compute MD5 decimal digest and RSA signature s = h^d mod n."""
    md5_hex, h = compute_md5(message)
    signature = pow(h, keys.d, keys.n)
    return md5_hex, h, signature


def rsa_verify_md5(message: str, signature: int, e: int, n: int) -> RSASignatureResult:
    """Verify RSA signature against the MD5 digest of message."""
    md5_hex, h = compute_md5(message)
    recovered = pow(signature, e, n)
    return RSASignatureResult(
        md5_hex=md5_hex,
        hash_dec=h,
        signature=signature,
        recovered_hash=recovered,
        valid=(recovered == h),
    )


def generate_elgamal_keypair(p: int = ELGAMAL_P, g: int = ELGAMAL_G) -> ElGamalKeyPair:
    """Generate private exponent x in [2, p - 2] and public key y = g^x mod p."""
    x = secrets.randbelow(p - 3) + 2
    y = pow(g, x, p)
    return ElGamalKeyPair(p=p, g=g, x=x, y=y)


def elgamal_sign_md4(message: str, keys: ElGamalKeyPair) -> Tuple[str, int, int, int, int]:
    """Compute MD4 decimal digest and ElGamal signature (r, s)."""
    md4_hex, h = compute_md4(message)
    p_minus_1 = keys.p - 1
    while True:
        k = secrets.randbelow(keys.p - 3) + 2
        if math.gcd(k, p_minus_1) != 1:
            continue
        r = pow(keys.g, k, keys.p)
        k_inv = pow(k, -1, p_minus_1)
        s = ((h - keys.x * r) * k_inv) % p_minus_1
        if s != 0:
            return md4_hex, h, k, r, s


def elgamal_verify_md4(
    message: str,
    r: int,
    s: int,
    y: int,
    p: int = ELGAMAL_P,
    g: int = ELGAMAL_G,
    k: int = 0,
) -> ElGamalSignatureResult:
    """Verify ElGamal signature (r, s) against the MD4 digest of message."""
    md4_hex, h = compute_md4(message)
    bounds_valid = (0 < r < p) and (0 < s < p - 1)
    v1 = (pow(y, r, p) * pow(r, s, p)) % p
    v2 = pow(g, h, p)
    valid = bounds_valid and (v1 == v2)
    return ElGamalSignatureResult(
        md4_hex=md4_hex,
        hash_dec=h,
        k=k,
        r=r,
        s=s,
        v1=v1,
        v2=v2,
        bounds_valid=bounds_valid,
        valid=valid,
    )
