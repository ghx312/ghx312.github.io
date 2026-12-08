---
layout: terminal_centered
title: BackOnTrack - BlahajCTF 2026
permalink: /writeups/bctf26/backontrack/
date: 2026-12-06
category: writeups
---

# Description  
Author: warri  
Description: My tracks keep shifting... when will they align...  
Challenge files:  
[dist.py](/assets/downloads/writeups/bctf26/backontrack/dist.py)  

### Writeups  
```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from os import urandom

PREFIX = b'HEREISYOURPASSWORD: '
message = b'?????????????????????????'
key = urandom(16)
iv = b'IV' * 6

pt = pad(iv + PREFIX + message, 16)
cipher1 = AES.new(key, AES.MODE_CTR, nonce=iv)
cipher2 = AES.new(key, AES.MODE_GCM, nonce=iv)
ct1 = cipher1.encrypt(pt)
ct2, tag = cipher2.encrypt_and_digest(pt)

print("ct1:", ct1.hex())
print("ct2:", ct2.hex())
print("tag:", tag.hex())
"""
ct1: aea456996ef24c4b05d47b4f4fde98394f2e54246871ceea09883b8abefbb4ad5046e8fa6b3aac486e5c8e1838cacfd88ff8f443f41c046654a9e3e2be172fac
ct2: 4977c2991019d1726d5ef41848c0a9a98fec9a62e307196644fdb3aaeb54128b9c25c23b761f90dd47d79e8cd0e701443c68fdc80f733f02289b9ad75fda7aa4
tag: 141ba2a0dfa3a66c73e0cb83ae2842a5
"""
```
{: data-file="dist.py"}  

We are given 2 sets of ciphertext encrypted using the same key, nonce and plaintext, 1 of them using AES-CTR mode and the other using AES-GCM mode. Important thing to note here is that both AES-CTR and AES-GCM are stream ciphers that use the exact same IV + Counter encryption process, except that AES-CTR starts with counter = 0, while AES-GCM starts with counter = 2.  

Using this information, we know that ct1 used 4 blocks of keystream in order to be fully encrypted, which means that it uses the keystream involving counter = 0 to 3 (Inclusive). Whereas for ct2, it uses keystream involving counter = 2 to 5 (Inclusive). We know that the plaintext consists of the IV, a known prefix and a message. The total length of the IV and Prefix sums up to 32 bytes which is 2 blocks of keystream.  

AES-GCM utilises AES-CTR, and since the IV is the same for both, the keystream for counter = 2 in ct1 is the same as the keystream for counter = 2 in ct2. As we know that:  

$$\text{Keystream} \oplus \text{Plaintext} = \text{Ciphertext}$$  

We can invert this process in order to recover the keystream where counter = 2 and counter = 3 by XORing the known plaintext prefix together with ct2. This gives us the keystream where counter = 2 and counter = 3.  
Using this keystream we can fully decrypt the first plaintext and obtain the original message, which was a password to a website that would provide you with the flag.  

### Solve  
**Final Flag**: bctf{d1ff3r3nt-m0d3s?But-s4m3_pr1m1t1v3}  

[solve.py](/assets/downloads/writeups/bctf26/backontrack/BackOnTrack_Solve.py)  
```python
from Crypto.Cipher import AES

BLOCK_SIZE = 32 #blame hex

def xor(t1, t2):
    a = bytes.fromhex(t1)
    b = bytes.fromhex(t2)
    xored = bytes(x ^ y for x, y in zip(a, b))
    return xored.hex()

PREFIX = b'HEREISYOURPASSWORD: ' #Length is 20
iv = b'IV' * 6

ct1 = "aea456996ef24c4b05d47b4f4fde98394f2e54246871ceea09883b8abefbb4ad5046e8fa6b3aac486e5c8e1838cacfd88ff8f443f41c046654a9e3e2be172fac"
ct2 = "4977c2991019d1726d5ef41848c0a9a98fec9a62e307196644fdb3aaeb54128b9c25c23b761f90dd47d79e8cd0e701443c68fdc80f733f02289b9ad75fda7aa4"
tag = "141ba2a0dfa3a66c73e0cb83ae2842a5"

pctr_ks = xor(ct1[:BLOCK_SIZE * 2], iv.hex() + PREFIX.hex()) #e7f21fcf27a4051d4c823219079bca7c067d0d6b3d239eab5adb6cc5ecbf8e8d
pgcm_ks = xor(ct2[:BLOCK_SIZE * 2], iv.hex() + PREFIX.hex()) #00218bcf594f98242408bd4e0085fbecc6bfc32db655492717aee4e5b91028ab

pw = xor(pgcm_ks, ct1[BLOCK_SIZE * 2: BLOCK_SIZE * 4])
print(bytes.fromhex(pw))

#bctf{d1ff3r3nt-m0d3s?But-s4m3_pr1m1t1v3}
```