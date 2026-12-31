# Novidades do Nexus

## 1.0.12 — publicada em 2026-12-31

- Matemática da escola sem internet, parte nova: equação do primeiro grau ("resolve 2x + 4 = 10" = x 3), trigonometria em graus ("seno de 30 graus", "cosseno de 60 graus", "tangente de 45 graus") e logaritmo ("log de 100" e "log de 8 na base 2"). Peça "ajuda" para ver a lista completa.
- Visual aprovado mantido: orbe roxa séria como tema principal e rosto só como opção afastada em Configurações → Temas.

## 1.0.11 — publicada em 2026-12-30

- Correção da orbe vazia: a tela de entrada nunca mais trava (qualquer erro vai direto pra interface), partículas mais fortes que não somem ao reduzir pra janela e redução de imagem de qualidade.
- Logo original do Nexus (orbe roxa) na interface, no ícone e no README.
- Leve e adaptativo: render no tamanho real da janela sem exigir 4K, poucos FPS em PC/monitor simples, pausa a animação sem foco ou minimizado, teto de memória nos caches.
- Webcam opcional e leve (320x240, só quando pedir); sem câmera, avisa e segue sem travar.
- Varredura de bugs: teste do atualizador corrigido e todas as telas/temas/comandos conferidos.

## 1.0.10 — publicada em 2026-12-30

- 2026-12-29: geometria da escola sem internet — "hipotenusa catetos 3 e 4", "cateto hipotenusa 5 e cateto 3", volume do cubo/caixa/cilindro/esfera e "regra de três: 2 está para 10 assim como 5 está para quanto".
- 2026-12-30: mais matemática da escola sem internet — "Bhaskara a 1 b -5 c 6", "juros simples de 1000 a 2% por mês por 3 meses", "juros compostos de 1000 a 10% por mês por 2 meses" e "velocidade média de 120 km em 2 horas".

## 1.0.9 — publicada em 2026-12-28

- Correção completa do julgamento do Theo na 1.0.8 ("tá horrível, tudo travado, sem tela de entrada, interface feia e cortada, config feia, bolinha feia, rosto feio, sem ícone, não responde fechado, não troca a voz; deixa igual à foto"): cada tela agora é uma imagem pré-renderizada em cache igual à foto aprovada (bolinha roxa densa principal, rosto dourado afastado alternativo), sem redesenhar milhares de itens — destravado. Tela de entrada cinematográfica com partículas se formando e anel de carregamento. Janela sempre cabe na tela. Configurações desenhadas no mesmo nível (Cérebro · Temas · Vozes · Segurança · Atualizar). Ícone de verdade no menu e na janela. Fica acordado em segundo plano (inicia com o PC, atalho Ctrl+Alt+N, fechar a janela não mata). Voz trocável com 4 amostras locais grátis (Faber, Cadu, Faber Leve, Cadu Calmo). Atualização pelo próprio app, preservando dados/voz/tema.

- 2026-12-26: comandos locais novos sem internet — "raiz quadrada de 144", "2 elevado a 10", "9 ao quadrado", "5 ao cubo" e conversão de tempo ("converte 2 horas para minutos").
- 2026-12-27: calendário falado sem internet — "que dia da semana é 31/12/2026?", "daqui a 5 dias", "há 2 semanas atrás" e "quantos dias tem fevereiro de 2028?".
- 2026-12-28: matemática da escola sem internet — "MMC de 4 e 6", "MDC de 12 e 18" e até três ou mais números de uma vez. Reforço no mesmo dia: "simplifica 12/18", "divisores de 12", área (quadrado, retângulo, triângulo, círculo) e perímetro falados, sem internet.

## 1.0.8 — 2026-12-24

- Correção da tela morta feia ("Nexus aberto — clique para configurações"): a interface aprovada agora é desenhada nativa, sem depender de imagem/Pillow, e abre bonita direto na primeira vez — bolinha roxa de partículas como tema principal, painéis 01-06, botão ⚙ CONFIGURAÇÕES visível e rosto dourado afastado em Configurações → Temas. Sem cérebro configurado, abre mesmo assim com aviso dentro da própria tela.
- Instalador Linux de dois cliques dentro do pacote (Instalar-Nexus): instala, cria ícone no menu de aplicativos e abre sozinho, sem colar comando.

## 1.0.7 — 2026-12-24

- Painel "Seu dia" sem dado fixo: o lugar do antigo "Loja · 42 vídeos no ar" agora mostra a próxima data especial de verdade (Natal, Ano Novo ou aniversário) com quantos dias faltam, e uma barra dourada mostra o caminho até o próximo pico. Perguntar "quantos dias faltam para o Natal?" também responde na hora, sem internet. Visual aprovado mantido.

## 1.0.6 — 2026-12-23

- Painel "Seu dia" vivo: mostra a data por extenso, a hora atual e o próximo pico real (10h/12h/14h/17h30/20h) com quanto falta — antes era fixo em 14:00/17:30 e a data nem aparecia. Visual igual ao aprovado, só os dados ficaram de verdade.

## 1.0.5 — 2026-12-22

- Interface refeita igual à foto aprovada (mockup v8): presença de partículas séria em grafite e dourado, painéis 01–06 de vidro fumê e log inferior. A presença vai embutida no app, então abre leve e na hora no Linux, sem tela preta nem modo seguro feio.

## 1.0.4 — 2026-12-22

- Interface completa desenhada de forma nativa e leve (sem gerar imagem pesada): orbe de partículas animada e painéis aparecem na hora no Linux, sem ficar preso no modo seguro.

## 1.0.3 — 2026-12-22
- Correção da tela preta no Linux: conteúdo visível na hora, cena em segundo plano com cache e modo seguro se a imagem falhar.

## 1.0.2 — 2026-12-22
- Correção: o app baixado não abria (o executável quebrava na importação e fechava sem mostrar nada). Agora é um arquivo único `Nexus` pra abrir com dois cliques, testado abrindo antes de publicar.

## 1.0.1 — 2026-12-22
- Nexus só para computador: Windows, Mac e Linux.
- Instaladores separados: `instalar-windows.bat`, `instalar-mac.sh`, `instalar-linux.sh`. Download oficial pelo ZIP no README.

## 0.2.0 — 2026-12-22
- Repositório novo e limpo, só Nexus.
- Windows, Mac e Linux no computador.
- Funções locais novas: hora/data por extenso, calculadora segura, lembretes, temporizador e memória local.
- Design igual ao da 0.1.3 (não mexido).

## 0.1.3 — 2026-12-22
- Painel "Seu dia" de verdade: a saudação agora segue o horário real (bom dia, boa tarde ou boa noite) em vez de ficar fixa.
- Data por extenso em português no topo da tela (ex.: terça-feira, 22 de dezembro).
- Relógio atualiza a cada 10 segundos, sem ficar um minuto atrasado.

## 0.1.2 — 2026-12-21
- Lançamento: orbe roxa séria como tema principal, rosto afastado opcional, Pilot só com "sim", cérebro com a sua chave de API.

## 1.0.0 — 2026-12-22
- Primeira versão tunada: caixa de ferramentas local completa (porcentagem, desconto, média, conversões, tabuada, primo, fatorial, senha forte, moeda, dado, sorteio, dias até data, IMC, pomodoro, ajuda).
- Instaladores: scripts de instalação Windows/Mac/Linux + automação GitHub Actions que gera o app das 3 plataformas a cada tag de versão (Release).
- Atualização de verdade: verifica a última Release no GitHub.
- README novo. Design da tela principal mantido (base aprovada, sem mudança drástica).
