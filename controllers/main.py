from odoo import http
from odoo.http import request


class LibraryController(http.Controller):

    # ==================================================
    # BOOK LIST
    # ==================================================

    @http.route(
        '/library/books',
        type='http',
        auth='public',
        website=True
    )
    def book_list(self, **kwargs):

        books = request.env['library.book'].sudo().search([
            ('state', '=', 'available')
        ])

        return request.render(
            'library_portal.book_list_template',
            {
                'books': books
            }
        )

    # ==================================================
    # BOOK DETAIL
    # ==================================================

    @http.route(
        '/library/book/<int:book_id>',
        type='http',
        auth='public',
        website=True
    )
    def book_detail(self, book_id):

        book = request.env['library.book'].sudo().browse(book_id)

        if not book.exists():
            return request.not_found()

        return request.render(
            'library_portal.book_detail_template',
            {
                'book': book
            }
        )

    # ==================================================
    # BORROW FORM GET
    # ==================================================

    @http.route(
        '/library/borrow/<int:book_id>',
        type='http',
        auth='public',
        website=True
    )
    def borrow_form(self, book_id, **kwargs):

        book = request.env['library.book'].sudo().browse(book_id)

        if not book.exists():
            return request.not_found()

        return request.render(
            'library_portal.borrow_form_template',
            {
                'book': book,
                'error': '',
                'values': {}
            }
        )

    # ==================================================
    # BORROW SUBMIT POST
    # ==================================================

    @http.route(
        '/library/borrow/submit',
        type='http',
        auth='public',
        methods=['POST'],
        csrf=True,
        website=True
    )
    def borrow_submit(self, **post):

        name = post.get('name')
        email = post.get('email')
        phone = post.get('phone')
        book_id = post.get('book_id')

        error = ''

        if not name:
            error = 'Name is required'

        elif '@' not in email:
            error = 'Invalid email'

        book = request.env['library.book'].sudo().browse(
            int(book_id)
        )

        if error:
            return request.render(
                'library_portal.borrow_form_template',
                {
                    'book': book,
                    'error': error,
                    'values': post
                }
            )

        borrow = request.env[
            'library.borrow.request'
        ].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': int(book_id)
        })

        return request.redirect(
            '/library/borrow/thank-you?id=%s'
            % borrow.id
        )

    # ==================================================
    # THANK YOU PAGE
    # ==================================================

    @http.route(
        '/library/borrow/thank-you',
        type='http',
        auth='public',
        website=True
    )
    def thank_you(self, **kwargs):

        return request.render(
            'library_portal.thank_you_template',
            {}
        )

    # ==================================================
    # API BOOKS
    # ==================================================

    @http.route(
        '/api/library/books',
        type='json',
        auth='public'
    )
    def api_books(self):

        books = request.env['library.book'].sudo().search([
            ('state', '=', 'available')
        ])

        result = []

        for book in books:
            result.append({
                'id': book.id,
                'name': book.name,
                'author': book.author,
                'quantity': book.quantity,
            })

        return result

    # ==================================================
    # API CREATE BORROW
    # ==================================================

    @http.route(
        '/api/library/borrow',
        type='json',
        auth='public'
    )
    def api_borrow(
        self,
        name,
        email,
        phone,
        book_id
    ):

        book = request.env['library.book'].sudo().browse(
            book_id
        )

        if not book.exists():
            return {
                'success': False,
                'error': 'Book not found'
            }

        if book.quantity <= 0:
            return {
                'success': False,
                'error': 'Out of stock'
            }

        borrow = request.env[
            'library.borrow.request'
        ].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book_id
        })

        return {
            'success': True,
            'request_id': borrow.id
        }

    # ==================================================
    # API MY REQUESTS
    # ==================================================

    @http.route(
        '/api/library/my-requests',
        type='json',
        auth='user'
    )
    def my_requests(self):

        user_email = request.env.user.email

        requests = request.env[
            'library.borrow.request'
        ].sudo().search([
            ('email', '=', user_email)
        ])

        result = []

        for rec in requests:
            result.append({
                'id': rec.id,
                'book': rec.book_id.name,
                'date': rec.request_date,
                'state': rec.state
            })

        return result