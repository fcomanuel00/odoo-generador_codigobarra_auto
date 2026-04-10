from odoo import models, fields, api
from odoo.exceptions import UserError


class BarcodeLookupWizard(models.TransientModel):
    """
    Wizard de identificación de productos por código de barras.

    TransientModel = los registros se eliminan automáticamente de la BD
    (son temporales, solo para la sesión). No acumula datos históricos.

    Flujo de uso:
      1. El usuario abre el wizard desde el menú.
      2. Enfoca el campo 'barcode_input' (autofocus en la vista).
      3. Escanea con la pistola (la pistola simula pulsaciones de teclado)
         o escribe manualmente el código.
      4. Pulsa "Buscar" → Odoo hace SELECT en product.product WHERE barcode = X.
      5. Si lo encuentra, rellena los campos de resultado y los muestra.
      6. Botón "Abrir ficha del producto" navega directamente a la variante.
    """
    _name = 'barcode.lookup.wizard'
    _description = 'Identificador de productos por código de barras'

    # ── Campo de entrada ──────────────────────────────────────────────────────
    barcode_input = fields.Char(
        string='Código de barras',
        required=True,
        help='Apunta la pistola al código y dispara, o escríbelo manualmente.',
    )

    # ── Campos de resultado (todos readonly) ──────────────────────────────────
    product_found = fields.Boolean(
        default=False,
        readonly=True,
        help='Campo técnico: controla la visibilidad del bloque de resultados.',
    )
    product_id = fields.Many2one(
        'product.product',
        readonly=True,
        help='Referencia a la variante encontrada (usada por el botón Abrir ficha).',
    )
    display_name_result = fields.Char(string='Nombre completo', readonly=True)
    internal_ref = fields.Char(string='Referencia interna', readonly=True)
    variant_info = fields.Char(
        string='Variante',
        readonly=True,
        help='Combinación de atributos, p.ej. "Color: Rojo, Talla: M".',
    )
    product_description = fields.Text(string='Descripción de ventas', readonly=True)
    product_weight = fields.Float(string='Peso (kg)', digits=(16, 3), readonly=True)
    product_volume = fields.Float(string='Volumen (m³)', digits=(16, 4), readonly=True)
    list_price = fields.Float(string='Precio de venta', digits=(16, 2), readonly=True)
    standard_price = fields.Float(string='Coste', digits=(16, 2), readonly=True)
    barcode_confirmed = fields.Char(string='Código confirmado', readonly=True)
    product_categ = fields.Char(string='Categoría', readonly=True)
    uom_name = fields.Char(string='Unidad de medida', readonly=True)

    # ── Acción principal: Buscar ───────────────────────────────────────────────
    def action_lookup(self):
        """
        Busca la variante cuyo barcode coincide exactamente con el input.
        UserError muestra un mensaje limpio al usuario (sin traceback técnico).
        """
        self.ensure_one()
        barcode = (self.barcode_input or '').strip()
        if not barcode:
            raise UserError('Introduce o escanea un código de barras antes de buscar.')

        product = self.env['product.product'].search(
            [('barcode', '=', barcode)], limit=1
        )
        if not product:
            raise UserError(
                f'No se encontró ningún producto con el código: {barcode}\n\n'
                'Posibles causas:\n'
                '  • El código no está registrado en ninguna variante.\n'
                '  • El lector introdujo un carácter extra (retorno de carro).'
            )

        # Construimos el texto de variante: "Color: Rojo, Talla: M"
        variant_attrs = ', '.join(
            f'{v.attribute_id.name}: {v.product_attribute_value_id.name}'
            for v in product.product_template_attribute_value_ids
        ) or 'Producto simple (sin variantes)'

        self.write({
            'product_found': True,
            'product_id': product.id,
            'display_name_result': product.display_name,
            'internal_ref': product.default_code or '—',
            'variant_info': variant_attrs,
            'product_description': product.description_sale or product.description or '—',
            'product_weight': product.weight,
            'product_volume': product.volume,
            'list_price': product.lst_price,
            'standard_price': product.standard_price,
            'barcode_confirmed': product.barcode,
            'product_categ': product.categ_id.complete_name or '—',
            'uom_name': product.uom_id.name or '—',
        })

        # Reabrimos el mismo registro del wizard para mostrar los resultados
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'barcode.lookup.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'name': 'Resultado de búsqueda',
        }

    # ── Botón secundario: ir a la ficha del producto ──────────────────────────
    def action_open_product(self):
        """
        Navega a la ficha de la variante encontrada.
        Cierra el wizard y abre el formulario de product.product.
        """
        self.ensure_one()
        if not self.product_id:
            raise UserError('No hay ningún producto seleccionado.')
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'product.product',
            'res_id': self.product_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
