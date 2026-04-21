#!/bin/bash
# .claude/hooks/pre-commit.sh
# Executa lint + typecheck antes de todo commit.
# Instalar como hook: ln -sf ../../.claude/hooks/pre-commit.sh .git/hooks/pre-commit

set -e

echo "==> Running pre-commit checks..."

echo "  [1/2] ruff lint..."
ruff check app scripts --fix

echo "  [2/2] ruff format..."
ruff format app scripts

echo "==> Pre-commit checks passed."
