from pwn import *

def xor(t1, t2):
    a = bytes.fromhex(t1)
    b = bytes.fromhex(t2)
    xored = bytes(x ^ y for x, y in zip(a, b))
    return xored.hex()

# HOST = "challs.ctf.blahaj.sg"
# PORT = 5017

# p = remote(HOST, PORT)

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

# p.sendline(IV)
# p.interactive()

#WE ARE LEAKING H TONIGHT