# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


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

    @api.constrains('et_esrm_enabled', 'et_mrc_code')
    def _check_et_mrc_code(self):
        for cfg in self:
            if cfg.et_mrc_code and len(cfg.et_mrc_code.strip()) < 4:
                raise ValidationError(_('MRC (Machine Registration Code) must be at least 4 characters.'))

    def _next_et_fs_number(self):
        self.ensure_one()
        if self.et_fs_sequence_id:
            return self.et_fs_sequence_id.next_by_id()
        return self.env['ir.sequence'].next_by_code('l10n_et_pos.seq_fs') or 'FS-00000001'
