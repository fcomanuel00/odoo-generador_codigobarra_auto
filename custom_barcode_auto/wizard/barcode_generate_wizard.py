from odoo import models, fields, api


class BarcodeGenerateWizard(models.TransientModel):
    """
    Wizard de generación masiva de códigos de barras.

    Se abre desde el menú Acción ⚙️ tanto en la vista formulario
    (un producto) como en la vista lista (varios productos seleccionados).

    El contexto pasa 'default_product_ids' con los IDs de los templates
    seleccionados, que Odoo asigna automáticamente al campo product_ids
    gracias al prefijo 'default_' en la clave del contexto.
    """
    _name = 'barcode.generate.wizard'
    _description = 'Generación masiva de códigos de barras'

    product_ids = fields.Many2many(
        'product.template',
        string='Productos seleccionados',
        readonly=True,
    )
    overwrite = fields.Boolean(
        string='Sobreescribir códigos existentes',
        default=False,
        help=(
            'Si está activo, se generará un código nuevo incluso para '
            'las variantes que ya tienen uno asignado, reemplazándolo.\n'
            'Si está desactivado, solo se asignan códigos a variantes sin código.'
        ),
    )

    # ── Campos informativos (resumen antes de confirmar) ──────────────────────
    total_variants = fields.Integer(
        string='Total de variantes', compute='_compute_summary', store=False
    )
    variants_with_barcode = fields.Integer(
        string='Con código asignado', compute='_compute_summary', store=False
    )
    variants_without_barcode = fields.Integer(
        string='Sin código', compute='_compute_summary', store=False
    )

    @api.depends('product_ids', 'overwrite')
    def _compute_summary(self):
        """
        Calcula el resumen en tiempo real para que el usuario sepa
        cuántas variantes se verán afectadas antes de confirmar.
        """
        for wizard in self:
            variants = wizard.product_ids.mapped('product_variant_ids')
            wizard.total_variants = len(variants)
            with_code = variants.filtered(lambda v: v.barcode)
            wizard.variants_with_barcode = len(with_code)
            wizard.variants_without_barcode = wizard.total_variants - len(with_code)

    # ── Acción principal ──────────────────────────────────────────────────────
    def action_generate(self):
        count = 0
        for template in self.product_ids:
            before = sum(1 for v in template.product_variant_ids if v.barcode)
            template._generate_barcodes_for_variants(overwrite=self.overwrite)
            after = sum(1 for v in template.product_variant_ids if v.barcode)
            count += after - before if not self.overwrite else len(template.product_variant_ids)

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Generación completada',
                'message': (
                    f'Se han procesado {count} variante(s) correctamente. '
                    f'{"(incluye sobreescrituras)" if self.overwrite else ""}'
                ),
                'sticky': False,
                'type': 'success',
            },
        }
