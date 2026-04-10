from odoo import models, api
from odoo.exceptions import UserError


class ProductProduct(models.Model):
    _inherit = 'product.product'

    # ── Creación de variantes ─────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('barcode') and vals.get('product_tmpl_id'):
                template = self.env['product.template'].browse(vals['product_tmpl_id'])
                if template.barcode_auto:
                    vals['barcode'] = self._generate_unique_barcode()
        return super().create(vals_list)

    # ── Método principal de generación ───────────────────────────────────────
    @api.model
    def _generate_unique_barcode(self):
        """
        Punto de entrada único para generar un código de barras.
        Lee el tipo configurado en Ajustes y delega al método correspondiente.
        Así añadir un tipo nuevo en el futuro solo requiere un método más,
        sin tocar la lógica existente.
        """
        barcode_type = self.env['ir.config_parameter'].sudo().get_param(
            'custom_barcode_auto.barcode_type', default='ean13'
        )
        dispatch = {
            'ean13':   self._generate_ean13,
            'ean8':    self._generate_ean8,
            'code128': self._generate_code_variable,
            'code39':  self._generate_code_variable,
        }
        generator = dispatch.get(barcode_type, self._generate_ean13)
        return generator()

    # ── Helpers comunes ───────────────────────────────────────────────────────
    @api.model
    def _get_validated_prefix(self, max_len, barcode_type_label):
        """
        Lee y valida el prefijo GS1 de ir.config_parameter.
        max_len = número máximo de dígitos que puede tener el prefijo
        según el tipo de código (deja al menos 1 dígito para la secuencia).
        """
        prefix = self.env['ir.config_parameter'].sudo().get_param(
            'custom_barcode_auto.gs1_prefix', default=''
        ).strip()

        if not prefix:
            raise UserError(
                'No hay ningún prefijo configurado.\n'
                'Ve a Ajustes → Inventario → Códigos de Barras y '
                'escribe tu prefijo antes de generar códigos.'
            )
        if not prefix.isdigit():
            raise UserError(
                f'El prefijo "{prefix}" contiene caracteres no numéricos. '
                'Debe ser solo dígitos.'
            )
        if len(prefix) > max_len:
            raise UserError(
                f'Para {barcode_type_label}, el prefijo puede tener máximo {max_len} dígitos. '
                f'Tu prefijo "{prefix}" tiene {len(prefix)}. '
                'Cambia el tipo de código o usa un prefijo más corto.'
            )
        return prefix

    @api.model
    def _next_seq(self):
        """Devuelve el siguiente número de la secuencia como string (10 dígitos)."""
        return self.env['ir.sequence'].next_by_code('product.barcode')

    # ── Generador EAN-13 ──────────────────────────────────────────────────────
    @api.model
    def _generate_ean13(self):
        """
        EAN-13: prefijo(N) + secuencia(12-N) + control(1) = 13 dígitos.
        Prefijo válido: entre 1 y 11 dígitos.
        Con prefijo GS1 de 7 dígitos (p.ej. 8434759): 5 dígitos de producto → 99.999 refs.
        """
        prefix = self._get_validated_prefix(max_len=11, barcode_type_label='EAN-13')
        product_digits = 12 - len(prefix)
        seq = self._next_seq().zfill(product_digits)[-product_digits:]
        digits_12 = prefix + seq
        check = self._ean_check(digits_12, weights_start_odd=False)
        return digits_12 + str(check)

    # ── Generador EAN-8 ───────────────────────────────────────────────────────
    @api.model
    def _generate_ean8(self):
        """
        EAN-8: prefijo(N) + secuencia(7-N) + control(1) = 8 dígitos.
        Prefijo válido: máximo 4 dígitos (deja al menos 3 para la secuencia).
        Reservado GS1 para productos pequeños donde EAN-13 no cabe físicamente.
        """
        prefix = self._get_validated_prefix(max_len=4, barcode_type_label='EAN-8')
        product_digits = 7 - len(prefix)
        seq = self._next_seq().zfill(product_digits)[-product_digits:]
        digits_7 = prefix + seq
        check = self._ean_check(digits_7, weights_start_odd=True)
        return digits_7 + str(check)

    # ── Generador Code128 / Code39 ────────────────────────────────────────────
    @api.model
    def _generate_code_variable(self):
        """
        Code128 y Code39 no tienen estructura fija ni dígito de control obligatorio
        (lo gestiona el propio estándar de codificación, no el contenido).
        Generamos: prefijo + secuencia de 6 dígitos.
        Compatible con cualquier pistola moderna.
        """
        prefix = self._get_validated_prefix(max_len=20, barcode_type_label='Code128/Code39')
        seq = self._next_seq()[-6:]   # últimos 6 dígitos de la secuencia
        return prefix + seq

    # ── Algoritmo de dígito de control EAN ───────────────────────────────────
    @staticmethod
    def _ean_check(digits: str, weights_start_odd: bool) -> int:
        """
        Calcula el dígito de control para EAN-13 y EAN-8.

        La diferencia entre ambos está en qué peso se aplica primero:
          - EAN-13: índice 0 → peso 1, índice 1 → peso 3  (weights_start_odd=False)
          - EAN-8:  índice 0 → peso 3, índice 1 → peso 1  (weights_start_odd=True)

        Fórmula: (10 - suma % 10) % 10
        El segundo módulo evita que el resultado sea 10 cuando la suma
        es múltiplo exacto de 10 (en ese caso el dígito de control es 0).
        """
        if weights_start_odd:
            # EAN-8: empieza con peso 3
            weights = [3 if i % 2 == 0 else 1 for i in range(len(digits))]
        else:
            # EAN-13: empieza con peso 1
            weights = [1 if i % 2 == 0 else 3 for i in range(len(digits))]

        total = sum(int(d) * w for d, w in zip(digits, weights))
        return (10 - (total % 10)) % 10
