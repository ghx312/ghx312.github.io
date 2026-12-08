---
layout: terminal_centered
title: Jumper - BlahajCTF 2026
permalink: /writeups/bctf26/jumper/
date: 2026-12-06
category: writeups
---

# Description  
Author: warri  
Description: animal emoji meme  
Challenge files:  
[dist.py](/assets/downloads/writeups/bctf26/jumper/dist.py)  

### Writeup  
```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from os import urandom

flag = open('flag.txt','rb').read()
key = urandom(16)

iv = bytes.fromhex(input("Enter IV (HEX): "))[:12]

pt = pad(iv + flag, 16)
cipher1 = AES.new(key, AES.MODE_CTR, nonce=iv)
cipher2 = AES.new(key, AES.MODE_GCM, nonce=iv)
ct1 = cipher1.encrypt(pt)
ct2, tag = cipher2.encrypt_and_digest(pt)

print("ct1:", ct1.hex())
print("ct2:", ct2.hex())
print("tag:", tag.hex())
```
{: data-file="dist.py"}  

### Even Blocks (0-indexed)  

We are given a similar set up as [BackOnTrack](/writeups/bctf26/backontrack/), where AES-CTR and AES-GCM are used. However, the difference here is that we get the pick the 12 byte IV but we are not given an additional prefix to work with. At most we can use the flag format in order to fully recover the 0th block's keystream, where we let b"IV + bctf" be the plaintext and we can extract the 0th block's keystream by XORing the first 16 bytes of the ciphertext with IV + b"bctf". 

We can actually extend this idea, by doing this same process to the ciphertext encrypted using AES-GCM, we will be able to extract the keystream where counter = 2, this allows us to decrypt the 2nd block in the ciphertext encrypted by AES-CTR, allowing us to recover the plaintext in the second block. Using this algorithm, we can extract both the keystream and plaintext for all even blocks.

### Odd Blocks (0-indexed)  
What about the odd blocks, there is no way for us to change the IV such that we are able to use the same algorithm to recover the plaintext located in the odd blocks. Hence, we need to utilise the tag calculation process in AES-GCM. In AES-GCM, the tag is calculated by first calculating the H, which is $$E_K(0^{128})$$, where we encrypted 128 zerosized bits. AES-GCM also encrypts IV || Counter = 1, this is known as the mask, which is also the keystream for the 1st block in the ciphertext encrypted by AES-CTR. Then, AES-GCM starts by splitting its resultant ciphertext into blocks, it takes the first ciphertext and multiplies by H, then it XORs the next ciphertext and multiplies by H, after all blocks are inside, we XOR the length of the ciphertext and multiply by H and XOR the mask in to obtain the tag. 

There is a clever way to obtain H, we can do this by setting our IV to all 0s, as the initial counter for AES-CTR is 0, the 0th keystream for the ciphertext produced by AES-CTR is H which we have shown that we can recover/extract. Note that we have all the required information to compelte all steps in the calculation of the tag except that last, as that would require knowledge of the keystream for IV + Counter = 1. Hence, let us do all the calculation that we can and denote that as Partial Tag, using that we can recover the odd keystream blocks:  

$$\text{Tag} \oplus \text{Partial Tag} = \text{1st Keystream}$$  

We can then use the same algorithm as for the even blocks in order to extract all the plaintext out.  

### Solve  
**Final Flag**: bctf{truly_jump1ng_a-b01873bd5e8cda-cr0ss_str34ms-n0-08b3e7c896dea6-w_ar3nt_y4?------bce52e7d8a7c62-d83ec7-}  

[solve.py](/assets/downloads/writeups/bctf26/jumper/solve.py)  
[partial_tag.py](/assets/downloads/writeups/bctf26/jumper/partial_tag.py)  

```python
def xor(t1, t2):
    a = bytes.fromhex(t1)
    b = bytes.fromhex(t2)
    xored = bytes(x ^ y for x, y in zip(a, b))
    return xored.hex()

BLOCKSIZE = 32 #blame hex
KNOWN = b"bctf".hex()
IV = "00" * 12 #IV we only have 12 bytes
ct1 = "06c63d8e1e0325502dd1f96714ec1f8e4a042b6f6827ce8d53f73209ecdd065215c1c70610731311389b7790fed917d6e65f7062d5f745d00c0ff36a9c55ab50ad6a0538399364d526bd562bc82e31f676f3990f73e282fc0a5aef5c55e6bc1c4775fba3c0dd9ed029b3a6d742337015ea6e78c5386ca36b57b8accb01f5655d"
ct2 = "38a3f737284420735cae12a8ffde029dfe593264cad169ce0b51b736811f9a01ad380d6b32c160d47ab10577ce2b66f662dec80e33d385d7015de41c0be6ff014727a0a4c68acc8475b2f18444647415f9092ad26835fa4926849bee24d040784b088e7dfc91913247801b10baf9ce0ab54a00584b3e3875458fc5081adebf77"
tag = "1e34934717d9326873db76aca7e5a6be"

H = xor(IV + KNOWN, ct1[:BLOCKSIZE])
k2 = xor(IV + KNOWN, ct2[:BLOCKSIZE])
pt2 = xor(k2, ct1[BLOCKSIZE * 2: BLOCKSIZE * 3]) #-b01873bd5e8cda-
k4 = xor(pt2, ct2[BLOCKSIZE * 2: BLOCKSIZE * 3])
pt4 = xor(k4, ct1[BLOCKSIZE * 4: BLOCKSIZE * 5]) #-08b3e7c896dea6-
k6 = xor(pt4, ct2[BLOCKSIZE * 4: BLOCKSIZE * 5])
pt6 = xor(k6, ct1[BLOCKSIZE * 6: BLOCKSIZE * 7]) #-bce52e7d8a7c62-

k1 = "3170591a045e91e7269a423882ba5933"
pt1 = xor(k1, ct1[BLOCKSIZE * 1: BLOCKSIZE * 2]) #{truly_jump1ng_a
k3 = xor(pt1, ct2[BLOCKSIZE * 1: BLOCKSIZE * 2])
pt3 = xor(k3, ct1[BLOCKSIZE * 3: BLOCKSIZE * 4]) #cr0ss_str34ms-n0
k5 = xor(pt3, ct2[BLOCKSIZE * 3: BLOCKSIZE * 4])
pt5 = xor(k5, ct1[BLOCKSIZE * 5: BLOCKSIZE * 6]) #w_ar3nt_y4?-----
k7 = xor(pt5, ct2[BLOCKSIZE * 5: BLOCKSIZE * 6]) 
pt7 = xor(k7, ct1[BLOCKSIZE * 7:]) #d83ec7-}

print(bytes.fromhex(pt1 + pt2 + pt3 + pt4 + pt5 + pt6 + pt7))
```
{: data-file="solve.py"}


```python
from Crypto.Util.number import long_to_bytes, bytes_to_long

def gf_2_128_mul(x, y):
    assert x < (1 << 128)
    assert y < (1 << 128)
    res = 0
    for i in range(127, -1, -1):
        res ^= x * ((y >> i) & 1)
        x = (x >> 1) ^ ((x & 1) * 0xE1000000000000000000000000000000)
    assert res < 1 << 128
    return res

def ghash(H, txt):
    len_txt = len(txt)

    if 0 == len_txt % 16:
        data = txt
    else:
        data = txt + b"\x00" * (16 - len_txt % 16)

    tag = 0
    assert len(data) % 16 == 0
    for i in range(len(data) // 16):
        tag ^= bytes_to_long(data[i * 16: (i + 1) * 16])
        tag = gf_2_128_mul(H, tag)
    tag ^= 8 * len_txt
    tag = gf_2_128_mul(H, tag)
    return tag

def recover_k1(H, auth_tag, ciphertext):
    S = ghash(H, ciphertext)
    return S ^ auth_tag

if __name__ == "__main__":
    H = bytes_to_long(bytes.fromhex("06c63d8e1e0325502dd1f967768f6be8"))
    auth_tag = bytes_to_long(bytes.fromhex("1e34934717d9326873db76aca7e5a6be"))
    ciphertext = bytes.fromhex("38a3f737284420735cae12a8ffde029dfe593264cad169ce0b51b736811f9a01ad380d6b32c160d47ab10577ce2b66f662dec80e33d385d7015de41c0be6ff014727a0a4c68acc8475b2f18444647415f9092ad26835fa4926849bee24d040784b088e7dfc91913247801b10baf9ce0ab54a00584b3e3875458fc5081adebf77")

    k1 = recover_k1(H, auth_tag, ciphertext)
    print(hex(k1))
```
{: data-file="partial_tag.py"}