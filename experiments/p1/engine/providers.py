"""Two pinned transports. No tools, no redirection, no SDK retries, no raw HTTP logs."""
import json,urllib.request
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def parse(provider,d):
    if provider=='gemini':
        u=d.get('usageMetadata') or {}
        cand=(d.get('candidates') or [{}])[0]
        content=''.join(v.get('text','') for v in (cand.get('content') or {}).get('parts',[]) if not v.get('thought'))
        finish=cand.get('finishReason','BLOCKED')
        version=d.get('modelVersion')
        inp=u.get('promptTokenCount')
        total=u.get('totalTokenCount')
        internal=u.get('thoughtsTokenCount')
        visible=u.get('candidatesTokenCount')
        out=total-inp if None not in (inp,total) else (visible+internal if None not in (visible,internal) else None)
    else:
        u=d.get('usage') or {}
        cand=(d.get('choices') or [{}])[0]
        content=(cand.get('message') or {}).get('content') or ''
        finish=cand.get('finish_reason')
        version=d.get('model')
        inp=u.get('prompt_tokens')
        total=u.get('total_tokens')
        out=u.get('completion_tokens')
        internal=(u.get('completion_tokens_details') or {}).get('reasoning_tokens')
        visible=out-internal if None not in (out,internal) else None
    return dict(content=content.replace('\r\n','\n').replace('\r','\n'),version=version,finish=finish,
                system_fingerprint=d.get('system_fingerprint'),input_tokens=inp,output_incl_reasoning=out,
                reasoning_tokens=internal,visible_tokens=visible,provider_total_tokens=total)

def send(who,model,prompt,key,cfg):
    headers={'Content-Type':'application/json','User-Agent':'Team12-P1/1.0'}
    if who=='gemini':
        url='https://generativelanguage.googleapis.com/v1beta/models/'+model['id']+':generateContent'
        headers['x-goog-api-key']=key
        data=dict(contents=[{'parts':[{'text':prompt}]}],
                  generationConfig=dict(temperature=model['temperature'],maxOutputTokens=cfg['token_cap'],
                                        thinkingConfig={'thinkingLevel':model['reasoning']}))
    elif who=='groq':
        url='https://api.groq.com/openai/v1/chat/completions'
        headers['Authorization']='Bearer '+key
        data=dict(model=model['id'],messages=[dict(role='user',content=prompt)],max_completion_tokens=cfg['token_cap'],
                  temperature=model['temperature'],reasoning_effort=model['reasoning'],include_reasoning=False,stream=False)
    else:raise ValueError('No such provider')
    req=urllib.request.Request(url,json.dumps(data).encode(),headers)
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=cfg['timeout_s']) as r:
        result=parse(who,json.load(r))
    if key in json.dumps(result,ensure_ascii=False):raise ValueError('Unexpected response')
    return result
