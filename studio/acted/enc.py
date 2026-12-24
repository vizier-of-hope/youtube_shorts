"""enc.py prompts.json -> wan/emb/NAME.pt : reads scene descriptions with the umt5 text encoder, one layer in memory at a time"""
import sys,json,torch,numpy as np,time,os; from gguf import GGUFReader,dequantize; from transformers import AutoTokenizer,UMT5Config; from transformers.models.umt5.modeling_umt5 import UMT5Block
from transformers.models.umt5 import modeling_umt5 as M
W="/home/user/youtube_shorts/build/work/wan/"; os.makedirs(W+"emb",exist_ok=True); torch.set_num_threads(4); t0=time.time()
J={k:v for k,v in json.load(open(sys.argv[1])).items() if not os.path.exists(W+f"emb/{k}.pt") or "-f" in sys.argv}
if not J: print("nothing new"); sys.exit()
tok=AutoTokenizer.from_pretrained(W+"tok"); cfg=UMT5Config(**{k:v for k,v in json.load(open(W+"te/config.json")).items() if k not in("architectures","torch_dtype","transformers_version")}); cfg.is_decoder=False; cfg.use_cache=False; cfg._attn_implementation="eager"
R={t.name:t for t in GGUFReader(W+"umt5.gguf").tensors}; g=lambda n: torch.from_numpy(np.array(dequantize(R[n].data,R[n].tensor_type))).to(torch.bfloat16)
b=tok(list(J.values()),padding="longest",truncation=True,max_length=512,return_tensors="pt"); ids,mask=b.input_ids,b.attention_mask; print("tokens",ids.shape,flush=True)
e=R["token_embd.weight"]; u,inv=ids.unique(return_inverse=True); rows=np.stack([np.array(dequantize(e.data[i:i+1],e.tensor_type)).reshape(-1) for i in u.tolist()]); x=torch.from_numpy(rows)[inv].to(torch.bfloat16)
mk=((1-mask[:,None,None,:].float())*torch.finfo(torch.bfloat16).min).to(torch.bfloat16); MAP={"attn_q.weight":"layer.0.SelfAttention.q.weight","attn_k.weight":"layer.0.SelfAttention.k.weight","attn_v.weight":"layer.0.SelfAttention.v.weight","attn_o.weight":"layer.0.SelfAttention.o.weight","attn_rel_b.weight":"layer.0.SelfAttention.relative_attention_bias.weight","attn_norm.weight":"layer.0.layer_norm.weight","ffn_gate.weight":"layer.1.DenseReluDense.wi_0.weight","ffn_up.weight":"layer.1.DenseReluDense.wi_1.weight","ffn_down.weight":"layer.1.DenseReluDense.wo.weight","ffn_norm.weight":"layer.1.layer_norm.weight"}
with torch.inference_mode():
    for i in range(cfg.num_layers):
        with torch.device("meta"): B=UMT5Block(cfg,layer_idx=i)
        B.load_state_dict({v:g(f"enc.blk.{i}.{k}") for k,v in MAP.items()},strict=True,assign=True); B.eval(); o=B(x,attention_mask=mk); x=o[0] if isinstance(o,tuple) else o
        if i==0: print("one layer",round(time.time()-t0,1),"s",flush=True)
    n=g("enc.output_norm.weight").float(); x=x.float(); x=x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+cfg.layer_norm_epsilon)*n
for k,z,m in zip(J,x,mask): torch.save(z[:int(m.sum())].to(torch.bfloat16).clone(),W+f"emb/{k}.pt")
print("encoded",len(J),"in",round(time.time()-t0),"s; mean",x.abs().mean().item(),x.isnan().any().item())
