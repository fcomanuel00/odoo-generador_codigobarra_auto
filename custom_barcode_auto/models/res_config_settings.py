from odoo import models, fields


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    barcode_gs1_prefix = fields.Char(
        string='Prefijo GS1 de empresa',
        config_parameter='custom_barcode_auto.gs1_prefix',
        help=(
            'Prefijo numérico asignado por GS1/AECOC a tu empresa (p.ej. 8434759).\n'
            'Si no tienes prefijo GS1, usa cualquier número entre 200 y 299 '
            '(reservados por GS1 para uso interno).\n\n'
            'IMPORTANTE: cambiar el prefijo no afecta a códigos ya generados.'
        ),
    )

    barcode_type = fields.Selection(
        selection=[
            ('ean13', 'EAN-13 — 13 dígitos (estándar internacional, recomendado)'),
            ('ean8',  'EAN-8  — 8 dígitos (productos pequeños, prefijo máx. 4 dígitos)'),
            ('code128', 'Code 128 — alfanumérico, longitud variable (sin dígito de control)'),
            ('code39', 'Code 39  — alfanumérico, longitud variable (sin dígito de control)'),
        ],
        string='Tipo de código de barras',
        config_parameter='custom_barcode_auto.barcode_type',
        default='ean13',
        help=(
            'EAN-13: el más usado. Requiere prefijo GS1 de 4-11 dígitos.\n'
            'EAN-8: solo para envases muy pequeños. Prefijo máximo 4 dígitos.\n'
            'Code 128 / Code 39: no requieren prefijo numérico estricto. '
            'Compatibles con cualquier pistola moderna.'
        ),
    )
