# -*- coding: utf-8 -*-
from odoo import models, fields, api
from ..tools import ethiopian_date


class EtVoucher(models.Model):
    _inherit = 'et.voucher'

    et_date_display = fields.Char(
        string='Ethiopian Date (የኢትዮጵያ ቀን)',
        compute='_compute_ethiopian_date',
        store=True,
        readonly=True,
        help="Official Ethiopian Ge'ez Calendar date corresponding to the voucher date."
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

    @api.depends('date')
    def _compute_ethiopian_date(self):
        for voucher in self:
            if not voucher.date:
                voucher.et_date_display = False
                voucher.et_year = 0
                voucher.et_month = 0
                voucher.et_day = 0
                voucher.et_fiscal_year = False
                voucher.et_fiscal_quarter = False
                continue

            y, m, d = ethiopian_date.gregorian_to_ethiopian(voucher.date)
            voucher.et_year = y
            voucher.et_month = m
            voucher.et_day = d
            voucher.et_date_display = ethiopian_date.format_ethiopian_date(voucher.date, lang='am')

            efy_num, quarter, efy_code = ethiopian_date.get_ethiopian_fiscal_year(voucher.date)
            voucher.et_fiscal_year = efy_code
            voucher.et_fiscal_quarter = quarter
