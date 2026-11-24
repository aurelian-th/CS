# Oral Defense & Control Questions Guide — Laboratory Work 5
## Public Key Cryptography: RSA, ElGamal, and Diffie-Hellman Key Exchange

**Student:** Tihon Aurelian-Mihai  
**Group:** FAF-241  
**Supervisor:** asis. univ. Zaica Maia  

---

### Question 1: What is the fundamental difference between symmetric and asymmetric (public-key) cryptography?

**Answer:**
Symmetric cryptography utilizes a single, shared secret key for both encryption and decryption operations (for example, DES, AES). Both communicating parties must establish this secret key beforehand over a secure channel, creating the classical $O(n^2)$ key-distribution scaling problem for $n$ participants.

Asymmetric (public-key) cryptography, introduced by Whitfield Diffie and Martin Hellman in 1976, utilizes mathematically linked key pairs:
- **Public key ($K_{\text{pub}}$):** Published openly and accessible to any party; utilized for encryption or signature verification.
- **Private key ($K_{\text{priv}}$):** Kept strictly confidential by the owner; utilized for decryption or signature generation.

This decouples message encryption from secret key transmission. A communication network of $n$ entities requires only $2n$ total keys ($n$ key pairs) rather than $n(n - 1)/2$ shared secret keys.

---

### Question 2: What is a one-way trapdoor function, and how is it embodied in RSA?

**Answer:**
A one-way trapdoor function is a mathematical mapping $f: X \to Y$ that is computationally straightforward to compute for any input $x$, but practically infeasible to invert (finding $x$ given $y = f(x)$) unless specialized auxiliary information—termed the "trapdoor"—is known. Given the trapdoor $K$, the inverse $f_K^{-1}(y) = x$ becomes computationally trivial.

In RSA, the forward mapping is modular exponentiation:
$$c = f(m) = m^e \pmod n$$
Given only the public parameters $(e, n)$, calculating the $e$-th modular root of $c$ modulo composite $n$ is computationally equivalent to integer factorization of $n = p \cdot q$. However, the trapdoor consists of the prime factors $p$ and $q$, which allow computing Euler's totient function:
$$\phi(n) = (p - 1)(q - 1)$$
With $\phi(n)$ known, the trapdoor inverter computes the modular inverse:
$$d \equiv e^{-1} \pmod{\phi(n)}$$
allowing efficient inversion via $m = c^d \pmod n$.

---

### Question 3: How does RSA key generation operate, and why must $p$ and $q$ be destroyed or protected?

**Answer:**
1. **Prime selection:** Two large, distinct primes $p$ and $q$ of equal bit length (e.g., 1024 bits each for a 2048-bit modulus) are generated using cryptographically secure random bitstreams and verified via the Miller-Rabin probabilistic primality test.
2. **Modulus calculation:** The modulus is computed as $n = p \cdot q$.
3. **Totient derivation:** Euler's totient function is computed as $\phi(n) = (p - 1)(q - 1)$.
4. **Public exponent:** An integer $e$ coprime to $\phi(n)$ is selected, conventionally $e = 65537$.
5. **Private exponent:** The modular multiplicative inverse $d$ is derived via the Extended Euclidean Algorithm such that:
   $$e \cdot d \equiv 1 \pmod{\phi(n)} \iff d \equiv e^{-1} \pmod{\phi(n)}$$

If an adversary learns either prime factor ($p$ or $q$), they can compute $\phi(n) = (p - 1)(q - 1)$ in negligible time and subsequently derive the private key $d = e^{-1} \pmod{\phi(n)}$ using the public exponent $e$, completely compromising the cryptosystem.

---

### Question 4: Why is $e = 65537$ ($2^{16} + 1$) universally chosen as the public exponent?

**Answer:**
The integer $e = 65537$ is the fourth Fermat prime ($F_4 = 2^{2^4} + 1$). It offers optimal trade-offs:
1. **Computational efficiency:** Its binary representation has only two set bits ($\texttt{0x10001} = 10000000000000001_2$). When executing modular exponentiation via square-and-multiply, computing $m^{65537} \pmod n$ requires only 16 squarings and 1 single multiplication, accelerating public encryption and signature verification.
2. **Security against small-exponent attacks:** Smaller exponents like $e = 3$ are vulnerable to Coppersmith's theorem, low-exponent broadcast attacks (Håstad's broadcast attack when the same message is sent to $\ge 3$ recipients), and unpadded cube-root attacks. The value $e = 65537$ is sufficiently large to eliminate low-exponent algebraic vulnerabilities while retaining fast evaluation.

---

### Question 5: What is the underlying mathematical hardness assumption of the ElGamal cryptosystem?

**Answer:**
The ElGamal cryptosystem relies on the computational hardness of the **Discrete Logarithm Problem (DLP)** and the **Computational Diffie-Hellman (CDH)** problem in a cyclic group $G = \mathbb{Z}_p^*$.

Given domain parameters $(p, g)$ and public key $y = g^x \pmod p$:
- The **Discrete Logarithm Problem (DLP)** asks to determine $x$ given $y, g, p$. In $\mathbb{Z}_p^*$ with $p \ge 2048$ bits, the best known general attack is the General Number Field Sieve (GNFS), with sub-exponential complexity $L_p[1/3, c]$, which is intractable for appropriately sized parameters.
- The **Computational Diffie-Hellman (CDH)** problem states: given $g, g^a, g^b \pmod p$, compute $g^{ab} \pmod p$ without explicitly learning $a$ or $b$. Recovering message $m$ from $(c_1 = g^k, c_2 = m \cdot y^k)$ is equivalent to computing the shared secret $y^k = (g^x)^k = g^{xk} \pmod p$ from $g^x$ and $g^k$, which is the CDH problem.

---

### Question 6: Why is ElGamal non-deterministic (probabilistic), and why must ephemeral key $k$ NEVER be reused?

**Answer:**
ElGamal is probabilistic because every encryption invocation selects a fresh, independent random ephemeral secret $k \in [2, p - 2]$. Consequently, encrypting the identical plaintext $m$ multiple times yields distinct ciphertexts $(c_1, c_2)$, preventing frequency analysis and ciphertext equality testing.

**Severe vulnerability of reusing ephemeral key $k$:**
Suppose an attacker observes two ciphertexts $(c_{1,A}, c_{2,A})$ and $(c_{1,B}, c_{2,B})$ produced using the same ephemeral key $k$:
$$c_{1,A} = c_{1,B} = g^k \pmod p$$
$$c_{2,A} = (m_A \cdot y^k) \pmod p, \quad c_{2,B} = (m_B \cdot y^k) \pmod p$$
The attacker immediately detects key reuse because $c_{1,A} = c_{1,B}$. By dividing the second components modulo $p$:
$$\frac{c_{2,A}}{c_{2,B}} \equiv \frac{m_A \cdot y^k}{m_B \cdot y^k} \equiv \frac{m_A}{m_B} \pmod p$$
If one plaintext $m_A$ is known or guessed, $m_B$ is immediately recovered:
$$m_B \equiv m_A \cdot c_{2,B} \cdot (c_{2,A})^{-1} \pmod p$$
Furthermore, in ElGamal signature schemes, reusing $k$ exposes the signer's private key $x$ directly.

---

### Question 7: How does Diffie-Hellman key agreement function, and what enables both parties to derive identical keys?

**Answer:**
Diffie-Hellman establishes a shared secret over an insecure channel without transmitting the secret itself:
1. Public domain parameters: a large prime modulus $p$ and a primitive root / generator $g$.
2. Alice selects private secret $a$ and sends public key $A = g^a \pmod p$.
3. Bob selects private secret $b$ and sends public key $B = g^b \pmod p$.
4. Alice computes: $K_A = B^a \pmod p = (g^b)^a = g^{ba} \pmod p$.
5. Bob computes: $K_B = A^b \pmod p = (g^a)^b = g^{ab} \pmod p$.

Because exponentiation in a cyclic group is commutative under modular arithmetic:
$$g^{ba} \equiv g^{ab} \pmod p$$
both entities reach the exact same mathematical value $K$ without either revealing their private exponent to the other or to an eavesdropper listening on the public link.

---

### Question 8: What is a "safe prime", and what properties make the assigned 2048-bit prime $p$ secure?

**Answer:**
A prime $p$ is a **safe prime** if it satisfies the form:
$$p = 2q + 1$$
where $q = (p - 1)/2$ is also a prime (termed a **Sophie Germain prime**).

The assigned 2048-bit prime $p$ in Laboratory Work 5 is the standardized RFC 3526 / MODP Group 14 safe prime. Safe primes provide two vital security guarantees:
1. **Resistance to the Pohlig-Hellman algorithm:** Pohlig-Hellman solves the discrete logarithm in $O(\sum e_i (\log p + \sqrt{p_i}))$ time if the order $p - 1$ factors into small primes $p_i^{e_i}$ (smooth numbers). For a safe prime, $p - 1 = 2 \cdot q$, having only one trivial small factor (2) and one massive prime factor ($q$), maximizing resistance.
2. **Subgroup structure:** The multiplicative group $\mathbb{Z}_p^*$ has order $2q$. The only subgroup sizes are $1, 2, q$, and $2q$. By working in the subgroup of quadratic residues of prime order $q$ generated by $g = 2$, small subgroup confinement attacks are completely prevented.

---

### Question 9: Why must a Key Derivation Function (KDF / SHA-256) be applied to the Diffie-Hellman shared secret for AES-256?

**Answer:**
The raw Diffie-Hellman shared secret $K = g^{ab} \pmod p$ is an integer in the range $[1, p - 1]$. While computationally unpredictable, its bitwise entropy is **not uniformly distributed across all bit positions**. Some bits (such as leading zeros or mathematical subgroup characteristics) carry non-uniform probability distributions.

Symmetric ciphers like AES-256 require keys whose individual bits are strictly independent and uniformly distributed ($\Pr[b_i = 1] = 0.5$). Applying a cryptographic hash function like SHA-256 acts as an **entropy extractor and randomness condenser**:
$$K_{\text{AES}} = \text{SHA-256}(K_{\text{bytes}})$$
producing a 256-bit key that is pseudorandom, uniform, and cryptographically uncorrelated with structural artifacts of modular arithmetic.

---

### Question 10: What is the Man-in-the-Middle (MitM) attack on Diffie-Hellman, and how is it resolved?

**Answer:**
Classic Diffie-Hellman provides **confidentiality against passive eavesdroppers**, but **zero authentication**. An active adversary (Mallory) intercepting the communication channel can execute a Man-in-the-Middle attack:
1. Alice sends $A = g^a \pmod p \implies$ Mallory intercepts $A$ and forwards $M_1 = g^m \pmod p$ to Bob.
2. Bob sends $B = g^b \pmod p \implies$ Mallory intercepts $B$ and forwards $M_2 = g^{m'} \pmod p$ to Alice.
3. Alice derives $K_{AM} = M_2^a = g^{m'a} \pmod p$, believing she shares it with Bob.
4. Bob derives $K_{BM} = M_1^b = g^{mb} \pmod p$, believing he shares it with Alice.
5. Mallory derives both $K_{AM}$ and $K_{BM}$, decrypting, inspecting, altering, and re-encrypting all traffic transparently.

**Mitigation:**
Authentication mechanisms must bind public keys to entity identities:
- **Digital signatures:** Authenticating key exchange messages (for example, Station-to-Station protocol, TLS 1.3 with ECDHE and RSA/ECDSA certificate signatures).
- **Public Key Infrastructure (PKI):** Utilizing certificates signed by trusted Certificate Authorities.

---

### Question 11: What are the NIST equivalent security levels between symmetric ciphers, RSA, and discrete logarithm systems?

**Answer:**
NIST Special Publication 800-57 Part 1 defines equivalent cryptographic security bit strengths based on best-known cryptanalytic attacks:

| Security Strength (Bits) | Symmetric Cipher | RSA Modulus ($n$) | Finite Field DLP ($p, q$) | Elliptic Curve DLP (ECDH/ECDSA) |
| :---: | :---: | :---: | :---: | :---: |
| **80 bits (Legacy)** | 2TDEA / Skipjack | 1024 bits | $p = 1024, q = 160$ | 160–223 bits |
| **112 bits** | 3TDEA | 2048 bits | $p = 2048, q = 224$ | 224–255 bits |
| **128 bits (Standard)** | AES-128 | 3072 bits | $p = 3072, q = 256$ | 256–383 bits (P-256) |
| **192 bits** | AES-192 | 7680 bits | $p = 7680, q = 384$ | 384–511 bits (P-384) |
| **256 bits (Top secret)**| AES-256 | 15360 bits | $p = 15360, q = 512$ | 512+ bits (P-521) |

As shown above, the 2048-bit prime parameters utilized in this laboratory provide approximately **112 bits of symmetric security**, sufficient for academic and commercial compliance through standard transitional lifecycles.

