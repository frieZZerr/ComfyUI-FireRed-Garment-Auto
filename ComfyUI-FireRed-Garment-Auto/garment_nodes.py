import json
import re
import torch

FLAG_NAMES = ("background", "hat", "hair", "sunglasses", "upper_clothes", "skirt", "pants", "dress", "belt", "left_shoe", "right_shoe", "face", "left_leg", "right_leg", "left_arm", "right_arm", "bag", "scarf")

class FireRedGarmentToSCHPFlags:
    OUTPUTS = FLAG_NAMES
    RETURN_TYPES = ("BOOLEAN",) * len(OUTPUTS)
    RETURN_NAMES = OUTPUTS
    FUNCTION = "map_garments"
    CATEGORY = "FireRed/Automation"
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"response": ("STRING", {"multiline": True})}}
    def _labels(self, response):
        if not isinstance(response, str) or not response.strip(): return set()
        s = re.sub(r"<think>.*?</think>", "", response, flags=re.I|re.S).strip()
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.I).strip()
        data = None
        try: data = json.loads(s)
        except Exception:
            m = re.search(r"\{.*?\}", s, flags=re.S)
            if m:
                try: data = json.loads(m.group(0))
                except Exception: pass
        raw=[]
        if isinstance(data,dict):
            raw=data.get("garments",[])
            if isinstance(raw,str): raw=[raw]
        elif isinstance(data,list): raw=data
        aliases={"top":"upper_clothes","shirt":"upper_clothes","blouse":"upper_clothes","jacket":"upper_clothes","coat":"upper_clothes","sweater":"upper_clothes","hoodie":"upper_clothes","cardigan":"upper_clothes","blazer":"upper_clothes","jeans":"pants","trousers":"pants","shorts":"pants","footwear":"shoes","shoe":"shoes","sneakers":"shoes","boots":"shoes","heels":"shoes","trainers":"shoes","cap":"hat"}
        valid={"upper_clothes","skirt","pants","dress","belt","shoes","left_shoe","right_shoe","scarf","hat"}
        for item in raw:
            if isinstance(item,str):
                label=item.strip().lower().replace(" ","_").replace("-","_")
                label=aliases.get(label,label)
                if label in valid: return {label}
        return set()
    def map_garments(self,response):
        labels=self._labels(response); flags={n:False for n in self.OUTPUTS}
        for label in labels:
            if label=="shoes": flags["left_shoe"]=flags["right_shoe"]=True
            elif label in flags: flags[label]=True
        return tuple(flags[n] for n in self.OUTPUTS)

class FireRedExecutionGate:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"conditioning":("CONDITIONING",),"mask_dependency":("MASK",)}}
    RETURN_TYPES=("CONDITIONING",); RETURN_NAMES=("CONDITIONING",)
    FUNCTION="gate"; CATEGORY="FireRed/Automation"
    def gate(self,conditioning,mask_dependency): return (conditioning,)

class FireRedOptionalReferenceImage:
    """Auto-detect the neutral gray LoadImage placeholder; activate only real uploads."""
    @classmethod
    def INPUT_TYPES(cls): return {"required":{"image":("IMAGE",)}}
    RETURN_TYPES=("IMAGE","BOOLEAN"); RETURN_NAMES=("IMAGE","enabled")
    FUNCTION="apply"; CATEGORY="FireRed/Automation"
    def apply(self,image):
        # Supplied placeholder is RGB 128/255. Real photos differ substantially.
        distance=torch.mean(torch.abs(image.float()-(128.0/255.0))).item()
        enabled=distance>0.015
        if enabled: return (image,True)
        return (torch.full_like(image,0.5),False)

class FireRedMergeGarmentFlags:
    @classmethod
    def INPUT_TYPES(cls):
        req={}
        for g in (1,2):
            for name in FLAG_NAMES: req[f"ref{g}_{name}"]=("BOOLEAN",{"default":False})
        req["ref2_enabled"]=("BOOLEAN",{"default":False})
        return {"required":req}
    RETURN_TYPES=("BOOLEAN",)*len(FLAG_NAMES); RETURN_NAMES=FLAG_NAMES
    FUNCTION="merge"; CATEGORY="FireRed/Automation"
    def merge(self,ref2_enabled=False,**kwargs):
        return tuple(bool(kwargs.get(f"ref1_{n}",False)) or (bool(kwargs.get(f"ref2_{n}",False)) if ref2_enabled else False) for n in FLAG_NAMES)

NODE_CLASS_MAPPINGS={"FireRed_GarmentToSCHPFlags":FireRedGarmentToSCHPFlags,"FireRed_ExecutionGate":FireRedExecutionGate,"FireRed_OptionalReferenceImage":FireRedOptionalReferenceImage,"FireRed_MergeGarmentFlags":FireRedMergeGarmentFlags}
NODE_DISPLAY_NAME_MAPPINGS={"FireRed_GarmentToSCHPFlags":"Garment Class → SCHP Flags (Single Target)","FireRed_ExecutionGate":"Execution Gate (Wait for Garment Mask)","FireRed_OptionalReferenceImage":"Auto-detect Optional Reference Image","FireRed_MergeGarmentFlags":"Merge Garment Flags (1 or 2 References)"}
