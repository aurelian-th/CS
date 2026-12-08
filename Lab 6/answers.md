# Oral Defense & Control Questions Guide — Laboratory Work 6
## Hash Functions and Digital Signatures: RSA-MD5 and ElGamal-MD4

**Student:** Tihon Aurelian-Mihai  
**Group:** FAF-241  
**Variant:** 25  
**Supervisor:** asis. univ. Zaica Maia  

---

### Question 1: What are the three fundamental security properties of a cryptographic hash function?

**Answer:**
A cryptographic hash function $H: \{0, 1\}^* \to \{0, 1\}^n$ maps arbitrary-length messages to fixed-length $n$-bit digests and must satisfy three core security requirements:
1. **Preimage resistance (one-wayness):** Given a hash output $y$, it is computationally infeasible to find any input $m$ such that $H(m) = y$. Brute-force search requires approximately $2^n$ evaluations.
2. **Second-preimage resistance (weak collision resistance):** Given a specific message $m_1$, it is computationally infeasible to find a distinct message $m_2 \ne m_1$ such that $H(m_1) = H(m_2)$. Exhaustive search requires approximately $2^n$ evaluations.
3. **Collision resistance (strong collision resistance):** It is computationally infeasible to find *any* pair of distinct messages $(m_1, m_2)$ with $m_1 \ne m_2$ such that $H(m_1) = H(m_2)$. Due to the birthday paradox, generic collision search requires approximately $2^{n/2}$ evaluations.

---

### Question 2: Why is collision resistance harder to maintain than preimage resistance (the birthday bound)?

**Answer:**
For an $n$-bit digest, finding a preimage for a fixed target $y$ requires testing roughly $2^n$ candidates independently. In contrast, finding *any* collision among $q$ random hashes compares $\binom{q}{2} = \frac{q(q-1)}{2}$ pairs simultaneously. Setting $\frac{q^2}{2} \approx 2^n$ yields $q \approx 2^{n/2}$. Consequently, a 128-bit digest such as MD4 or MD5 offers at most $2^{64}$ generic birthday-attack collision security, whereas SHA-256 ($n = 256$) provides $2^{128}$ bits of collision resistance.

---

### Question 3: How are MD4 and MD5 constructed internally, and why are they considered cryptographically broken today?

**Answer:**
Both MD4 (Ronald Rivest, 1990) and MD5 (Ronald Rivest, 1992) follow the **Merkle-Damgård** iterative compression structure:
- The input message is padded with a `1` bit, zero bits until the length is congruent to $448 \pmod{512}$, and a 64-bit little-endian original length field.
- The 512-bit blocks are processed sequentially by a compression function updating four 32-bit state words $(A, B, C, D)$ initialized to fixed constants (`0x67452301`, `0xefcdab89`, `0x98badcfe`, `0x10325476`), producing a 128-bit digest.
- **MD4** executes 3 rounds of 16 operations (48 steps total); **MD5** strengthens this to 4 rounds of 16 operations (64 steps total) with per-step additive constants derived from $\lfloor 2^{32} |\sin(i)| \rfloor$.

Both algorithms are broken with respect to collision resistance:
- **MD4** collisions can be constructed analytically in fractions of a second ($< 2^{20}$ operations, demonstrated by Dobbertin and Wang et al.).
- **MD5** collisions were broken by Xiaoyun Wang and Hongbo Yu (2004/2005) and refined to chosen-prefix collisions in seconds on commodity hardware, enabling forged X.509 certificates (Sotirov et al., 2008). Modern standards mandate SHA-2 (SHA-256, SHA-384, SHA-512) or SHA-3.

---

### Question 4: How do RSA encryption and RSA digital signatures differ in key usage?

**Answer:**
RSA encryption provides **confidentiality**, whereas RSA digital signatures provide **authentication, data integrity, and non-repudiation**:
- **RSA Encryption:** The sender uses the recipient's **public key** $(e, n)$ to compute $c = m^e \bmod n$, and only the recipient can decrypt using their **private key** $(d, n)$ via $m = c^d \bmod n$.
- **RSA Digital Signature:** The signer computes a cryptographic hash $h = H(m)$ and applies their **private key** $(d, n)$ to produce the signature $s = h^d \bmod n$. Any verifier can use the signer's **public key** $(e, n)$ to compute $h' = s^e \bmod n$ and verify $h' = H(m)$.

Because $m$ itself is not hidden, digital signatures establish who produced the message and guarantee that even a single-bit modification invalidates the signature.

---

### Question 5: Why does Laboratory Work 6 require an RSA modulus of at least 3072 bits instead of 2048 bits?

**Answer:**
According to NIST SP 800-57, a 2048-bit RSA modulus provides approximately 112 bits of symmetric-equivalent security against the General Number Field Sieve (GNFS), whereas a **3072-bit** RSA modulus ($p, q$ of 1536 bits each) provides **128 bits of security**. Long-term digital signatures and root Certification Authorities commonly require at least 128-bit security strength to protect against advances in integer factorization over multi-year signature lifetimes.

---

### Question 6: Why is the "hash-then-sign" paradigm essential instead of signing the raw message directly?

**Answer:**
1. **Arbitrary message length:** Raw asymmetric primitives such as RSA ($h < n$) and ElGamal ($h < p - 1$) can only process integers bounded by the modulus. Hashing compresses an arbitrarily large message (such as the 3023-character Lab 2 plaintext) into a fixed 128-bit integer smaller than both $n$ and $p$.
2. **Computational efficiency:** Modular exponentiation over 3072-bit or 2048-bit numbers is expensive; computing a single fast hash followed by one exponentiation avoids splitting messages into hundreds of blocks.
3. **Prevention of algebraic attacks:** Textbook signing without hashing or padding is malleable under multiplicative homomorphisms (for example, $s_1 \cdot s_2 \equiv (m_1 \cdot m_2)^d \pmod n$ allows existential forgery).

---

### Question 7: How do ElGamal signature generation and verification work mathematically?

**Answer:**
Given a safe prime $p$, generator $g$, signer private key $x \in [2, p - 2]$, and public key $y = g^x \bmod p$:
- **Signing $h = H(m)$:** The signer selects a fresh random ephemeral key $k \in [2, p - 2]$ with $\gcd(k, p - 1) = 1$, computes $r = g^k \bmod p$ and $s = (h - x \cdot r) k^{-1} \bmod (p - 1)$. (If $s = 0$, a new $k$ is chosen.)
- **Verification:** The verifier checks $0 < r < p$ and $0 < s < p - 1$, then verifies:
  $$y^r \cdot r^s \equiv (g^x)^r \cdot (g^k)^s \equiv g^{xr + ks} \equiv g^{xr + (h - xr)} \equiv g^h \pmod p$$
Equality holds because arithmetic in the exponent operates modulo $\phi(p) = p - 1$ by Fermat's Little Theorem.

---

### Question 8: What happens if the ephemeral secret $k$ is reused across two ElGamal signatures?

**Answer:**
Reusing the identical ephemeral key $k$ for two distinct message hashes $h_1$ and $h_2$ completely compromises the signer's private key $x$. Both signatures share the identical component $r = g^k \bmod p$, alerting any observer immediately:
$$s_1 \equiv (h_1 - x r) k^{-1} \pmod{p - 1}, \quad s_2 \equiv (h_2 - x r) k^{-1} \pmod{p - 1}$$
Subtracting the two equations eliminates $x r$:
$$s_1 - s_2 \equiv (h_1 - h_2) k^{-1} \pmod{p - 1} \implies k \equiv (h_1 - h_2)(s_1 - s_2)^{-1} \pmod{p - 1}$$
Once $k$ is recovered (handling small common divisors $\gcd(s_1 - s_2, p - 1)$ via brute force over the small factor if needed), the attacker directly solves for the private key:
$$x \equiv (h_1 - k \cdot s_1) r^{-1} \pmod{p - 1}$$
Therefore, every ElGamal signature must generate a cryptographically unpredictable, single-use $k$.
