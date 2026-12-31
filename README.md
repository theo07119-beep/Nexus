<div align="center">

<img src="packaging/nexus.png" width="140" alt="Logo do Nexus — orbe roxa de partículas">

# NEXUS

**Presença que escuta. Só responde a você.**

Assistente pessoal **gratuito**, com identidade própria, para **Windows · Mac · Linux** — só computador.

![versão](https://img.shields.io/badge/vers%C3%A3o-1.0.12-7c4dff) ![plataformas](https://img.shields.io/badge/plataformas-3-13111c) ![licença](https://img.shields.io/badge/licen%C3%A7a-Apache%202.0-13111c)

</div>

---

## O que o Nexus faz

| | |
|---|---|
| 🟣 **Presença** | Orbe roxa séria de partículas como tema principal. Rosto só como opção afastada em Configurações → Temas. Sem caixa de escrever, sem perguntas prontas: fale naturalmente. |
| 🧠 **Cérebro seu** | Qualquer API com a **sua** chave (Gemini, OpenAI, Groq, OpenRouter, compatível) ou Ollama local. A chave fica mascarada, testável e **só neste computador**. |
| 🛡️ **Pilot seguro** | Confirma com **"sim"** antes de agir, **Esc** para tudo, nunca digita senha/cartão, nunca envia WhatsApp/e-mail sozinho. |
| ⚡ **Funções locais** | Sem internet: hora/data por extenso, calculadora, porcentagem, desconto, média, conversões (km, kg, °C...), tabuada, primo, fatorial, senha forte, cara ou coroa, dado, sorteio, dias até uma data, Bhaskara, juros, equação do 1º grau, seno/cosseno/tangente, log, IMC, lembretes, temporizador, pomodoro e memória local. Peça **"ajuda"** para ver tudo. O painel **Seu dia** mostra data, hora e o próximo pico (10h/12h/14h/17h30/20h) com contagem. |
| 🪶 **Leve e adaptativo** | Renderiza no tamanho real da janela (sem exigir 4K), anima a poucos FPS em monitor simples, pausa sem foco/minimizado e tem teto de memória. Webcam é opcional, em resolução leve, e sem câmera ele segue sem travar. |
| 🔄 **Atualização** | Verifica a versão nova no GitHub e preserva e-mail, memória, chave e temas. |

## Baixar

### 💻 Windows / Mac / Linux — arquivo único, sem instalar Python
1. Abra a **[Release mais nova](https://github.com/theo07119-beep/Nexus/releases/latest)** e baixe o arquivo do seu sistema nos **Assets**: `Nexus-Windows.zip`, `Nexus-Mac.zip` ou `Nexus-Linux.tar.gz`.
2. Descompacte.
3. Abra o arquivo **Nexus** (Windows: `Nexus.exe`) com dois cliques. Só isso.
   - **Linux, se não abrir:** botão direito no `Nexus` → Propriedades → Permissões → *Permitir executar*. Ou copie e cole no terminal, dentro da pasta:
     ```bash
     chmod +x Nexus && ./Nexus
     ```

### Pelo código (opcional)
1. **[⬇️ Baixar o Nexus (ZIP)](https://github.com/theo07119-beep/Nexus/archive/refs/heads/main.zip)** e descompacte.
2. Instale o Python 3.11+ de [python.org](https://python.org) (no Windows, marque *"Add Python to PATH"*).
3. Abra o instalador da sua plataforma: `instalar-windows.bat`, `./instalar-mac.sh` ou `./instalar-linux.sh` (Linux também roda direto com `./iniciar.sh`).
4. Abra com o comando `nexus`.

## Testar sem abrir a janela
```bash
python -m nexus --comando "ajuda"
python -m nexus --comando "quanto é 12 x 8"
python -m nexus --comando "converte 10 km para milhas"
python -m nexus --screenshot prova.png
```

## Segurança, sem letra miúda
- Sua chave de API nunca sai do seu computador e nunca entra em backup.
- Nada é enviado sem você confirmar. Senha e cartão: o Nexus nunca digita.
- Wake word e Voice ID são opcionais e locais; sem motor de voz instalado, ele avisa — não finge ouvir.

---

<div align="center">Feito para ser leve, bonito e seu. **Nexus 1.0.12**</div>
