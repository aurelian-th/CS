# Cryptography & Security — Laboratory Work 6
## Hash Functions and Digital Signatures: RSA-MD5 and ElGamal-MD4

Author: Tihon Aurelian-Mihai  
Group: FAF-241  
Institution: Technical University of Moldova  
Supervisor: asis. univ. Zaica Maia  

---

### Description

Implementation and step-by-step mathematical verification of cryptographic hash functions and digital signature schemes in **Wolfram Mathematica** and **Python**, adhering to the specifications of Laboratory Work 6.

In accordance with the student catalog allocation (**Variant 25**), the hash algorithm index is resolved via:
$$i = (25 \bmod 24) + 1 = 2$$
which selects:
- **Task 2 (RSA digital signature, $n \ge 3072$ bits):** **MD5**
- **Task 3 (ElGamal digital signature, 2048-bit $p$, $g = 2$):** **MD4**

Both schemes sign and verify the decrypted plaintext message $m$ obtained in Laboratory Work 2 (3023 characters from David Kahn's *The Codebreakers*), using the big-endian decimal integer representation of each 128-bit digest.

### Directory structure

```text
CS/Lab 6/
├── src/
│   ├── __init__.py
│   ├── __main__.py
│   ├── hash_algorithms.py      # MD5 (hashlib) and RFC 1320 MD4 with decimal conversion
│   ├── lab2_message.py         # Loader for Lab 2 decrypted plaintext m
│   ├── signatures.py           # 3072-bit RSA and 2048-bit ElGamal signature engines
│   └── cli.py                  # Interactive console menu and CLI flags
├── wolfram/
│   ├── lab6_signatures.wl      # Wolfram Language execution script
│   └── CS_Lab6.nb              # Wolfram Mathematica notebook
├── CS_Lab6_Report.pdf          # Compiled academic laboratory report
├── Lucrare_de_laborator_nr_6_Funcții_hash_și_semnături_digitale.pdf
├── answers.md                  # Oral defense questions and answers guide
└── README.md
```

### Usage

Run the Wolfram Mathematica script:
```bash
wolframscript -file wolfram/lab6_signatures.wl
```

Run the interactive Python console menu:
```bash
python3 -m src
```

Run non-interactive CLI options:
```bash
# Display Lab 2 message summary and MD5/MD4 digests
python3 -m src --hashes

# Run both RSA-MD5 (3072-bit) and ElGamal-MD4 (2048-bit) workflows with tamper test
python3 -m src --all --tamper

# Execute only RSA-MD5 or ElGamal-MD4
python3 -m src --rsa
python3 -m src --elgamal
```

### Testing

Run the internal test suite:
```bash
pytest -v
```
