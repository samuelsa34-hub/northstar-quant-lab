"""Conservative call/output token reservation, actual usage telemetry.
Not an exact monetary cap; input token estimates are not provider tokenization.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Limits:
    calls:int=8
    output_tokens:int=8192
    per_call:int=1024
    timeout:float=30.
    parallel:int=3
    max_prompt_bytes:int=24000
    def __post_init__(self):
        if not all(type(v) is int and v>0 for v in (self.calls,self.output_tokens,self.per_call,self.parallel,self.max_prompt_bytes)) or not 0<self.timeout<=300: raise ValueError("limits")

class Budget:
    def __init__(self,limits):
        self.limits=limits;self.calls=0;self.reserved=0;self.input=0;self.output=0
    def reserve(self,prompt):
        n=self.limits.per_call
        if len(prompt.encode())>self.limits.max_prompt_bytes or self.calls>=self.limits.calls or self.reserved+n>self.limits.output_tokens: return False
        self.calls+=1;self.reserved+=n
        return True
    def record(self,reply):
        if type(reply.input_tokens) is not int or type(reply.output_tokens) is not int or min(reply.input_tokens,reply.output_tokens)<0: raise ValueError("usage")
        self.input+=reply.input_tokens;self.output+=reply.output_tokens
        if reply.output_tokens>self.limits.per_call: raise ValueError("provider exceeded reserved output")
    def snapshot(self):
        return {"calls":self.calls,"reserved_output_tokens":self.reserved,"reported_input_tokens":self.input,"reported_output_tokens":self.output}
