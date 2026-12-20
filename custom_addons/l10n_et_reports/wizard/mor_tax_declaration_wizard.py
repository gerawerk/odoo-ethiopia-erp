# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
import csv
import io

from odoo import fields, models


class MorTaxDeclarationWizard(models.TransientModel):
    _name = 'l10n_et.mor.tax.declaration.wizard'
    _description = 'Monthly MOR VAT & WHT Tax Declaration Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    report_type = fields.Selection(
        [
            ('vat', 'Monthly VAT Return (Output vs. Input VAT)'),
            ('wht', 'Monthly WHT Remittance Schedule'),
        ],
        string='Declaration Type',
        required=True,
        default='vat',
    )
    date_from = fields.Date(string='Start Date (GC)', required=True)
    date_to = fields.Date(string='End Date (GC)', required=True)
    ethiopian_period = fields.Char(
        string='Ethiopian Period (EC)',
        help='Ethiopian Month & Year label for the declaration header (e.g. Hidar 2019 EC).',
    )
    csv_file = fields.Binary(string='CSV Export', readonly=True)
    csv_filename = fields.Char(string='Filename', readonly=True)

    def _get_moves(self):
        self.ensure_one()
        move_types = (
            ('out_invoice', 'out_refund', 'in_invoice', 'in_refund')
            if self.report_type == 'vat'
            else ('in_invoice', 'in_refund')
        )
        return self.env['account.move'].search(
            [
                ('company_id', '=', self.company_id.id),
                ('state', '=', 'posted'),
                ('move_type', 'in', move_types),
                ('invoice_date', '>=', self.date_from),
                ('invoice_date', '<=', self.date_to),
            ],
            order='invoice_date asc, id asc',
        )

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref(
            'l10n_et_reports.action_report_mor_tax_declaration'
        ).report_action(self)

    def _get_mor_summary(self, moves=None):
        self.ensure_one()
        records = moves if moves is not None else self._get_moves()
        output_vat = sum(
            m.amount_tax if m.move_type == 'out_invoice' else -m.amount_tax
            for m in records
            if m.move_type in ('out_invoice', 'out_refund')
        )
        input_vat = sum(
            m.amount_tax if m.move_type == 'in_invoice' else -m.amount_tax
            for m in records
            if m.move_type in ('in_invoice', 'in_refund')
        )
        return {
            'output_vat': round(output_vat, 2),
            'input_vat': round(input_vat, 2),
            'net_vat_payable': round(output_vat - input_vat, 2),
            'total_untaxed': round(sum(records.mapped('amount_untaxed')), 2),
            'total_tax': round(sum(records.mapped('amount_tax')), 2),
            'total_amount': round(sum(records.mapped('amount_total')), 2),
        }

    def action_export_csv(self):
        self.ensure_one()
        moves = self._get_moves()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'Reference',
            'Date (GC)',
            'Partner',
            'TIN',
            'Move Type',
            'Untaxed Amount',
            'Tax Amount',
            'Total',
        ])
        for move in moves:
            writer.writerow([
                move.name or '',
                str(move.invoice_date or ''),
                move.partner_id.name or '',
                move.partner_id.vat or '',
                move.move_type,
                f'{move.amount_untaxed:.2f}',
                f'{move.amount_tax:.2f}',
                f'{move.amount_total:.2f}',
            ])

        filename = f'mor_{self.report_type}_{self.date_from}_{self.date_to}.csv'
        self.write({
            'csv_file': base64.b64encode(output.getvalue().encode('utf-8')),
            'csv_filename': filename,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
