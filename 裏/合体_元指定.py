# 取り出した鍛えた部分(LoRA)を元の小さいAIに合わせて、Macで動く1つのフォルダにする（12/15 新しく書いた物）
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import sys,os,glob,json,shutil,torch,transformers
from peft import PeftModel
from huggingface_hub import snapshot_download
os.chdir(basho.zunou(sys.argv[1]))
cfg=glob.glob("lora/**/adapter_config.json",recursive=True)[0]; ad=os.path.dirname(cfg)
name=json.load(open(cfg))["base_model_name_or_path"]; print("元のAI",name)
bd=snapshot_download(os.environ.get("MOTO","Qwen/Qwen3.5-4B"))  # 中に書かれた名前(togethercomputer/…)は公開されていないので、同じ元のAIの公開名で取る
cls=getattr(transformers,json.load(open(os.path.join(bd,"config.json")))["architectures"][0])
m=PeftModel.from_pretrained(cls.from_pretrained(bd,torch_dtype=torch.bfloat16),ad).merge_and_unload()
out="鍛えたAI"; m.save_pretrained(out,safe_serialization=True)
for f in os.listdir(bd):
    p=os.path.join(bd,f)
    if os.path.isfile(p) and not f.endswith(".safetensors") and f!="config.json" and not os.path.exists(os.path.join(out,f)): shutil.copy(p,out)
print("できた",out,os.listdir(out))
