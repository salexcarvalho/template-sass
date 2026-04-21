#!/bin/bash
# .claude/hooks/post-edit.sh
# Chamado pelo agente após editar um arquivo Python.
# Valida lint do arquivo editado para dar feedback rápido.
#
# Uso: bash .claude/hooks/post-edit.sh <filepath>

FILE="${1:-}"
if [[ -z "$FILE" ]]; then
  exit 0
fi

if [[ "$FILE" == *.py ]]; then
  ruff check "$FILE" --quiet && echo "  ✓ $FILE" || echo "  ✗ lint errors in $FILE"
fi
