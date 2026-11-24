# Cryptography & Security — Laboratory Work 5
## Public Key Cryptography: RSA, ElGamal, and Diffie-Hellman Key Exchange

Author: Tihon Aurelian-Mihai  
Group: FAF-241  
Institution: Technical University of Moldova  
Supervisor: asis. univ. Zaica Maia  

---

### Description

Implementation and step-by-step mathematical verification of public-key cryptosystems and key agreement protocols in **Wolfram Mathematica**, following the specifications of Laboratory Work 5:
- **Task 2.1 (RSA):** 2048-bit RSA key generation ($p, q$ of 1024 bits each, $e = 65537$), encryption, and decryption of the student name $m = \text{"Tihon Aurelian-Mihai"}$.
- **Task 2.2 (ElGamal):** Key generation, ephemeral encryption, and decryption using the assigned 2048-bit safe prime modulus $p$ and generator $g = 2$.
- **Task 3 (Diffie-Hellman):** Two-party key agreement between Alice and Bob over the assigned 2048-bit domain parameters ($p, g = 2$), followed by derivation of a 256-bit AES symmetric key via SHA-256.

All plaintext conversions follow standard ASCII $\to$ hexadecimal $\to$ decimal numeric encoding (`5469686f6e20417572656c69616e2d4d69686169` $\to$ `481905900590510427452803046091748231357290537321`).

### Directory structure

```text
CS/Lab 5/
├── CS_Lab5_Report.pdf
├── Lucrare de laborator nr. 5. Criptografia cu chei publice.pdf
├── answers.md
└── README.md
```
