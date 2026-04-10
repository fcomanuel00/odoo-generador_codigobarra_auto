from odoo import models, fields, api


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    barcode_auto = fields.Boolean(
        string='Generar código de barras automáticamente',
        default=False,
        help=(
            'Si está activo, cada variante recibirá un código único al ser creada. '
            'Las variantes ya existentes sin código se pueden actualizar '
            'con el botón "Generar códigos ahora" o desde el menú Acción ⚙️.'
        ),
    )

    @api.model_create_multi
    def create(self, vals_list):
        templates = super().create(vals_list)
        for template in templates:
            if template.barcode_auto:
                template._generate_barcodes_for_variants()
        return templates

    def write(self, vals):
        result = super().write(vals)
        if vals.get('barcode_auto'):
            for template in self:
                template._generate_barcodes_for_variants()
        return result

    def action_generate_barcodes(self):
        """Botón en el formulario: genera códigos a variantes sin código."""
        self.ensure_one()
        self._generate_barcodes_for_variants()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Códigos generados',
                'message': 'Se han asignado códigos a todas las variantes sin código.',
                'sticky': False,
                'type': 'success',
            },
        }

    def _generate_barcodes_for_variants(self, overwrite=False):
        """
        Genera códigos para las variantes del template.
        overwrite=False → solo variantes SIN código (comportamiento por defecto)
        overwrite=True  → sobreescribe también las que ya tienen código
                          (usado desde el wizard de generación masiva)
        """
        ProductProduct = self.env['product.product']
        for variant in self.product_variant_ids:
            if not variant.barcode or overwrite:
                variant.barcode = ProductProduct._generate_unique_barcode()
