{
    'name': "Estate",

    'summary': "Real Estate Listing and Offer management app",

    'description': """
Long description of module's purpose
    """,

    'author': "Diogo Cordovil da Silva Cordeiro",
    'website': "https://www.diogocordeiro.pt",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Real Estate',
    'version': '0.1',
    'application': True,
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    # always loaded
    'data': [
        'security/estate_security.xml',
        'security/ir.model.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tags_views.xml',
        'views/estate_menus.xml',
        'views/res_users_views.xml',
        'views/views.xml',
        'views/templates.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'estate/static/src/js/estate_form_controller.js',
            'estate/static/src/xml/estate_form_controller.xml',
        ],
        'web.assets_unit_tests': [
            'estate/static/tests/estate_form_controller.test.js',
        ],
    },
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}   

