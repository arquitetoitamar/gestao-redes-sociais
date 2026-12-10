#!/bin/zsh
# gera as ilustrações com o Codex, 4 de cada vez
cd "$(dirname $0)/../img"
gera() { codex exec --skip-git-repo-check -s workspace-write - < ../trab/prompt_$1.txt > ../trab/codex_$1.log 2>&1; echo "$1 $?" ; }
for k in capa dica1 dica2 dica3; do gera $k & done; wait
for k in dica4 dica5 fecho; do gera $k & done; wait
ls -la
