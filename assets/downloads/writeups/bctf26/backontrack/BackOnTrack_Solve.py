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