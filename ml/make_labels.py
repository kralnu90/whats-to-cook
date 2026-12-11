import json, numpy as np, onnxruntime as ort, os, sys
from tokenizers import Tokenizer
# label shown in app, what CLIP is asked about, where it goes (main/carb/veg dropdown value, or "extra")
V = [
 ("chicken","raw chicken","main"),("beef mince","raw beef mince","main"),("pork sausages","raw pork sausages","main"),
 ("bacon","raw bacon rashers","main"),("eggs","eggs","main"),("cheese","a block of cheese","main"),
 ("tinned tuna","a tin of tuna","main"),("beans","a tin of baked beans","main"),("lentils","dried lentils","main"),
 ("tofu","a block of tofu","main"),("halloumi","halloumi cheese","main"),
 ("rice","a bag of uncooked rice","carb"),("pasta","dried pasta","carb"),("potatoes","potatoes","carb"),
 ("bread","a loaf of bread","carb"),("noodles","dried noodles","carb"),("couscous","couscous","carb"),("wraps","a pack of tortilla wraps","carb"),
 ("onion","onions","veg"),("peppers","bell peppers","veg"),("mushrooms","mushrooms","veg"),("carrots","carrots","veg"),
 ("frozen peas","frozen peas","veg"),("tinned tomatoes","a tin of chopped tomatoes","veg"),("spinach","fresh spinach leaves","veg"),("sweetcorn","sweetcorn","veg"),
 ("broccoli","broccoli","extra"),("cauliflower","cauliflower","extra"),("courgette","courgettes","extra"),("cucumber","a cucumber","extra"),
 ("tomatoes","fresh tomatoes","extra"),("garlic","garlic bulbs","extra"),("lemon","lemons","extra"),("cabbage","cabbage","extra"),
 ("leeks","leeks","extra"),("aubergine","an aubergine","extra"),("avocado","avocados","extra"),("chilli","red chillies","extra"),
 ("ginger","fresh ginger root","extra"),("milk","a bottle of milk","extra"),("butter","a block of butter","extra"),("yoghurt","a pot of yoghurt","extra"),
 ("cream","a pot of cream","extra"),("ham","sliced ham","extra"),("salmon","raw salmon fillets","extra"),("prawns","prawns","extra"),
 ("chorizo","chorizo sausage","extra"),("celery","celery","extra"),("sweet potato","sweet potatoes","extra"),("green beans","green beans","extra"),
]
BG = ["an empty shelf","the inside of a fridge","a kitchen worktop","a plate","a plastic container","a drinks bottle","a jar of sauce",
      "apples","bananas","oranges","grapes","strawberries","a person","a pet"]
T = ["a photo of {}.","a photo of {} in a fridge.","a close-up photo of {}."]
tok=Tokenizer.from_file('tokenizer.json'); tok.enable_padding(pad_id=tok.token_to_id('<|endoftext|>') or 0); tok.enable_truncation(77)
full=ort.InferenceSession('fp32.onnx', providers=['CPUExecutionProvider']); names=[o.name for o in full.get_outputs()]
def emb(nouns):
    out=[]
    for n in nouns:
        enc=tok.encode_batch([t.format(n) for t in T]); ids=np.array([e.ids for e in enc],np.int64); am=np.array([e.attention_mask for e in enc],np.int64)
        te=dict(zip(names, full.run(None,{'input_ids':ids,'attention_mask':am,'pixel_values':np.zeros((1,3,224,224),np.float32)})))['text_embeds']
        m=te.mean(0); out.append(m/np.linalg.norm(m))
    return np.array(out,np.float32)
E=np.concatenate([emb([v[1] for v in V]), emb(BG)])
os.makedirs('out',exist_ok=True); E.astype('<f4').tofile('out/text.bin')
json.dump({"scale":50.0,"dim":512,"labels":[{"name":v[0],"slot":v[2]} for v in V]+[{"name":b,"slot":"none"} for b in BG]},open('out/labels.json','w'),indent=0)
print('labels', len(V), '+ decoys', len(BG), '| text.bin', os.path.getsize('out/text.bin'), 'bytes')
