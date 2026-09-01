import io
from ast import literal_eval
import xlsxwriter
from odoo import http
from odoo.http import request


class XlsxPropertyReport(http.Controller):

    @http.route('/property/excel/report/<string:property_ids>', type='http', auth='user')
    def download_property_excel_report(self, property_ids):
        property_ids = request.env['property'].browse(literal_eval(property_ids))

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('Properties')

        header_format = workbook.add_format({
            'bold': True,
            'border': 1,
            'align': 'center',
            'bg_color': '#D3D3D3'
        })
        string_format = workbook.add_format({
            'border': 1,
            'align': 'center'
        })
        price_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'border': 1,
            'align': 'center'
        })

        headers = ['Name', 'Postcode', 'Selling Price', 'Garden']
        for col_num, header in enumerate(headers):
            worksheet.write(0, col_num, header, header_format)

        row_num = 1
        for property in property_ids:
            worksheet.write(row_num, 0, property.name or '', string_format)
            worksheet.write(row_num, 1, property.postcode or '', string_format)
            worksheet.write(row_num, 2, property.selling_price or 0.0, price_format)
            worksheet.write(row_num, 3, 'yes' if property.garden else 'no', string_format)
            row_num += 1

        workbook.close()

        excel_data = output.getvalue()
        output.close()

        file_name = 'Property Report.xlsx'

        return request.make_response(
            excel_data,
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', f'attachment; filename="{file_name}"')
            ]
        )
