# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    et_esrm_enabled = fields.Boolean(
        string='Enable Ethiopian Fiscal Receipt (ESRM)',
        default=True,
    )
    et_mrc_code = fields.Char(
        string='MRC (Machine Registration Code)',
        help='Unique Machine Registration Code issued by the Ministry of Revenues.',
    )
    et_machine_serial = fields.Char(string='ESRM Serial Number')
    et_fiscal_memory_id = fields.Char(string='Fiscal Memory ID')
    et_fs_sequence_id = fields.Many2one(
        'ir.sequence',
        string='FS Number Sequence',
        help='Optional dedicated sequential FS No. sequence for this POS terminal.',
    )
