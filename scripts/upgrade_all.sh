#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"

PYTHON_BIN="$BASE_DIR/odoo-venv/bin/python3"
ODOO_BIN="$BASE_DIR/odoo/odoo-bin"
CONFIG_FILE="$BASE_DIR/odoo.conf"
TARGET_DB="${1:-test}"

MODULES="l10n_et_tax,l10n_et_vouchers,l10n_et_calendar,l10n_et_reports,l10n_et_hr_payroll,l10n_et_inventory,l10n_et_purchase_tender,l10n_et_fleet,l10n_et_assets,l10n_et_project_ipc"

echo "Upgrading/installing all 8 Ethiopian ERP modules on DB '$TARGET_DB'..."
"$PYTHON_BIN" "$ODOO_BIN" -c "$CONFIG_FILE" -d "$TARGET_DB" \
  --no-http --stop-after-init \
  -u "$MODULES"
