"""Explicit provider routing. No tools, no broker credentials, no automatic retries."""
from dataclasses import dataclass
import asyncio,json,os
from .contracts import canonical

@dataclass(frozen=True)
class Reply:
    text:str
    input_tokens:int
    output_tokens:int

class MockProvider:
    name="mock"
    model="deterministic-offline"
    async def review(self,system,user,max_tokens,timeout):
        return Reply(canonical({"verdict":"abstain","rationale":"Offline mock; no independent model evidence.","evidence":[],"checks":["run independent validation"]}),0,0)

class OpenAIProvider:
    name="openai"
    def __init__(self,model,client=None):
        if not model: raise ValueError("model")
        self.model=model
        if client is None:
            from openai import AsyncOpenAI
            client=AsyncOpenAI(max_retries=0)
        self.client=client
    async def review(self,system,user,max_tokens,timeout):
        r=await self.client.responses.create(model=self.model,instructions=system,input=user,max_output_tokens=max_tokens,store=False,timeout=timeout)
        u=r.usage
        return Reply(r.output_text,int(u.input_tokens),int(u.output_tokens))

class AnthropicProvider:
    name="anthropic"
    def __init__(self,model,client=None):
        if not model: raise ValueError("model")
        self.model=model
        if client is None:
            from anthropic import AsyncAnthropic
            client=AsyncAnthropic(max_retries=0)
        self.client=client
    async def review(self,system,user,max_tokens,timeout):
        r=await self.client.messages.create(model=self.model,system=system,messages=[{"role":"user","content":user}],max_tokens=max_tokens,timeout=timeout)
        return Reply("".join(b.text for b in r.content if b.type=="text"),int(r.usage.input_tokens),int(r.usage.output_tokens))

def provider_from_name(name,model=None):
    if name=="mock": return MockProvider()
    if name=="openai": return OpenAIProvider(model or os.environ.get("NORTHSTAR_OPENAI_MODEL"))
    if name=="anthropic": return AnthropicProvider(model or os.environ.get("NORTHSTAR_ANTHROPIC_MODEL"))
    raise ValueError("unknown provider")
