# NEXUS
Presença que escuta. Só responde a você.

Assistente pessoal gratuito, com identidade própria, para **Windows, Mac, Linux, Android e iOS**.

- Tema principal: orbe roxa séria de partículas. O rosto é só uma opção afastada em Configurações → Temas.
- Sem caixa de escrever e sem perguntas prontas: fale naturalmente.
- Cérebro: qualquer API com a sua chave (mascarada, testável, só neste aparelho) ou Ollama local opcional no computador.
- Pilot seguro: confirma com "sim", Esc para tudo, nunca digita senha/cartão, nunca envia WhatsApp/e-mail sozinho.
- Funções locais novas (0.2.0): hora e data por extenso, calculadora segura, lembretes, temporizador e memória local — sem internet.
- Configurações: Cérebro · Temas · Vozes · Segurança. Atualizar preserva e-mail, memória, chave e temas.

## Baixar e rodar

### Windows / Mac / Linux (computador)
1. Clique em **Code → Download ZIP** nesta página e descompacte.
2. Instale o Python 3.11+ de python.org (no Windows, marque "Add Python to PATH").
3. Na pasta descompactada: `pip install .` e depois `nexus`.
   - Linux: também dá para rodar `./iniciar.sh`.
   - Gerar instalador/app do seu sistema: veja `packaging/` (Windows `.ps1`, Linux e Mac `.sh`, via PyInstaller). Binário pronto ainda não é publicado — o script gera no seu computador.

### Android e iOS (celular) — PWA
O Nexus de celular é um **PWA** (app da web instalável), em `docs/pwa/`:
1. Sirva a pasta `docs/pwa/` em HTTPS (ex.: GitHub Pages: Settings → Pages → branch `main`, pasta `/docs`) ou abra o endereço publicado pelo dono.
2. **Android (Chrome):** menu ⋮ → "Instalar app" / "Adicionar à tela inicial".
3. **iPhone/iPad (Safari):** Compartilhar → "Adicionar à Tela de Início".
4. Abre em tela cheia, funciona offline para hora/data/calculadora/lembretes locais.
- Honesto: ainda não há app nativo nas lojas (Play Store/App Store exigem conta de desenvolvedor e revisão). O PWA é a versão de celular de verdade por enquanto; Pilot no celular não clica em outros apps.

## Testar sem abrir a janela
```bash
python -m nexus --screenshot prova.png
python -m nexus --comando "que horas são"
python -m nexus --comando "quanto é 12 x 8"
```
