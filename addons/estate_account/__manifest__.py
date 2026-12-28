{
    'name': "Estate Accounting",

    'summary': "Real Estate Accounting Integration",

    'description': """
Allows the creation of invoices when a property is sold
    """,

    'author': "Diogo Cordovil da Silva Cordeiro",
    'website': "https://www.diogocordeiro.pt",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Accounting, Real Estate',
    'version': '0.1',
    'application': False,
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['estate', 'account'],

    # always loaded
    'data': [
        #'security/ir.model.access.csv',
        #'views/estate_account_views.xml',
    ],
    'assets': {
    },
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}   

