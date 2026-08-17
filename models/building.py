from odoo import models, fields

class Building(models.Model):
    _name = 'building'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Building Record'
    building_no = fields.Integer(string="Building Number")
    code = fields.Char(string="Code")
    name = fields.Char(string="Name")
    description = fields.Text(string="Description")

    active = fields.Boolean(string="Active", default=True)