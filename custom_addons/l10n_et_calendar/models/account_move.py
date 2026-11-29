# -*- coding: utf-8 -*-
from odoo import models, fields, api
from ..tools import ethiopian_date


class AccountMove(models.Model):
    _inherit = 'account.move'

    et_date_display = fields.Char(
        string='Ethiopian Date (የኢትዮጵያ ቀን)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
        help="Official Ethiopian Ge'ez Calendar date corresponding to the document date."
    )
    et_year = fields.Integer(
        string='Ethiopian Year (ዓመት)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
        index=True,
    )
    et_month = fields.Integer(
        string='Ethiopian Month (ወር)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
    )
    et_day = fields.Integer(
        string='Ethiopian Day (ቀን)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
    )
    et_fiscal_year = fields.Char(
        string='Ethiopian Fiscal Year (የበጀት ዓመት)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
        index=True,
        help="Statutory Ethiopian Fiscal Year (Hamle 1 – Sene 30)."
    )
    et_fiscal_quarter = fields.Selection(
        selection=[
            ('Q1', 'Q1 (Hamle - Meskerem)'),
            ('Q2', 'Q2 (Tikimt - Tahsas)'),
            ('Q3', 'Q3 (Tir - Megabit)'),
            ('Q4', 'Q4 (Miyazya - Sene)'),
        ],
        string='Ethiopian Quarter (ሩብ ዓመት)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
        index=True,
    )

    @api.depends('invoice_date', 'date')
    def _compute_ethiopian_date(self):
        for move in self:
            target_date = move.invoice_date or move.date
            if not target_date:
                move.et_date_display = False
                move.et_year = 0
                move.et_month = 0
                move.et_day = 0
                move.et_fiscal_year = False
                move.et_fiscal_quarter = False
                continue

            y, m, d = ethiopian_date.gregorian_to_ethiopian(target_date)
            move.et_year = y
            move.et_month = m
            move.et_day = d
            move.et_date_display = ethiopian_date.format_ethiopian_date(target_date, lang='am')

            efy_num, quarter, efy_code = ethiopian_date.get_ethiopian_fiscal_year(target_date)
            move.et_fiscal_year = efy_code
            move.et_fiscal_quarter = quarter
