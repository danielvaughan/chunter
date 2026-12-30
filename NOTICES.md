# Other people's work in here

## The dice

The lines after `dice:` in `chunter2/hot2.asm`, `chunter2/chunter.asm` and `first-chunter/chunter.asm` (and so in `chunter2/chunter2.asm`, which is made from them) are John Metcalf's 16-bit xorshift for the Z80, from [his page](http://www.retroprogramming.com/2017/07/xorshift-pseudorandom-numbers-in-z80.html). Only where the seed's kept is different. The page doesn't say what you may do with them. They aren't covered by the licence in this repository.

HippoGPT has the same lines, called `xrnd`, in `src/z80/ui.asm`, and says they're his too. I read HippoGPT before I wrote Chunter, so here's its notice as well. Nothing else in here is out of it.

```text
MIT License

Copyright (c) 2026 Discourage (github.com/Chegleyev)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
