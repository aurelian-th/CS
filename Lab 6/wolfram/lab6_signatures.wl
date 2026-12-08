(* ::Package:: *)
(* Laboratory Work No. 6: Hash Functions and Digital Signatures *)
(* Student catalog number k = 25 -> i = Mod[25, 24] + 1 = 2 *)
(* Task 2: RSA Digital Signature (>= 3072-bit n) with MD5 *)
(* Task 3: ElGamal Digital Signature (2048-bit p, g = 2) with MD4 *)

scriptDir = DirectoryName[$InputFileName];
labDir = If[scriptDir === "", Directory[], ParentDirectory[scriptDir]];
msgPath = FileNameJoin[{labDir, "data", "message_m.txt"}];

(* Load the decrypted plaintext message m obtained in Laboratory Work No. 2 *)
msg = Import[msgPath, "Text", CharacterEncoding -> "UTF-8"];
Print["Message length (characters): ", StringLength[msg]];
Print["Message preview: ", StringTake[msg, 72], "..."];

(* ========================================================================== *)
(* TASK 2: RSA DIGITAL SIGNATURE WITH MD5 (n >= 3072 bits)                    *)
(* ========================================================================== *)
Print["\n--- Task 2: RSA digital signature (MD5, >= 3072-bit modulus) ---"];

(* Step 1: Compute MD5 digest of message m and convert hex digest to decimal *)
md5Hex = Hash[msg, "MD5", "HexString"];
hRSA = FromDigits[md5Hex, 16];
Print["MD5 hex digest: ", md5Hex];
Print["MD5 decimal integer h_RSA: ", hRSA];
Print["h_RSA bit length: ", BitLength[hRSA]];

(* Step 2: Generate two 1536-bit primes p and q such that n = p * q >= 3072 bits *)
pRSA = RandomPrime[{2^1535, 2^1536 - 1}];
qRSA = RandomPrime[{2^1535, 2^1536 - 1}];
While[pRSA == qRSA || BitLength[pRSA * qRSA] < 3072,
  pRSA = RandomPrime[{2^1535, 2^1536 - 1}];
  qRSA = RandomPrime[{2^1535, 2^1536 - 1}];
];
nRSA = pRSA * qRSA;
phiRSA = (pRSA - 1) * (qRSA - 1);
Print["RSA prime p bit length: ", BitLength[pRSA]];
Print["RSA prime q bit length: ", BitLength[qRSA]];
Print["RSA modulus n bit length: ", BitLength[nRSA]];

(* Step 3: Select public exponent e = 65537 coprime to phi(n) and derive d *)
eRSA = 65537;
While[GCD[eRSA, phiRSA] != 1,
  pRSA = RandomPrime[{2^1535, 2^1536 - 1}];
  qRSA = RandomPrime[{2^1535, 2^1536 - 1}];
  nRSA = pRSA * qRSA;
  phiRSA = (pRSA - 1) * (qRSA - 1);
];
dRSA = PowerMod[eRSA, -1, phiRSA];
Print["GCD[e, phi(n)]: ", GCD[eRSA, phiRSA]];
Print["Mod[e * d, phi(n)]: ", Mod[eRSA * dRSA, phiRSA]];

(* Step 4: Sign h_RSA using private key (d, n): s = h^d mod n *)
sRSA = PowerMod[hRSA, dRSA, nRSA];

(* Step 5: Verify signature using public key (e, n): h' = s^e mod n *)
hRSAVerified = PowerMod[sRSA, eRSA, nRSA];
rsaValid = (hRSAVerified == hRSA);
Print["RSA signature verification (h' == h_RSA): ", rsaValid];

(* Step 6: Tamper test - alter one character of the message *)
msgTampered = StringReplacePart[msg, "X", {1, 1}];
hRSATampered = FromDigits[Hash[msgTampered, "MD5", "HexString"], 16];
rsaTamperValid = (hRSAVerified == hRSATampered);
Print["RSA tampered message verification: ", rsaTamperValid];

(* ========================================================================== *)
(* TASK 3: ELGAMAL DIGITAL SIGNATURE WITH MD4 (2048-bit p, g = 2)             *)
(* ========================================================================== *)
Print["\n--- Task 3: ElGamal digital signature (MD4, 2048-bit p, g = 2) ---"];

(* Step 1: Load assigned 2048-bit safe prime p and generator g = 2 *)
pEG = 323170060713110073001535134778251633624880571334890751745884\
34139269806834136210002792056362640164685458556357935330816928\
82902308057347262527355474246124574102620252791657297286270630\
03252634282131457669314142236542209411113486299916574782680342\
30553086349050635557712219187890332729569696129743856241741236\
23722519734640269185579776797682301462539793305801522685873076\
11975324364674758554607150438968449403661304976978128542959586\
59597567051283852132784468522925504568272879113720098931873959\
14337417583782600027803497319855206060753323412260325468408812\
0031105907484281003994966956119696956248629032338072839127039;
gEG = 2;
Print["ElGamal prime p bit length: ", BitLength[pEG]];
Print["PrimeQ[p]: ", PrimeQ[pEG]];

(* Step 2: Compute MD4 digest of message m and convert hex digest to decimal *)
md4Hex = Hash[msg, "MD4", "HexString"];
hEG = FromDigits[md4Hex, 16];
Print["MD4 hex digest: ", md4Hex];
Print["MD4 decimal integer h_EG: ", hEG];
Print["h_EG bit length: ", BitLength[hEG]];

(* Step 3: Generate signer private key x in [2, p - 2] and public key y = g^x mod p *)
xEG = RandomInteger[{2, pEG - 2}];
yEG = PowerMod[gEG, xEG, pEG];

(* Step 4: Choose random ephemeral key k in [2, p - 2] coprime to p - 1 *)
kEG = RandomInteger[{2, pEG - 2}];
While[GCD[kEG, pEG - 1] != 1,
  kEG = RandomInteger[{2, pEG - 2}];
];
Print["GCD[k, p - 1]: ", GCD[kEG, pEG - 1]];

(* Step 5: Compute signature pair (r, s) *)
(* r = g^k mod p *)
(* s = (h - x * r) * k^(-1) mod (p - 1) *)
rEG = PowerMod[gEG, kEG, pEG];
kInvEG = PowerMod[kEG, -1, pEG - 1];
sEG = Mod[(hEG - xEG * rEG) * kInvEG, pEG - 1];
While[sEG == 0,
  kEG = RandomInteger[{2, pEG - 2}];
  While[GCD[kEG, pEG - 1] != 1, kEG = RandomInteger[{2, pEG - 2}]];
  rEG = PowerMod[gEG, kEG, pEG];
  kInvEG = PowerMod[kEG, -1, pEG - 1];
  sEG = Mod[(hEG - xEG * rEG) * kInvEG, pEG - 1];
];

(* Step 6: Validate signature: 0 < r < p, 0 < s < p - 1, and y^r * r^s == g^h (mod p) *)
boundsValid = (0 < rEG < pEG) && (0 < sEG < pEG - 1);
v1EG = Mod[PowerMod[yEG, rEG, pEG] * PowerMod[rEG, sEG, pEG], pEG];
v2EG = PowerMod[gEG, hEG, pEG];
egValid = boundsValid && (v1EG == v2EG);
Print["ElGamal bounds valid (0 < r < p && 0 < s < p - 1): ", boundsValid];
Print["ElGamal signature verification (v1 == v2): ", egValid];

(* Step 7: Tamper test - verify original signature against altered message hash *)
hEGTampered = FromDigits[Hash[msgTampered, "MD4", "HexString"], 16];
v2EGTampered = PowerMod[gEG, hEGTampered, pEG];
egTamperValid = (v1EG == v2EGTampered);
Print["ElGamal tampered message verification: ", egTamperValid];

(* Export full values to data/wolfram_trace.json for reference *)
trace = <|
  "variant" -> 25,
  "hash_index" -> Mod[25, 24] + 1,
  "message_length" -> StringLength[msg],
  "rsa" -> <|
    "algorithm" -> "MD5",
    "md5_hex" -> md5Hex,
    "h_dec" -> ToString[hRSA],
    "p" -> ToString[pRSA],
    "q" -> ToString[qRSA],
    "n" -> ToString[nRSA],
    "n_bits" -> BitLength[nRSA],
    "phi" -> ToString[phiRSA],
    "e" -> eRSA,
    "d" -> ToString[dRSA],
    "signature" -> ToString[sRSA],
    "verified_hash" -> ToString[hRSAVerified],
    "valid" -> rsaValid,
    "tamper_valid" -> rsaTamperValid
  |>,
  "elgamal" -> <|
    "algorithm" -> "MD4",
    "md4_hex" -> md4Hex,
    "h_dec" -> ToString[hEG],
    "p" -> ToString[pEG],
    "p_bits" -> BitLength[pEG],
    "g" -> gEG,
    "x" -> ToString[xEG],
    "y" -> ToString[yEG],
    "k" -> ToString[kEG],
    "r" -> ToString[rEG],
    "s" -> ToString[sEG],
    "v1" -> ToString[v1EG],
    "v2" -> ToString[v2EG],
    "bounds_valid" -> boundsValid,
    "valid" -> egValid,
    "tamper_valid" -> egTamperValid
  |>
|>;
Export[FileNameJoin[{labDir, "data", "wolfram_trace.json"}], trace, "JSON"];
Print["\nTrace exported to data/wolfram_trace.json"];
