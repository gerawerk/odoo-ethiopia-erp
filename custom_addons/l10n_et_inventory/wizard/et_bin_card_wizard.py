# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
import csv
import io

from odoo import fields, models


class EtBinCardWizard(models.TransientModel):
    _name = 'et.bin.card.wizard'
    _description = 'Ethiopian Store Bin Card Ledger Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    product_id = fields.Many2one('product.product', string='Item / Product', required=True)
    bin_location = fields.Char(string='Bin / Shelf Card No.')
    date_from = fields.Date(string='Start Date (GC)', required=True)
    date_to = fields.Date(string='End Date (GC)', required=True)
    csv_file = fields.Binary(string='CSV Export', readonly=True)
    csv_filename = fields.Char(string='Filename', readonly=True)

    def _get_ledger_entries(self):
        self.ensure_one()
        domain = [
            ('company_id', '=', self.company_id.id),
            ('product_id', '=', self.product_id.id),
            ('document_id.state', '=', 'done'),
            ('document_id.date', '>=', self.date_from),
            ('document_id.date', '<=', self.date_to),
        ]
        if self.bin_location:
            domain.append(('bin_location', '=', self.bin_location))

        lines = self.env['et.store.document.line'].search(domain)
        lines = lines.sorted(key=lambda l: (l.document_id.date, l.document_id.id, l.id))

        balance = 0.0
        entries = []
        for line in lines:
            doc = line.document_id
            qty_in = line.quantity if doc.doc_type in ('grn', 'srv') else 0.0
            qty_out = line.quantity if doc.doc_type == 'siv' else 0.0
            balance = round(balance + qty_in - qty_out, 2)
            entries.append({
                'date': str(doc.date),
                'ethiopian_date': doc.ethiopian_date or '',
                'doc_no': doc.name,
                'doc_type': doc.doc_type.upper(),
                'bin_location': line.bin_location or '',
                'qty_in': qty_in,
                'qty_out': qty_out,
                'balance': balance,
            })
        return entries

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref('l10n_et_inventory.action_report_et_bin_card').report_action(self)

    def action_export_csv(self):
        self.ensure_one()
        entries = self._get_ledger_entries()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'Date (GC)',
            'Date (EC)',
            'Document No.',
            'Type',
            'Bin Card',
            'Received (GRN/SRV)',
            'Issued (SIV)',
            'Balance',
        ])
        for entry in entries:
            writer.writerow([
                entry['date'],
                entry['ethiopian_date'],
                entry['doc_no'],
                entry['doc_type'],
                entry['bin_location'],
                f"{entry['qty_in']:.2f}",
                f"{entry['qty_out']:.2f}",
                f"{entry['balance']:.2f}",
            ])

        filename = f'bin_card_{self.product_id.id}_{self.date_from}_{self.date_to}.csv'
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
