#!/usr/bin/env python3
"""Omni Router: transient neural firing over a tool registry.
Score = capability match x success x recency / cost. Top-k wake, rest dormant.
Relays: chain chosen by output->input type compatibility + gate."""
import json, sys, math, time
from pathlib import Path
REG=Path(__file__).with_name("registry.json")
def load(): return json.loads(REG.read_text())
def score(tool, task):
    words=set(task.lower().split()); caps=set(tool["capabilities"])
    match=len(words & caps)/max(1,len(caps))
    if match==0: return 0
    age_days=(time.time()-tool.get("last_fired",0))/86400
    recency=math.exp(-age_days/30)
    return match*tool.get("success",0.5)*(0.5+0.5*recency)/tool.get("cost",1)
def route(task,k=5):
    tools=load(); ranked=sorted(((score(t,task),t) for t in tools),reverse=True,key=lambda x:x[0])
    return [(round(s,3),t["name"],t["output"],t.get("fallback")) for s,t in ranked[:k] if s>0]
if __name__=="__main__":
    task=" ".join(sys.argv[1:]) or "solve helicopter routing film map"
    for s,name,out,fb in route(task): print(f"{s:.3f}  {name}  -> {out}  fallback={fb}")
