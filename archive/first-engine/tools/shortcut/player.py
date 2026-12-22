"""Offline sung guide. Drive Kokoro's duration alignment and excitation with a score."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
import onnxruntime as ort
import soundfile as sf

HERE=Path(__file__).resolve().parents[2]/'lab'/'shortcut-k'
VOCAB=json.loads((HERE/'specs.json').read_text())['vocab']

def adapt():
    import onnx
    from onnx import TensorProto as Type, helper as H
    model=onnx.load(HERE/'model.onnx')
    graph=model.graph
    def redirect(src,name,kind,dims):
        graph.input.append(H.make_tensor_value_info(name,kind,dims))
        count=0
        for n in graph.node:
            for k,y in enumerate(n.input):
                if y==src:
                    n.input[k]=name
                    count+=1
        assert count==1,(src,count)
        graph.output.append(H.make_tensor_value_info(src,kind,dims))
    redirect('/encoder/Gather_output_0','durations',Type.INT64,['ntokens'])
    redirect('/encoder/Reshape_output_0','pitch',Type.FLOAT,[1,'frames'])
    graph.output.append(H.make_tensor_value_info('/encoder/Reshape_1_output_0',Type.FLOAT,[1,'frames']))
    onnx.save(model,HERE/'musical.onnx')

@lru_cache(None)
def engine():
    if not (HERE/'musical.onnx').exists(): adapt()
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    opt.inter_op_num_threads=1
    opt.log_severity_level=3
    return ort.InferenceSession(str(HERE/'musical.onnx'),opt,providers=['CPUExecutionProvider'])

@lru_cache(None)
def speaker(name):
    return np.fromfile(HERE/(name+'.bin'),np.float32).reshape(-1,256)

def call(phon,style,dur,frequency):
    args=dict(input_ids=np.array([[0]+[VOCAB[p] for p in phon]+[0]],np.int64),style=style[None].astype('f'),speed=np.ones(1,'f'),durations=np.asarray(dur,np.int64),pitch=np.asarray(frequency,'f').reshape(1,-1))
    z=engine().run(None,args)
    return [a.reshape(-1) for a in z]

if __name__=='__main__':
    ph='I nˈO ə ʃˈɔɹtkˌʌt. ɪt tˈAks ˈɔl nˈIt.'
    s=speaker('am_michael')[len(ph)]
    dur=[4]*(len(ph)+2)
    def go(d,p=None):return call(ph,s,d,np.zeros(2*sum(d)) if p is None else p)
    _,d,_,_=go(dur)
    _,_,f,n=go(d)
    print(len(f),d.sum(),np.round(np.percentile(f,[1,25,50,75,99])),np.round(np.percentile(n,[1,25,50,75,99]),2))
    print(' '.join(p+str(m) for p,m in zip('^'+ph+'$',d)))
    y,*_=go(d,f)
    print(len(y),len(y)/sum(d))
    sf.write(HERE/'talk.wav',y,24000)
