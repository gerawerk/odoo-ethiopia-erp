# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
from datetime import date

from odoo.tests.common import TransactionCase


class TestMorTaxDeclarationWizard(TransactionCase):
    def test_mor_wizard_csv_export_and_report_action(self):
        wizard = self.env['l10n_et.mor.tax.declaration.wizard'].create({
            'report_type': 'vat',
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
            'ethiopian_period': 'Hidar 2019 EC',
        })
        result = wizard.action_export_csv()
        self.assertEqual(result['res_model'], 'l10n_et.mor.tax.declaration.wizard')
        self.assertTrue(wizard.csv_file)
        decoded = base64.b64decode(wizard.csv_file).decode('utf-8')
        self.assertIn('Reference,Date (GC),Partner,TIN,Move Type', decoded)

        pdf_action = wizard.action_print_pdf()
        self.assertEqual(
            pdf_action['report_name'],
            'l10n_et_reports.report_mor_tax_declaration',
        )

        summary = wizard._get_mor_summary()
        self.assertIn('output_vat', summary)
        self.assertIn('input_vat', summary)
        self.assertIn('net_vat_payable', summary)
        self.assertAlmostEqual(
            summary['net_vat_payable'],
            round(summary['output_vat'] - summary['input_vat'], 2),
        )
