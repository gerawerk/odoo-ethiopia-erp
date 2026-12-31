#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"

PYTHON_BIN="$BASE_DIR/odoo-venv/bin/python3"
ODOO_BIN="$BASE_DIR/odoo/odoo-bin"
CONFIG_FILE="$BASE_DIR/odoo.conf"
TEST_DB="${1:-et_erp_test}"

MODULES="l10n_et_tax,l10n_et_vouchers,l10n_et_calendar,l10n_et_reports,l10n_et_hr_payroll,l10n_et_inventory,l10n_et_purchase_tender,l10n_et_fleet,l10n_et_assets,l10n_et_project_ipc"

echo "Running Odoo TransactionCase tests on DB '$TEST_DB' for: $MODULES"
"$PYTHON_BIN" "$ODOO_BIN" -c "$CONFIG_FILE" -d "$TEST_DB" \
  --no-http --stop-after-init --test-enable \
  -i "$MODULES" \
  --test-tags "/l10n_et_tax,/l10n_et_vouchers,/l10n_et_calendar,/l10n_et_reports,/l10n_et_hr_payroll,/l10n_et_inventory,/l10n_et_purchase_tender,/l10n_et_fleet,/l10n_et_assets,/l10n_et_project_ipc"
