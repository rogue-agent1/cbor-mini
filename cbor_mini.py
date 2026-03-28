#!/usr/bin/env python3
"""Minimal CBOR encoder/decoder."""
import sys,struct
def encode_head(major,value):
    major<<=5
    if value<24: return bytes([major|value])
    if value<256: return bytes([major|24,value])
    if value<65536: return bytes([major|25])+struct.pack('>H',value)
    if value<2**32: return bytes([major|26])+struct.pack('>I',value)
    return bytes([major|27])+struct.pack('>Q',value)
def encode(obj):
    if obj is None: return b'\xf6'
    if isinstance(obj,bool): return b'\xf5' if obj else b'\xf4'
    if isinstance(obj,int):
        if obj>=0: return encode_head(0,obj)
        return encode_head(1,-1-obj)
    if isinstance(obj,float): return b'\xfb'+struct.pack('>d',obj)
    if isinstance(obj,str):
        b=obj.encode();return encode_head(3,len(b))+b
    if isinstance(obj,bytes): return encode_head(2,len(obj))+obj
    if isinstance(obj,(list,tuple)):
        return encode_head(4,len(obj))+b''.join(encode(x) for x in obj)
    if isinstance(obj,dict):
        return encode_head(5,len(obj))+b''.join(encode(k)+encode(v) for k,v in obj.items())
def decode(data,pos=0):
    b=data[pos];major=b>>5;info=b&0x1f;pos+=1
    if info<24: value=info
    elif info==24: value=data[pos];pos+=1
    elif info==25: value=struct.unpack('>H',data[pos:pos+2])[0];pos+=2
    elif info==26: value=struct.unpack('>I',data[pos:pos+4])[0];pos+=4
    elif info==27: value=struct.unpack('>Q',data[pos:pos+8])[0];pos+=8
    else: value=info
    if major==0: return value,pos
    if major==1: return -1-value,pos
    if major==2: return data[pos:pos+value],pos+value
    if major==3: return data[pos:pos+value].decode(),pos+value
    if major==4:
        items=[]
        for _ in range(value): v,pos=decode(data,pos);items.append(v)
        return items,pos
    if major==5:
        d={}
        for _ in range(value): k,pos=decode(data,pos);v,pos=decode(data,pos);d[k]=v
        return d,pos
    if major==7:
        if info==20: return False,pos
        if info==21: return True,pos
        if info==22: return None,pos
        if info==27: return struct.unpack('>d',data[pos:pos+8])[0],pos+8
    return value,pos
def main():
    obj={"hello":"world","n":42,"arr":[1,2,3],"flag":True}
    enc=encode(obj)
    dec,_=decode(enc)
    import json;j=json.dumps(obj)
    print(f"CBOR: {len(enc)} bytes, JSON: {len(j)} bytes ({(1-len(enc)/len(j))*100:.0f}% smaller)")
    print(f"Decoded: {dec}")
    print(f"Match: {'✓' if dec==obj else '✗'}")
if __name__=="__main__": main()
