# Part of Odoo. See LICENSE file for full copyright and licensing details.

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
