{
    'name': 'Códigos de Barras Automáticos por Variante',
    'version': '19.0.2.0.0',
    'category': 'Inventory/Products',
    'summary': 'Genera códigos EAN-13 únicos por variante de producto con prefijo GS1 configurable',
    'description': """
        Genera códigos de barras EAN-13, EAN-8, Code128 o Code39 automáticamente
        para cada variante de producto. Prefijo GS1 configurable desde Ajustes.
        Generación masiva, buscador por pistola y secuencia sin duplicados.
    """,
    'author': 'Francisco Manuel Rodriguez',
    'maintainer': 'Framarketing',
    'website': 'https://framarketing.es',
    'license': 'OPL-1',
    'price': 89.00,
    'currency': 'EUR',
    'images': ['static/description/banner.png'],
    'depends': ['product', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/ir_actions_server_data.xml',
        'views/res_config_settings_views.xml',
        'views/product_template_views.xml',
        'wizard/barcode_generate_wizard_views.xml',
        'wizard/barcode_lookup_wizard_views.xml',
    ],
    'installable': True,
    'application': False,
}
