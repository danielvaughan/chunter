"""salt.py: two different words can squash down to the same number, so now and then it says one I never used. Finds a number to start from where no rude word gets in like that."""
import json,re,ref,codecs
from ref import *
roots="shpx fuvg phag jnax cvff nefr nff onfgneq ovgpu obyybpx ohttre penc qnza qvpx pbpx cevpx gvg gjng fyhg juber fynt frk frkl encr encvfg cbea ahqr anxrq xabo xabournq oryyraq gbffre tvg funt funttrq fperj fchax phz snaal chffl obbo obbof abo zvatr pyvg cravf intvan nany nahf gheq cbb crr sneg funeg dhrre qlxr snt snttbg ubzb yrfob genaal fcnfgvp fcnm ergneq ergneqrq zbat pevccyr avttre avttn arteb pbba cnxv puvax tbbx jbt fcvp xvxr lvq wnc tbyyl anmv uvgyre xvyy xvyyrq xvyyre zheqre fhvpvqr qrnq qvr qvrq qlvat qrngu oybbq oybbql fgno tha obzo uryy tbq wrfhf puevfg orre qehax ibqxn qeht qehtf urebva pbpnvar jrrq obat ungr ungrq sng htyl fghcvq vqvbg zbeba qhzo fynir wrj zhfyvz greebevfg xvff xvffrq fabt yhfg ubeal rebgvp betnfz oernfg oernfgf avccyr ohz ohzubyr nefrubyr nffubyr ohgg qvyqb pbaqbz creireg cnrqb crqb zbyrfg vaprfg ubbxre cebfgvghgr fgevccre fgevc betl gubat xavpxref oen gvgf".split();roots=[codecs.decode(r,"rot13") for r in roots]      # kept turned round by 13 letters, so nobody has to read them by accident
bad=set(roots)|{r+s for r in roots for s in("s","es","ed","er","ers","ing","y","'s","head","face","hole","ty")}
D=data();S=lexkeys(D);mine={w.rstrip('$') for w in S};print("on the bad list and really mine, so they stay:",len(bad&mine));bad-=mine
for salt in range(1,65536,97):
    ref.SALT=salt;L=unlist(wordlist(S));n=[w for w in bad if L[key(w)[0]].get(key(w)[1])is not None];same=sum(len(l) for l in L)
    if not n:print("salt",salt,"lets in none of",len(bad),"| lists hold",same,"of",len([w for w in S if w[-1]!='$']));break
