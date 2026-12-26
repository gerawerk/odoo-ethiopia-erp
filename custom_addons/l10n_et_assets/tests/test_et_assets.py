# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
from datetime import date

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestEtAssets(TransactionCase):
    def test_statutory_building_and_computer_depreciation(self):
        # Buildings must use Straight-Line (5%)
        with self.assertRaises(ValidationError):
            self.env['et.asset.category'].create({
                'name': 'Invalid Building DV',
                'code': 'BAD-BLDG',
                'depreciation_method': 'diminishing',
                'annual_rate': 5.0,
                'is_building': True,
            })

        bldg_cat = self.env.ref('l10n_et_assets.et_asset_cat_buildings')
        bldg = self.env['et.asset'].create({
            'name': 'Bole Office Building',
            'category_id': bldg_cat.id,
            'acquisition_date': date(2026, 7, 8),
            'acquisition_cost': 1000000.0,
            'business_use_pct': 80.0,  # 800,000 eligible base
            'schedule_years': 2,
        })
        self.assertAlmostEqual(bldg.depreciable_base, 800000.0)
        bldg.action_validate()
        self.assertEqual(bldg.state, 'running')
        self.assertTrue(bldg.code.startswith('AST/'))
        # 5% of 800,000 = 40,000 per year
        self.assertEqual(len(bldg.depreciation_line_ids), 2)
        self.assertAlmostEqual(bldg.depreciation_line_ids[0].amount, 40000.0)
        self.assertAlmostEqual(bldg.depreciation_line_ids[1].amount, 40000.0)

        # Computers: 25% Diminishing Value
        comp_cat = self.env.ref('l10n_et_assets.et_asset_cat_computers')
        laptop = self.env['et.asset'].create({
            'name': 'Developer Workstation',
            'category_id': comp_cat.id,
            'acquisition_date': date(2026, 7, 8),
            'acquisition_cost': 100000.0,
            'schedule_years': 2,
        })
        laptop.action_validate()
        self.assertAlmostEqual(laptop.depreciation_line_ids[0].amount, 25000.0)  # 25% of 100,000
        self.assertAlmostEqual(laptop.depreciation_line_ids[1].amount, 18750.0)  # 25% of 75,000

    def test_asset_disposal_gain_and_loss(self):
        comp_cat = self.env.ref('l10n_et_assets.et_asset_cat_computers')
        server = self.env['et.asset'].create({
            'name': 'Rack Server',
            'category_id': comp_cat.id,
            'acquisition_date': date(2026, 7, 8),
            'acquisition_cost': 200000.0,
            'schedule_years': 2,
        })
        server.action_validate()
        server.disposal_proceeds = 220000.0
        server.action_dispose()
        self.assertEqual(server.state, 'disposed')
        self.assertAlmostEqual(server.disposal_gain_loss, 20000.0)
        self.assertFalse(server.depreciation_line_ids.filtered(lambda l: l.state == 'draft'))

    def test_diminishing_value_asset_pool_calculation(self):
        bldg_cat = self.env.ref('l10n_et_assets.et_asset_cat_buildings')
        with self.assertRaises(ValidationError):
            self.env['et.asset.pool'].create({
                'name': 'Invalid Building Pool',
                'category_id': bldg_cat.id,
            })

        comp_cat = self.env.ref('l10n_et_assets.et_asset_cat_computers')
        pool = self.env['et.asset.pool'].create({
            'name': 'Computers Pool 2019',
            'fiscal_year': 'EFY 2019',
            'category_id': comp_cat.id,
            'opening_balance': 100000.0,
        })
        self.env['et.asset'].create({
            'name': 'New Laptop Batch',
            'category_id': comp_cat.id,
            'pool_id': pool.id,
            'acquisition_cost': 60000.0,
        })
        pool.action_refresh_from_assets()
        # Base = 100,000 + 60,000 = 160,000; 25% dep = 40,000; closing = 120,000
        self.assertAlmostEqual(pool.depreciable_pool_base, 160000.0)
        self.assertAlmostEqual(pool.depreciation_amount, 40000.0)
        self.assertAlmostEqual(pool.closing_balance, 120000.0)
        pool.action_close_pool()
        self.assertEqual(pool.state, 'closed')

    def test_post_depreciation_creates_balanced_journal_entry(self):
        company = self.env.company
        journal = self.env['account.journal'].search([
            ('company_id', '=', company.id),
            ('type', '=', 'general'),
        ], limit=1)
        exp_acc = self.env['account.account'].create({
            'name': 'Asset Depreciation Expense Test',
            'code': '6500ET',
            'account_type': 'expense',
        })
        dep_acc = self.env['account.account'].create({
            'name': 'Accumulated Depreciation Test',
            'code': '1590ET',
            'account_type': 'asset_fixed',
        })
        company.et_asset_journal_id = journal
        comp_cat = self.env.ref('l10n_et_assets.et_asset_cat_computers')
        comp_cat.write({
            'expense_account_id': exp_acc.id,
            'depreciation_account_id': dep_acc.id,
        })

        asset = self.env['et.asset'].create({
            'name': 'Accounting Server',
            'category_id': comp_cat.id,
            'acquisition_date': date(2026, 7, 8),
            'acquisition_cost': 100000.0,
            'schedule_years': 2,
        })
        asset.action_validate()
        asset.action_post_next_depreciation()

        first_line = asset.depreciation_line_ids[0]
        self.assertEqual(first_line.state, 'posted')
        self.assertTrue(first_line.move_id)
        self.assertEqual(first_line.move_id.state, 'posted')
        self.assertAlmostEqual(asset.accumulated_depreciation, 25000.0)
        self.assertAlmostEqual(asset.book_value, 75000.0)

        asset_pdf = asset.action_print_asset()
        self.assertEqual(asset_pdf['report_name'], 'l10n_et_assets.report_et_asset_template')

        comp_pool = self.env['et.asset.pool'].create({
            'name': 'Pool PDF Test',
            'category_id': comp_cat.id,
        })
        pool_pdf = comp_pool.action_print_pool()
        self.assertEqual(pool_pdf['report_name'], 'l10n_et_assets.report_et_asset_pool_template')

    def test_mor_tax_depreciation_schedule_csv(self):
        comp_cat = self.env.ref('l10n_et_assets.et_asset_cat_computers')
        laptop = self.env['et.asset'].create({
            'name': 'CSV Export Laptop',
            'category_id': comp_cat.id,
            'acquisition_date': date(2026, 7, 8),
            'acquisition_cost': 80000.0,
            'schedule_years': 2,
        })
        laptop.action_validate()

        wiz = self.env['et.asset.mor.wizard'].create({
            'ethiopian_fiscal_year': 'EFY 2019',
        })
        wiz.action_export_csv()
        csv_text = base64.b64decode(wiz.csv_file).decode('utf-8')
        self.assertIn('CSV Export Laptop', csv_text)
        self.assertIn('80000.00', csv_text)

    def test_asset_edge_case_validations(self):
        comp_cat = self.env.ref('l10n_et_assets.et_asset_cat_computers')
        with self.assertRaises(ValidationError):
            self.env['et.asset'].create({
                'name': 'Excess Salvage Asset',
                'category_id': comp_cat.id,
                'acquisition_cost': 10000.0,
                'salvage_value': 12000.0,
            })
        with self.assertRaises(ValidationError):
            self.env['et.asset'].create({
                'name': 'Invalid Business Pct Asset',
                'category_id': comp_cat.id,
                'acquisition_cost': 10000.0,
                'business_use_pct': 150.0,
            })
