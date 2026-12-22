<div align="center">

# NEXUS

**Presença que escuta. Só responde a você.**

Assistente pessoal **gratuito**, com identidade própria, para **Windows · Mac · Linux** — só computador.

![versão](https://img.shields.io/badge/vers%C3%A3o-1.0.0-7c4dff) ![plataformas](https://img.shields.io/badge/plataformas-3-13111c) ![licença](https://img.shields.io/badge/licen%C3%A7a-Apache%202.0-13111c)

</div>

---

## O que o Nexus faz

| | |
|---|---|
| 🟣 **Presença** | Orbe roxa séria de partículas como tema principal. Rosto só como opção afastada em Configurações → Temas. Sem caixa de escrever, sem perguntas prontas: fale naturalmente. |
| 🧠 **Cérebro seu** | Qualquer API com a **sua** chave (Gemini, OpenAI, Groq, OpenRouter, compatível) ou Ollama local. A chave fica mascarada, testável e **só neste computador**. |
| 🛡️ **Pilot seguro** | Confirma com **"sim"** antes de agir, **Esc** para tudo, nunca digita senha/cartão, nunca envia WhatsApp/e-mail sozinho. |
| ⚡ **Funções locais** | Sem internet: hora/data por extenso, calculadora, porcentagem, desconto, média, conversões (km, kg, °C...), tabuada, primo, fatorial, senha forte, cara ou coroa, dado, sorteio, dias até uma data, IMC, lembretes, temporizador, pomodoro e memória local. Peça **"ajuda"** para ver tudo. |
| 🔄 **Atualização** | Verifica a versão nova no GitHub e preserva e-mail, memória, chave e temas. |

## Baixar

> **Download oficial (sem Release por enquanto):** baixe o ZIP abaixo — é o Nexus completo, com um instalador separado para cada sistema: `instalar-windows.bat`, `instalar-mac.sh` e `instalar-linux.sh`.

### 💻 Windows / Mac / Linux
1. **[⬇️ Baixar o Nexus 1.0.0 (ZIP)](https://github.com/theo07119-beep/Nexus/archive/refs/heads/main.zip)** e descompacte.
2. Instale o Python 3.11+ de [python.org](https://python.org) (no Windows, marque *"Add Python to PATH"*).
3. Abra o instalador da sua plataforma:
   - **Windows:** clique duas vezes em `instalar-windows.bat`
   - **Mac:** `./instalar-mac.sh`
   - **Linux:** `./instalar-linux.sh` (ou `./iniciar.sh` para rodar direto sem instalar)
4. Abra com o comando `nexus`.

> **Instalador/app pronto:** o repositório tem automação (GitHub Actions) que gera o app de Windows, Mac e Linux a cada versão marcada — quando houver uma **Release** publicada aqui, baixe o arquivo da sua plataforma nela. Sem release, os scripts em `packaging/` geram o app no seu computador. Nada aqui finge ser binário pronto.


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

<div align="center">Feito para ser leve, bonito e seu. **Nexus 1.0.0**</div>
