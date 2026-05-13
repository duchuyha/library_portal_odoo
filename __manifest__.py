{
    'name': 'Library Portal',
    'version': '1.0',
    'category': 'Website',
    'summary': 'Library Website Portal',
    'depends': ['base', 'website'],
    'data': [
        'security/ir.model.access.csv',

        'views/library_book_views.xml',
        'views/borrow_request_views.xml',
        'views/menu.xml',

        'templates/library_templates.xml',
    ],
    'installable': True,
    'application': True,
}