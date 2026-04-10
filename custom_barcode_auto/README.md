# Automatic Barcode Generator by Variant

**Generate unique EAN-13 barcodes automatically for each product variant.**

## Use Case

Perfect for companies that need to assign valid EAN-13 barcodes to their
products without manually calculating check digits or managing sequences.
Works with your official GS1 company prefix or with internal prefixes (200-299).

## Features

- Automatic EAN-13, EAN-8, Code128 or Code39 generation
- Configurable GS1 company prefix from Settings (no code changes needed)
- One unique barcode per variant (color, size, etc.)
- Internal sequence with no duplicates — ever
- Per-product toggle: activate only where needed
- "Generate now" button for existing variants
- Bulk generation from list view with overwrite option
- Barcode lookup wizard: scan with a gun and get full product info
- Action menu (⚙️) integration on product form and list views

## Installation

1. Copy `custom_barcode_auto` to your Odoo addons path
2. Restart Odoo server
3. Enable Developer Mode → Apps → Update App List
4. Search "Automatic Barcode Generator" → Install

## Configuration

Go to **Settings → Inventory → Automatic Barcode Generation** and set:
- **Barcode type**: EAN-13 (recommended), EAN-8, Code128 or Code39
- **GS1 company prefix**: your registered prefix (e.g. 8434759) or an internal prefix (200-299)

## Usage

1. Open any product → enable **"Generate barcode automatically"** toggle
2. Barcodes are assigned to each variant immediately on save
3. For existing variants: click **"⟳ Generate codes now"**
4. Bulk generation: select products in list → Actions → **"Generate barcode"**
5. Lookup: Inventory → Configuration → **"Identify by barcode"**

## Compatibility

- Odoo 19.0 Community & Enterprise
- Requires: product, stock modules

## Support

info@framarketing.es | framarketing.es
