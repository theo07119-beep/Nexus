# Nexus em cada plataforma (honesto)
| Plataforma | Como roda hoje | Binário publicado? |
|---|---|---|
| Windows | `pip install .` + `nexus`, ou gerar .exe com `build-windows.ps1` | Não ainda |
| Mac | `pip install .` + `nexus`, ou gerar .app com `build-mac.sh` | Não ainda |
| Linux | `./iniciar.sh` ou `pip install .`, ou gerar com `build-linux.sh` | Não ainda |
| Android | PWA instalável em `docs/pwa/` (Chrome → Instalar app) | Sem Play Store por enquanto |
| iOS | PWA instalável em `docs/pwa/` (Safari → Adicionar à Tela de Início) | Sem App Store por enquanto |
Nada aqui finge ser instalador pronto: os scripts geram no computador de quem baixa.

## Automação de instaladores (GitHub Actions)
O arquivo `packaging/instaladores-automacao.yml` gera o app de Windows, Mac e Linux
automaticamente. Para ativar: no GitHub, aba **Actions** → **New workflow** →
**set up a workflow yourself** → cole o conteúdo desse arquivo → **Commit**.
Depois, cada versão marcada com tag `v1.0.0` (Releases → Draft a new release)
publica os instaladores das 3 plataformas na Release.
