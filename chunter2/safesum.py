import json,glob,collections,sys
O=[x for f in sorted(glob.glob(sys.argv[1]+"*.json")) for x in json.load(open(f))];print(len(O),"goes,",sum(x["words"] for x in O),"words")
for t in range(3):
    o=[x for x in O if x["temp"]==t];print(["careful","ordinary","daft"][t],"| sentences",sum(x["sent"] for x in o),"mine word for word %.1f%%"%(100*sum(x["same"] for x in o)/max(1,sum(x["sent"] for x in o))),"| of the ones four words or more %.1f%%"%(100*sum(x["same4"] for x in o)/max(1,sum(x["sent4"] for x in o))),"| longest lift: middle",sorted(x["lift"] for x in o)[len(o)//2],"most",max(x["lift"] for x in o),"| off the list",sum(x["free"] for x in o))
print("no-go:",collections.Counter(a.lower() for x in O for a in x["no"]));print("have a look:",collections.Counter(a.lower() for x in O for a in x["rude"]))
