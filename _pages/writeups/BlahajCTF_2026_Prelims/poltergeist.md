---
layout: terminal_centered
title: Poltergeist - BlahajCTF 2026
permalink: /writeups/bctf26/poltergeist/
date: 2026-12-06
category: writeups
---

# Description  
Author: warri  
Description: Legends claim of a phantom ship, one that sailed out to sea and never returned. It is said that the crew of ghosts found great treasure, only if your parameters are true...  
Challenge files:  
[chall.py](/assets/downloads/writeups/bctf26/poltergeist/chall.py)  

### Writeup  
```python
# Ghost Curve:
# y^2 = x^3 + ??? x + ?? (mod p)
p = 2**512 - 569        # prime modulus

# Some points on this phantom/ghost curve are
# F = (1, y) where y^2 == FLAG in big endian
# P = (1337, 5677354430001392676838406772558437678773424545357995372914951027122497370439260354690690999318230638537508735025082103403124090783605419426131561485423875)
# Q = (133713371337, 5951210342571451265496903119671241226505399674579450372388509293377891513365238105521564901694899853454267126019224271938139557678568202189664334461607088)
```
{: data-file="chall.py"}  

We are given a ghost curve, where we have 3 points that are related through this ghost curve. We know the x and y coordinates of 2 points and only the x coordinate for the final point, where its y coordinate is the flag in long format. Denote the x-coordinate of P as $$x_1$$ and the y-coordinate of P as $$y_1$$, the x-coordinate of Q as $$x_2$$ and the y-coordinate of Q as $$y_2$$. Let us also denote the unknown coefficients of the ghost curve as $$a$$ and $$b$$, where $$a$$ is the coefficient of $$x$$ and $$b$$ is the constant. Using this, we can construct 2 equations:  

$${y_1}^2 \equiv {x_1}^3 + ax_1 + b \pmod{p}$$  

$${y_2}^2 \equiv {x_2}^3 + ax_2 + b \pmod{p}$$

Let's put the 2 equations together:  

$${y_1}^2 - {y_2}^2 \equiv {x_1}^3 - {x_2}^3 + a(x_1 - x_2) \pmod{p}$$ 

Rearrange to isolate $$a$$:  

$$a \equiv \frac{ {y_1}^2 - {y_2}^2 - {x_1}^3 + {x_2}^3 }{x_1 - x_2} \pmod{p}$$

Now that we have $$a$$, we can simply solve for $$b$$:  

$$b \equiv {y_1}^2 - {x_1}^3 - a{x_1} \pmod{p}$$  

Now that we have the coefficients of the curve, we can solve for the y-coordinate for F:  

$${F_y}^{2} = 1 + a + b \pmod{p}$$  

### Solve  
**Final Flag**: bctf{ev3n-1nvis1bl3_ph4nt0ms_c4n_be-f0und...with-Orbs}

[solve.py](/assets/downloads/writeups/bctf26/poltergeist/Poltergeist_Solve.py)  

```python
import math
from Crypto.Util.number import long_to_bytes

p = 2**512 - 569

x1 = 1337
y1 = 5677354430001392676838406772558437678773424545357995372914951027122497370439260354690690999318230638537508735025082103403124090783605419426131561485423875
x2 = 133713371337
y2 = 5951210342571451265496903119671241226505399674579450372388509293377891513365238105521564901694899853454267126019224271938139557678568202189664334461607088

x1x2_inverse = pow(x1 - x2, -1, p)
a = ((y1 ** 2 - y2 ** 2 + x2 ** 3 - x1 ** 3) * x1x2_inverse)
b = (y1 ** 2 - x1 ** 3 - a * x1)

print(a)
print(b)

flag = long_to_bytes((1 + a + b) % p)
print(flag)

#bctf{ev3n-1nvis1bl3_ph4nt0ms_c4n_be-f0und...with-Orbs}
```

