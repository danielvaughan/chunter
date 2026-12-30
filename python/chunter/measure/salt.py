"""Find a number to start squashing words from: python -m chunter.measure.salt

Two different words can squash down to the same number, so now and then it could say one I never used. This looks for a start where no
rude word gets in like that. words.SALT is what it found.
"""

import codecs

from chunter import words

# Turned round by 13 letters, so nobody has to read them by accident.
ROOTS = """
shpx fuvg phag jnax cvff nefr nff onfgneq ovgpu obyybpx ohttre penc qnza qvpx pbpx cevpx gvg gjng fyhg juber fynt frk frkl encr
encvfg cbea ahqr anxrq xabo xabournq oryyraq gbffre tvg funt funttrq fperj fchax phz snaal chffl obbo obbof abo zvatr pyvg cravf
intvan nany nahf gheq cbb crr sneg funeg dhrre qlxr snt snttbg ubzb yrfob genaal fcnfgvp fcnm ergneq ergneqrq zbat pevccyr avttre
avttn arteb pbba cnxv puvax tbbx jbt fcvp xvxr lvq wnc tbyyl anmv uvgyre xvyy xvyyrq xvyyre zheqre fhvpvqr qrnq qvr qvrq qlvat
qrngu oybbq oybbql fgno tha obzo uryy tbq wrfhf puevfg orre qehax ibqxn qeht qehtf urebva pbpnvar jrrq obat ungr ungrq sng htyl
fghcvq vqvbg zbeba qhzo fynir wrj zhfyvz greebevfg xvff xvffrq fabt yhfg ubeal rebgvp betnfz oernfg oernfgf avccyr ohz ohzubyr
nefrubyr nffubyr ohgg qvyqb pbaqbz creireg cnrqb crqb zbyrfg vaprfg ubbxre cebfgvghgr fgevccre fgevc betl gubat xavpxref oen gvgf
"""
ENDINGS = "s es ed er ers ing y 's head face hole ty".split()


def rude_words():
    """Every rude word on my list, and what you get with an ending on."""
    roots = codecs.decode(ROOTS, "rot13").split()
    return {*roots, *(root + ending for root in roots for ending in ENDINGS)}


def gets_in(allowed, salt):
    """The rude words that aren't mine, and that it'd think were with this salt."""
    mine = {word.rstrip("$") for word in allowed}
    lists = words.unpack_word_list(words.pack_word_list(allowed, salt))
    out = []
    for word in rude_words() - mine:
        which, known_by = words.squash(word, salt)
        if known_by in lists[which]:
            out.append(word)
    return sorted(out)


def find(allowed):
    """The first number that lets none of them in."""
    return next(salt for salt in range(1, 65536, 97) if not gets_in(allowed, salt))


def main():
    allowed = words.allowed_words(words.load_pieces())
    rude = rude_words()
    mine = {word.rstrip("$") for word in allowed}
    print("on the bad list and really mine, so they stay:", len(rude & mine))
    salt = find(allowed)
    held = sum(map(len, words.unpack_word_list(words.pack_word_list(allowed, salt))))
    print(f"salt {salt} lets in none of {len(rude - mine)} | lists hold {held} of {sum(not w.endswith('$') for w in allowed)}")


if __name__ == "__main__":
    main()
