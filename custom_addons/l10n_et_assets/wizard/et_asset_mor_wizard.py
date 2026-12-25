# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
import csv
import io

from odoo import fields, models


class EtAssetMorWizard(models.TransientModel):
    _name = 'et.asset.mor.wizard'
    _description = 'MOR Tax Depreciation Schedule CSV Export Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    ethiopian_fiscal_year = fields.Char(
        string='Ethiopian Fiscal Year (EFY)',
        required=True,
        default='EFY 2019',
    )
    csv_file = fields.Binary(string='CSV Export', readonly=True)
    csv_filename = fields.Char(string='Filename', readonly=True)

    def action_export_csv(self):
        self.ensure_one()
        assets = self.env['et.asset'].search([
            ('company_id', '=', self.company_id.id),
            ('state', 'in', ('running', 'disposed')),
        ], order='code asc, id asc')

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'Asset Tag',
            'Asset Name',
            'Category',
            'Method',
            'Rate (%)',
            'Acquisition Date',
            'Original Cost',
            'Business Use (%)',
            'Accumulated Depreciation',
            'Net Book Value',
            'Status',
        ])
        for asset in assets:
            writer.writerow([
                asset.code or '',
                asset.name or '',
                asset.category_id.name or '',
                asset.category_id.depreciation_method or '',
                f'{asset.category_id.annual_rate:.2f}',
                str(asset.acquisition_date or ''),
                f'{asset.acquisition_cost:.2f}',
                f'{asset.business_use_pct:.2f}',
                f'{asset.accumulated_depreciation:.2f}',
                f'{asset.book_value:.2f}',
                asset.state,
            ])

        safe_efy = (self.ethiopian_fiscal_year or 'EFY').replace(' ', '_')
        self.write({
            'csv_file': base64.b64encode(output.getvalue().encode('utf-8')),
            'csv_filename': f'mor_asset_depreciation_{safe_efy}.csv',
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
