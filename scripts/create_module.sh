#!/bin/bash
# ─────────────────────────────────────────────────────────────────
# create_module.sh — Scaffold a new business module
# Usage: bash scripts/create_module.sh <module_name>
# Example: bash scripts/create_module.sh dental
# ─────────────────────────────────────────────────────────────────
set -e

MODULE_NAME="${1:-}"
if [[ -z "$MODULE_NAME" ]]; then
  echo "Usage: $0 <module_name>"
  echo "Example: $0 dental"
  exit 1
fi

MODULE_SLUG=$(echo "$MODULE_NAME" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/_/g')
MODULE_CLASS=$(echo "$MODULE_SLUG" | sed 's/_\(.\)/\U\1/g;s/^\(.\)/\U\1/')

TARGET_DIR="app/modules/$MODULE_SLUG"

if [[ -d "$TARGET_DIR" ]]; then
  echo "Module '$MODULE_SLUG' already exists at $TARGET_DIR"
  exit 1
fi

echo "==> Creating module: $MODULE_SLUG ($MODULE_CLASS)"
mkdir -p "$TARGET_DIR"

# ── Copy and substitute template files ─────────────────────────────
for FILE in app/modules/_template/*.py; do
  FILENAME=$(basename "$FILE")
  sed \
    -e "s/{{MODULE_NAME}}/$MODULE_CLASS/g" \
    -e "s/{{module}}/$MODULE_SLUG/g" \
    "$FILE" > "$TARGET_DIR/$FILENAME"
done

# ── Create __init__.py ────────────────────────────────────────────
cat > "$TARGET_DIR/__init__.py" << EOF
# Module: $MODULE_CLASS
EOF

echo ""
echo "✓ Module '$MODULE_SLUG' created at $TARGET_DIR"
echo ""
echo "Next steps:"
echo "  1. Define your models in $TARGET_DIR/models.py"
echo "  2. Add schemas, repository, service, router and tasks"
echo "  3. Register the router in app/api/v1/router.py:"
echo ""
echo "     from app.modules.$MODULE_SLUG.router import router as ${MODULE_SLUG}_router"
echo "     api_v1_router.include_router(${MODULE_SLUG}_router, prefix=\"/$MODULE_SLUG\", tags=[\"$MODULE_CLASS\"])"
echo ""
echo "  4. Import models in alembic/env.py:"
echo "     import app.modules.$MODULE_SLUG.models  # noqa: F401"
echo ""
echo "  5. Generate migration:"
echo "     make migration MSG=\"add $MODULE_SLUG module\""
