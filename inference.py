import json, math
from pathlib import Path
import numpy as np

def decode(text, windows, threshold):
    best, null, bounds = -np.inf, np.inf, None
    for s,e,off in windows:
        null = min(null, s[0]+e[0])
        ctx = np.flatnonzero(off[:,0] >= 0)
        starts = ctx[np.argsort(s[ctx])[-20:]]
        ends = ctx[np.argsort(e[ctx])[-20:]]
        size = ends[None,:]-starts[:,None]+1
        mask = (size>=1)&(size<=30)
        if mask.any():
            scores = np.where(mask, s[starts,None]+e[ends][None,:], -np.inf)
            i,j = np.unravel_index(scores.argmax(),scores.shape)
            if scores[i,j]>best:
                best = scores[i,j]
                bounds = int(off[starts[i],0]),int(off[ends[j],1])
    margin = float(np.clip(null-best,-1e6,1e6))
    if bounds is None:
        return dict(answer='',start=0,end=0,confidence=None,margin=None)
    lo,hi = (0,0) if margin>threshold else bounds
    return dict(answer=text[lo:hi],start=lo,end=hi,margin=margin,
                confidence=1/(1+math.exp(-abs(margin-threshold))))

def load(folder='bundle'):
    import torch
    from transformers import AutoTokenizer,AutoModelForQuestionAnswering
    cfg=json.loads((Path(folder)/'policy.json').read_text())
    assert (cfg['length'],cfg['stride'],cfg['limit'],cfg['top'])==(384,128,30,20)
    torch.set_num_threads(1)
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,use_fast=True)
    model=AutoModelForQuestionAnswering.from_pretrained(folder,local_files_only=True).cpu().float().eval()
    @torch.inference_mode()
    def predict(text,q):
        if len(tok.encode(q.strip(),add_special_tokens=False))>128:
            raise ValueError('Shorten the question to 128 tokens or fewer.')
        enc=tok(q.strip(),text,truncation='only_second',max_length=384,stride=128,
                return_overflowing_tokens=True,return_offsets_mapping=True)
        windows=[]
        for i,ids in enumerate(enc['input_ids']):
            off=np.array([v if k==1 else [-1,-1] for k,v in zip(enc.sequence_ids(i),enc['offset_mapping'][i])])
            out=model(input_ids=torch.tensor([ids]),attention_mask=torch.tensor([enc['attention_mask'][i]]))
            windows.append((out.start_logits[0].numpy(),out.end_logits[0].numpy(),off))
        return decode(text,windows,cfg['threshold'])
    return predict