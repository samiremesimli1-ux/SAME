"""Reference-based ASR metrics. WER/CER are undefined without human reference."""
import unicodedata,re,math,wave,array,sys
def normalize(s):
    s=unicodedata.normalize("NFC",s).replace("İ","i").replace("I","ı").lower()
    return " ".join(re.findall(r"[^\W_]+",s,re.UNICODE))
def distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]
def compare(reference,hypothesis):
    a,b=normalize(reference),normalize(hypothesis)
    if not a:raise ValueError("Etalon mətn boşdur.")
    aw,bw=a.split(),b.split();ac,bc=a.replace(" ",""),b.replace(" ","")
    if len(ac)*len(bc)>80_000_000:raise ValueError("Etalon üçün daha qısa audio nümunəsi seçin.")
    return {"wer":distance(aw,bw)/len(aw),"cer":distance(ac,bc)/len(ac),"reference_words":len(aw),"reference_characters":len(ac)}
def acoustics(path):
    frames=0;sum_sq=0;clipped=0;quiet=0;blocks=0
    with wave.open(str(path),"rb") as w:
        while True:
            raw=w.readframes(w.getframerate())
            if not raw:break
            vals=array.array("h",raw)
            if sys.byteorder!="little":vals.byteswap()
            n=len(vals)
            if not n:continue
            energy=sum(x*x for x in vals);frames+=n;sum_sq+=energy;clipped+=sum(abs(x)>=32760 for x in vals);blocks+=1
            quiet+=energy/n<((32768*10**(-45/20))**2)
    if not frames:return {}
    return {"rms_dbfs":round(20*math.log10(max(math.sqrt(sum_sq/frames)/32768,1e-9)),1),"clipped_sample_pct":round(clipped/frames*100,4),"quiet_block_pct":round(quiet/max(1,blocks)*100,1)}
