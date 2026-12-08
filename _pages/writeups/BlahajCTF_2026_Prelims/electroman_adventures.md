---
layout: terminal_centered
title: ELectroman Adventures - BlahajCTF 2026
permalink: /writeups/bctf26/electroman_adventures/
date: 2026-12-06
category: writeups
---

# Description  
Author: warri  
Description: Space police, ELectroman, E-E-E-E-man  
Challenge files:  
[chall.py](/assets/downloads/writeups/bctf26/electroman_adventures/chall.py)  

### Writeup  
```python
from Crypto.Util.number import getStrongPrime, getRandomInteger, bytes_to_long, long_to_bytes
from random import choice

class EL:
    def __init__(self):
        self.a = 123456789
        self.b = getRandomInteger(512)
        self.g, self.q = 2, getStrongPrime(512)
        self.x, self.y = getRandomInteger(512), getRandomInteger(512)
        self.h = pow(self.g, self.x, self.q)
        self.dict = {}
    
    def _next(self):
        self.y = (self.a * self.y + self.b) % (self.q-1)

    def pub(self):
        return (self.q, self.g, self.h)
    
    def encrypt(self, m):
        self._next()
        q, g, h = self.pub()
        c1 = pow(g, self.y, q)
        c2 = m * pow(h, self.y, q) % q
        self.dict[c2] = m
        return (c1, c2)
    
    def decrypt(self, ct):
        c1, c2 = ct
        if c2 in self.dict:
            return self.dict[c2]
        q, g, _ = self.pub()
        self._next()
        if pow(g, self.y, q) != c1:
            return 297733869394
        s = pow(c1, self.x, q)
        m = c2 * pow(s, -1, q) % q
        return m
    
    def get_ephemeral_key(self):
        q, g, h = self.pub()
        self.y = getRandomInteger(10) #0 - 1024
        y1 = pow(g, self.y, q)
        y2 = pow(h, self.y, q)
        return (self.y, y1, y2)

MESSAGES = (
    b"The song Electroman Adventures was created by Waterflame",
    b"Did you know this level is the only one to have its difficulty raised? It used to be Harder, then it became an Insane!",
    b"This might be a hot take but Electroman Adventures 2 is a cooler song",
    b"icantbelievewarriwroteanXXXXXXXchallandnameditelectromanadventuresjustbecausetheysharedthesamefirsttwoletters",
    b"oh hey! This uses a dictionary. Like Clubstep! You should try it out :]"
)
MENU = "===================\n1: Encrypt message\n2: Decrypt message\n3: Get Ephemeral Key\n===================\n>> "
def main():
    AdventureCryptosystem = EL()
    while True:
        c = int(input(MENU))
        if c == 1:
            m = bytes_to_long(choice(MESSAGES))
            c1, c2 = AdventureCryptosystem.encrypt(m)
            print(f"{c1 = }")
            print(f"{c2 = }")
        elif c == 2:
            c1 = int(input("c1: "))
            c2 = int(input("c2: "))
            m = long_to_bytes(AdventureCryptosystem.decrypt((c1, c2)))
            print("Message:", m.decode())
            if m == b"Hi can I has flag":
                print("Of course! Here's the flag:", open('flag.txt', 'r').read())
        elif c == 3:
            keys = AdventureCryptosystem.get_ephemeral_key()
            print("Ephemeral key =", keys)
            for _ in range(100000):
                AdventureCryptosystem._next()
        else:
            break

if __name__ == "__main__":
    main()
```
{: data-file="chall.py"}  

This challenge is longer than the other challenges but I will break it down for you. This uses ELGamal Encryption which I actually never did a challenge for before, I had to learn it during the competition itself. I recommend you watch a video on how it works before continuing.  

Important things to note here, in ELGamal, Bob's exponent is suppposed to be perfectly random, however, within this code Bob's exponent is self.y which is very predictable due to 2 things. Firstly, if we run the code and pick the third option, it would update and tell us the new value of y which is small (0 to 1024), it will also tell us $$g^y \pmod{q}$$ and $$h^y \pmod{q}$$. Secondly, self.y is generated using an LCG whose parameters are paritially known which is the multiplication coefficient or self.a which is a constant at 123456789.

### Options  
#### Option 1  
Option 1 increments the next term of $$y$$, and provides us with $$g^y \pmod{q}$$ and $$mh^y \pmod{q}$$, it also memoized the ciphertext and plaintext pair within its internal dictionary (IMPORTANT).  

#### Option 2  
Option 2 allows the user to input CT1 and CT2 for decryption, if CT2 is within the memo, then there is no incrementing and the plaintext is directly outputted. If not it increments and decrypt as per normal.  

#### Option 3  
Option 3 sets the current value of y to a very small value between 0 and 1024, outputs $$g^y \pmod{q}$$ and $$h^y \pmod{q}$$, it then automatically runs the LCG 100k steps.  

#### Recovering Modulus  
In order for us to any form of operation we need to know the modulus, unfortunately the modulus is randomised, a strong prime and also very big, making it almost impossible for us to invert DLOG. However, it is possible for us to recover the secret modulus, as the modulus is constant within each run of the programme, we can consistently recover the modulus by calling option 3 multiple times within a session. Each call of option 3 gives us, $$y$$, $$g^y \pmod{q}$$ and $$h^y \pmod{q}$$.  

As we know that $$g := 2$$, we can recover $$q$$ by selecting option 3, checking if $$y \geq 512$$ then calculating $$2^y - (g^y \pmod{q})$$, this gives us a multiple of $$q$$. After we collect about 4 to 5 more of these, we can get their greatest common divisor which will be $$q$$.  

#### Endpoints  
Reading the code tells us that, we need to give 2 inputs ct1 and ct2 such that when it decrypts it using their algorithm, it decrypts to b"Hi can I has flag" in order for us to obtain the flag. In order for this to be true, we need:  

$$\text{CT1} \equiv g^y \pmod{q}$$  

$$\text{CT2} \equiv m(h^y) \pmod{q}$$  

However, we have a problem where self.y value is incremented before decryption, so we need to be able to deduce the value of $$g^y \pmod{q}$$ and $$h^y \pmod{q}$$ using previous terms of $$y$$.  
From the LCG, we can see that:  

$$y_{n + 1} \equiv ay_n + b \pmod{q - 1}$$ 

More importantly, we can express both $$g^{y_n} \pmod{q}$$ and $$h^{y_n} \pmod{q}$$ as:  

$$g^{y_n} \equiv (g^{y_{n - 1}})^a \times g^b \pmod{q}$$  

$$h^{y_n} \equiv (h^{y_{n - 1}})^a \times h^b \pmod{q}$$  

This way, if we are able to obtain $$g^b \pmod{q}$$ and $$h^b \pmod{q}$$, we will be able to precalculate the next term of y without needing to increment it. 

I saw that we were able to obtain 2 encrypted messages from selecting option 1, by selecting it twice we get:  

$$g^{y_0} \pmod{q}$$  

$$m_0 h^{y_0} \pmod{q}$$  

$$g^{y_1} \equiv (g^{y_0})^a \times g^b \pmod{q}$$  

$$m_1 h^{y_1} \equiv (h^{y_0})^a \times h^b \pmod{q}$$  

Rearranging we can solve for both $$g^b$$ and $$h^b$$, and using option 2 to decrypt the ciphertext to find their corresponding messages: 

$$g^b \equiv \frac{g^{y_1}}{g^{ay_0}} \pmod{q}$$  

$$h^b \equiv \frac{(m_1)^{-1}(m_1)h^{y_1}}{((m_0)^{-1}(m_0)h^{y_0})^a} \pmod{q}$$  

Now, that we have $$g^b \pmod{q}$$ and $$h^b \pmod{q}$$, we can encrypt the target message (m):  

$$c_1 \equiv (g^{y_1})^a \times g^b \pmod{q}$$  

$$c_2 \equiv m(h^{y_1}) \times h^b \pmod{q}$$  

Submitting these 2 into the decrypt function allows us to trigger the flag.

### Solve  
**Final Flag**: bctf{i5+th1s_br34k1nG-f0rw4rd_Secr3cy??}  

[solve.py](/assets/downloads/writeups/bctf26/electroman_adventures/Solve.py)  
[recover_q.py](/assets/downloads/writeups/bctf26/electroman_adventures/recover_q.py)  

```python
# from pwn import *
from Crypto.Util.number import bytes_to_long, long_to_bytes

# HOST = "challs.ctf.blahaj.sg"
# PORT = 5014

# p = remote(HOST, PORT)

msg = b"Hi can I has flag"
a = 123456789
q = 12978779065061818877825766935736265459746073922661759777622841166248792055761282183594983250125232417882116815996648284080374141533720545405652847251667311

gy0 = 10846138505057112221380886374915844161585622450519710036745174313491405909424746767787137211455739790899364674561160632365393406913636568541082412270172678
hy0 = 7893470164333658531325391055333326293859608776285688218436844726874200432916312922608541177691291017452776763338763834481582856479562356275936441959527359
gy1 = 9275722259069374327830710462646688972161871268888290732741919138101608832429044962377128262639615554692828929593321456655990116580171979449591805472488849
hy1 = 4499884767872303464400732692665169533447010503368322118363049022727466815406832542357844867142664761070528777085846600440356101222986109501003051534272840

m0 = b"oh hey! This uses a dictionary. Like Clubstep! You should try it out :]"
m1 = b"The song Electrodynamix was created by dj-Nate"

gb = gy1 * pow(gy0, -a, q) % q
hb = hy1 * pow(bytes_to_long(m1), -1, q) * pow(hy0 * pow(bytes_to_long(m0), -1, q), -a, q) % q

gy2 = pow(gy1, a, q) * gb % q 
hy2 = pow(hy1 * pow(bytes_to_long(m1), -1, q), a, q) * hb % q

c1 = gy2
c2 = bytes_to_long(msg) * hy2 % q

print(c1)
print(c2)

# p.interactive()
#bctf{i5+th1s_br34k1nG-f0rw4rd_Secr3cy??}
```
{: data-file="solve.py"}  

```python
from math import gcd

mults = [15744403932561434696684473303452629045213679255131528440951130063136634306810047014785327192773139116009306753343281054343052982015093732128676907826348393453243667093427105376842597045747450810226736212965888009579973291536364283377393441243073473346842797015027,
         388129523075177233787244872115625638814221504279174152784763009506512738171590370232943479118699411746469995386217834196362626136980487389857725418543339949048961458247137240636528751492601537482609504990073029406309160077293706358,
         34622310392506957584946940144288832324819178359103260074178033026772100877957520390515409281853501465865381150278099185090829619353184343436696050499329473733094700825161087096748710204458835631078819377916446666055715504351317873734539076278807121700857817443873870048683283,
         291996199527820493993034982764818644793165089227061464446808115134669461046405811990879034961166208068476949775793899632460206810850695025124280077965797188325805507388521147361960969238380242782,
         26672057731519417096319407162885031188579033289263632641585031247056148951270528286085723499667389366805522454181953150506677871772158547183221939968852019822766695838400859528456037269778127784377621300723325819180263981471365941614232404618]

q = 0
for v in mults:
    q = gcd(q, v)

print(q)
```
{: data-file="recover_q.py"}  
