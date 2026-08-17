from email.policy import default

from odoo import models, fields, api
from odoo.exceptions import ValidationError
import requests


class Property(models.Model):
    _name = 'property'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Property Management'  # يفضل دائماً إضافة وصف للموديل

    name = fields.Char(required=1, default='New', size=55,translate=True)
    ref = fields.Char( default='New', readonly=True)

    description = fields.Text(tracking=True)
    postcode = fields.Char(required=1)
    date_availability = fields.Date(tracking=True)
    expected_selling_date=fields.Date(tracking=True)
    is_late=fields.Boolean()
    expected_price = fields.Float()
    selling_price = fields.Float()
    diff=fields.Float(compute='_compute_diff',store=True)
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West')
    ], default='north')
    owner_id = fields.Many2one('owner')
    tag_ids = fields.Many2many('tag')
    owner_address = fields.Char(related='owner_id.address',readonly=0)
    owner_phone = fields.Char(related='owner_id.phone',readonly=0)
    line_ids = fields.One2many(
        'property.line',
        'property_id',
        string='Property Lines'
    )
    active = fields.Boolean(string="Active", default=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('sold', 'Sold'),
        ('closed','Closed')
    ], default='draft')

    _sql_constraints = [
        ('unique_name', 'unique(name)', 'This name already exists!')
    ]
    @api.depends('expected_price','selling_price')
    def _compute_diff(self):
        for rec in self:
            rec.diff = rec.expected_price - rec.selling_price
    @api.onchange('expected_price')
    def onchange_expected_price(self):
        for rec in self:
            print(rec)
            print("inside expected_price method")
            return{
                'warning':{'title':'warning','message':'negative value','type': 'notification'}
            }

    @api.constrains('bedrooms')
    def _check_bedrooms_greater_zero(self):
        for rec in self:
            if rec.bedrooms == 0:
                raise ValidationError("please add valid number of bedrooms")

    def action_draft(self):
        for rec in self:
            rec.create_history_record(rec.state,'draft')

            rec.write({'state': 'draft'})

    def action_pending(self):
        for rec in self:
            rec.create_history_record(rec.state,'pending')

            rec.write({'state': 'pending'})

    def action_sold(self):
        for rec in self:
            rec.create_history_record(rec.state,'sold')
            rec.write({'state': 'sold'})

    def action_closed(self):
        for rec in self:
            rec.create_history_record(rec.state, 'closed')

            rec.write({'state': 'closed'})
    def check_expected_selling_date(self):
        property_ids=self.search([])
        for rec in property_ids:
         if rec.expected_selling_date and rec.expected_selling_date < fields.Date.today():
             rec.is_late = True

    def action(self):
        print(self.env['property'].search(['|',('name', '=', 'property 5'),('postcode','!=','2545')]))

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            if rec.ref == 'New':
                rec.ref = self.env['ir.sequence'].next_by_code('property_seq')
        return records


    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        print("inside _search method")
        return super()._search(
            domain,
            offset=offset,
            limit=limit,
            order=order,
        )

    def write(self, vals):
        res = super(Property, self).write(vals)
        print("inside write method")
        return res

    def unlink(self):
        res = super(Property, self).unlink()
        print("inside unlink method")
        return res

    def create_history_record(self, old_state, new_state,reason=None):
        for rec in self:
            rec.env['property.history'].create({
                'user_id': rec.env.uid,
                'property_id': rec.id,
                'old_state': old_state,
                'new_state': new_state,
                'reason': reason or "",
            })

    def action_open_change_state_wizard(self):
        action = self.env['ir.actions.actions']._for_xml_id('app_one.change_state_wizard_action')
        action['context'] = {'default_property_id': self.id}
        return action

    def action_open_related_owner(self):
        action=self.env['ir.actions.actions']._for_xml_id('app_one.owner_action')
        view_id=self.env.ref('app_one.owner_view_form').id
        action['res_id'] = self.owner_id.id
        action['views'] = [(view_id, 'form')]
        return action

    def get_properties(self):
        payload = dict()
        try:
            response = requests.get(
                url='http://localhost:8069/v1/properties',
                data=payload
            )
            if response.status_code == 200:
                print("successful")
            else:
                print("fail")
        except Exception as error:
            raise ValidationError(str(error))



class PropertyLine(models.Model):
    _name = 'property.line'
    _description = 'Property Line'

    property_id = fields.Many2one(
        'property',
        string='Property'
    )

    area = fields.Char()
    description = fields.Char()