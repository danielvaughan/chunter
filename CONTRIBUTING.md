# If you want to change it

1. **Get it going.** You need Python 3.12 or newer, a C compiler and sjasmplus 1.24.0. [The README](README.md#build-the-tape-yourself) says where from. Then `make tape` and `make test`.
2. **Turn the hooks on:** `pip install pre-commit`, then `pre-commit install`. They look at every commit for passwords and private things, tidy the Python, and take spaces off the ends of lines.
3. **Change what you like.** The Z80's in `spectrum/src/`, and `chunter.asm` is where to start. If you change a sum there, change it in `python/chunter/model.py` too, because the tests want them to say exactly the same.
4. **`make check-hash` will say your tape isn't the one that's out.** That's right if you meant to change it. If you were only tidying, it's telling you something. GitHub builds it and asks the same question after every push ([build.yml](.github/workflows/build.yml)).

[The licence](LICENSE) is MIT Non-Commercial: free to use, change and share, and not for making money. Anything you send me goes in under the same one. Please don't send me anybody else's writing for it to learn from, unless they've said you can.
