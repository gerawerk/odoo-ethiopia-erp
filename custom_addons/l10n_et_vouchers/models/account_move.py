# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class AccountMove(models.Model):
    _inherit = 'account.move'

    et_voucher_line_ids = fields.One2many(
        'et.voucher.line',
        'invoice_id',
        string='Ethiopian Voucher Lines',
    )
    et_voucher_count = fields.Integer(
        string='Vouchers',
        compute='_compute_et_voucher_count',
    )

    @api.depends('et_voucher_line_ids.voucher_id')
    def _compute_et_voucher_count(self):
        for move in self:
            move.et_voucher_count = len(move.et_voucher_line_ids.mapped('voucher_id'))

    def action_create_et_voucher(self):
        """Open a pre-filled Ethiopian Financial Voucher (BPV for Bills, CRV for Invoices)."""
        self.ensure_one()
        is_vendor_bill = self.move_type in ('in_invoice', 'in_refund')
        voucher_type = 'bpv' if is_vendor_bill else 'crv'

        target_aml = self.line_ids.filtered(
            lambda aml: aml.account_id.account_type in ('asset_receivable', 'liability_payable')
            and not aml.reconciled
        )[:1]
        if target_aml:
            account_id = target_aml.account_id.id
        elif is_vendor_bill:
            account_id = self.partner_id.property_account_payable_id.id
        else:
            account_id = self.partner_id.property_account_receivable_id.id

        return {
            'name': _('Create Ethiopian Financial Voucher'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.voucher',
            'view_mode': 'form',
            'context': {
                'default_voucher_type': voucher_type,
                'default_partner_id': self.partner_id.id,
                'default_narration': _("Settlement for %s") % self.name,
                'default_line_ids': [(0, 0, {
                    'invoice_id': self.id,
                    'account_id': account_id,
                    'partner_id': self.partner_id.id,
                    'name': _("Settlement of %s") % self.name,
                    'amount': abs(self.amount_residual),
                })],
            },
            'target': 'current',
        }

    def action_view_et_vouchers(self):
        """Smart button action to view linked Ethiopian Financial Vouchers."""
        self.ensure_one()
        vouchers = self.et_voucher_line_ids.mapped('voucher_id')
        action = {
            'name': _('Ethiopian Vouchers'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.voucher',
            'view_mode': 'list,form',
            'domain': [('id', 'in', vouchers.ids)],
        }
        if len(vouchers) == 1:
            action['view_mode'] = 'form'
            action['res_id'] = vouchers.id
        return action
