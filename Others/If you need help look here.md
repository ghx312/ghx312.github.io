This is not a page, just for me to remember how to add/change things on this website

When you want to add changes to your website:
git add .
git commit -m "Message Here"
git push

When you want to run your website locally:
bundle exec jekyll serve

Markdown Syntax:
If you want to input code use:
{% raw %} + {% endraw %}
Put the code inside these: `` to remove markdown formatting like Italics and Bold

New Code Blocks:
```python
from pwn import *
r = remote("chall.sctf.sg", 31337)
print(r.recvline())
```

```python
n = 0xc0ffee1337
```
{: data-file="solve.py"}

LaTeX:
Put your math in double dollar signs

Centering Images:
Append this to the end of the image:  {: style="display: block; margin: 0 auto;"}

Adding subtext to pictures:
![Here lies a picture](/assets/downloads/notes/crypto/ecc/secp256k1.png "secp256k1: The curve that protects bitcoin. $$y^2 = x^3 + 7$$"){: style="display: block; margin: 0 auto;"}

Size of picture:
{: style="display: block; margin: 0 auto; width: 400px;"}
