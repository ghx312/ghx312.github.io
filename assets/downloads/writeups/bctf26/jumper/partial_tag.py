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