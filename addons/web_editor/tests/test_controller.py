# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
from werkzeug.exceptions import NotFound

from odoo.addons.web_editor.controllers.main import Web_Editor
from odoo.tests.common import HttpCase, tagged


@tagged('-at_install', 'post_install')
class TestShapeController(HttpCase):

    # Anything which is not an svg located in <module>/static/shapes.
    REJECTED_FILENAMES = (
        # leaves the shapes directory
        '../../__manifest__.py',
        '../../controllers/main.py',
        '../../../web/controllers/main.py',
        'Airy/../../../__manifest__.py',
        # an svg, but not one of the shapes
        '../src/img/curved_arrow.svg',
        # in the shapes directory, but not an svg
        'convert.js',
        # outside of the addons paths, whether the file exists or not
        '../' * 30 + 'etc/passwd',
        '../' * 30 + 'etc/no_such_file.svg',
        '/etc/passwd',
        # does not exist
        'Airy/no_such_shape.svg',
    )

    def test_shape_is_served(self):
        response = self.url_open('/web_editor/shape/web_editor/Airy/01.svg')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers['Content-Type'].split(';')[0], 'image/svg+xml')
        self.assertIn('<svg', response.text)

    def test_shape_loader_only_reads_module_shapes(self):
        controller = Web_Editor()
        self.assertIn('<svg', controller._get_shape_svg('web_editor', 'Airy/01.svg'))
        for filename in self.REJECTED_FILENAMES:
            with self.subTest(filename=filename):
                with self.assertRaises(NotFound):
                    controller._get_shape_svg('web_editor', filename)
        for module in ('..', '.', 'no_such_module'):
            with self.subTest(module=module):
                with self.assertRaises(NotFound):
                    controller._get_shape_svg(module, 'Airy/01.svg')

    def test_shape_route_only_serves_module_shapes(self):
        """ Every rejection must be a plain 404, so that the response does not
            reveal whether the requested path exists on the server. """
        for filename in self.REJECTED_FILENAMES:
            # The slashes are encoded as the HTTP client would otherwise
            # resolve the dot segments itself, before sending the request.
            url = '/web_editor/shape/web_editor/' + filename.replace('/', '%2f')
            with self.subTest(url=url):
                self.assertEqual(self.url_open(url).status_code, 404)
