import sherpa_onnx as so,numpy as np,glob,soundfile as sf
from scipy.signal import resample_poly
import sys;sys.path.insert(0,'.')
a=glob.glob('asr/*')[0];p=[x for x in glob.glob(a+'/*encoder*.onnx') if 'int8' in x][0]
rec=so.OfflineRecognizer.from_whisper(encoder=p,decoder=p.replace('encoder','decoder'),tokens=glob.glob(a+'/*tokens.txt')[0],language='fr',num_threads=2)
def asr(x,sr):
    s=rec.create_stream();x=np.concatenate([np.zeros(sr//3),x,np.zeros(sr//2)]);s.accept_waveform(sr,x.astype(np.float32));rec.decode_stream(s);return s.result.text
def f0(x,sr):
    r=[]
    for i in range(0,len(x)-2048,1024):
        w=x[i:i+2048];w=w-w.mean()
        if abs(w).max()<.05:continue
        c=np.correlate(w,w,'full')[2047:];lo,hi=sr//400,sr//60;k=lo+np.argmax(c[lo:hi])
        if c[k]>.5*c[0]:r.append(sr/k)
    return np.median(r) if r else 0
def piper(n):
    from piper import PiperVoice
    d=glob.glob(f'tts_{n}/*/*.onnx')[0];return PiperVoice.load(d)
def psay(v,s,sid=0,ls=1.0,ns=.667,nw=.8):
    from piper import SynthesisConfig
    c=list(v.synthesize(s,syn_config=SynthesisConfig(speaker_id=sid,length_scale=ls,noise_scale=ns,noise_w_scale=nw)))
    return np.concatenate([q.audio_float_array for q in c]),c[0].sample_rate
if __name__=='__main__':
    L=["Léo. T'as menti combien de fois ce matin ?","Que j'étais coincé dans les bouchons.","Allô maman ? Oui, je mange bien."]
    for n,sid in(('fr_FR-gilles-low',0),('fr_FR-upmc-medium',0),('fr_FR-upmc-medium',1)):
        t=piper(n)
        for s in L:
            x,sr=psay(t,s,sid);print(n,sid,round(len(x)/sr,2),round(f0(x,sr)),asr(x,sr))
    from kokoro_onnx import Kokoro
    k=Kokoro('voix/k.onnx','voix/voices.bin');V=k.voices;fr=V['ff_siwis']
    for m in('em_alex','im_nicola','am_puck','am_michael','pm_alex','em_santa'):
      for w in(.6,.8):
        v=(fr*(1-w)+V[m]*w).astype(np.float32)
        for s in L:
            x,sr=k.create(s,voice=v,speed=1.05,lang='fr-fr');print(m,w,round(len(x)/sr,2),round(f0(x,sr)),asr(x,sr))
