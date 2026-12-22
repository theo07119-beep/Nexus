import json,urllib.request,urllib.error
PROVEDORES={
 "gemini":("Gemini","https://generativelanguage.googleapis.com/v1beta/openai","gemini-2.5-flash"),
 "openai":("OpenAI","https://api.openai.com/v1","gpt-4o-mini"),
 "groq":("Groq","https://api.groq.com/openai/v1","llama-3.3-70b-versatile"),
 "openrouter":("OpenRouter","https://openrouter.ai/api/v1","openrouter/free"),
 "ollama":("Ollama local","http://127.0.0.1:11434/v1","llama3.2"),
 "compativel":("Outro compatível","https://api.openai.com/v1",""),
}
def testar(provedor,chave,modelo=""):
    nome,base,padrao=PROVEDORES[provedor]; modelo=modelo or padrao
    if provedor!="ollama" and not chave:return False,"Cole a chave primeiro."
    req=urllib.request.Request(base+"/models",headers={"Authorization":"Bearer "+(chave or "ollama")})
    try:
        with urllib.request.urlopen(req,timeout=12) as r:
            dados=json.loads(r.read()); ids=[m.get("id","") for m in dados.get("data",[])]
        return True,f"{nome} respondeu. Modelo: {modelo or (ids[0] if ids else 'detectado')}"
    except urllib.error.HTTPError as e:
        return False,{401:"Chave recusada.",403:"Sem permissão para essa chave.",404:"Modelo ou endereço não encontrado.",429:"Limite de uso atingido. Tente depois."}.get(e.code,f"O provedor respondeu erro {e.code}.")
    except Exception:
        return False,"Sem conexão ou servidor local desligado."
def perguntar(provedor,chave,modelo,texto):
    nome,base,padrao=PROVEDORES[provedor]; modelo=modelo or padrao
    corpo=json.dumps({"model":modelo,"messages":[{"role":"system","content":"Você é Nexus, assistente pessoal. Responda curto em português."},{"role":"user","content":texto}]}).encode()
    req=urllib.request.Request(base+"/chat/completions",data=corpo,headers={"Content-Type":"application/json","Authorization":"Bearer "+(chave or "ollama")})
    with urllib.request.urlopen(req,timeout=60) as r:dados=json.loads(r.read())
    return dados["choices"][0]["message"]["content"]
