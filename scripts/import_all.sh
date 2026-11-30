#!/usr/bin/env bash
# Importa herramientas y agentes de Licit-IQ a watsonx Orchestrate.
# Requisito: `orchestrate env activate <tu_env>` ya ejecutado.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "→ Empaquetando datos sintéticos junto a las tools"
rm -rf tools/_data && cp -r data tools/_data

echo "→ Importando herramientas"
orchestrate tools import -k python -f tools/licitiq_tools.py -p tools -r tools/requirements.txt

if ls knowledge/*.pdf >/dev/null 2>&1; then
  echo "→ Importando base de conocimiento LAASSP"
  orchestrate knowledge-bases import -f knowledge/kb_laassp.yaml
fi

echo "→ Importando agentes (colaboradores primero, orquestador al final)"
for a in vigia analista cumplimiento redactor orquestador; do
  orchestrate agents import -f "agents/licitiq_${a}.yaml"
done

echo "✓ Listo. Abre watsonx Orchestrate → Chat → licitiq_orquestador"
