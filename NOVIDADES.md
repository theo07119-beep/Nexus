# Novidades do Nexus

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
