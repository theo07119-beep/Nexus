# Nexus em cada plataforma (honesto)
| Plataforma | Como roda hoje | Binário publicado? |
|---|---|---|
| Windows | `instalar-windows.bat`, ou gerar .exe com `build-windows.ps1` | ZIP oficial no README |
| Mac | `instalar-mac.sh`, ou gerar .app com `build-mac.sh` | ZIP oficial no README |
| Linux | `instalar-linux.sh` ou `./iniciar.sh`, ou gerar com `build-linux.sh` | ZIP oficial no README |
Nada aqui finge ser instalador pronto: os scripts geram no computador de quem baixa.

## Automação de instaladores (GitHub Actions)
O arquivo `packaging/instaladores-automacao.yml` gera o app de Windows, Mac e Linux
automaticamente. Para ativar: no GitHub, aba **Actions** → **New workflow** →
**set up a workflow yourself** → cole o conteúdo desse arquivo → **Commit**.
Depois, cada versão marcada com tag `v1.0.0` (Releases → Draft a new release)
publica os instaladores das 3 plataformas na Release.
