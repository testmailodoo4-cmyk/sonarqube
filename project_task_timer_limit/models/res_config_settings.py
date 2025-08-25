from odoo import models, fields, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    team_lead_users = fields.Many2many(
        'res.users',
        string='Team Lead Users',
        help='Users who will receive notifications when JavaScript auto-stops timers'
    )

    enable_js_timer_monitoring = fields.Boolean(
        string='Enable JavaScript Timer Monitoring',
        config_parameter='project_task_timer_limit.enable_js_timer_monitoring',
        help='Enable real-time JavaScript monitoring of task timers'
    )

    @api.model
    def get_values(self):
        res = super().get_values()
        params = self.env['ir.config_parameter'].sudo()
        team_lead_ids = params.get_param('project_task_timer_limit.team_lead_users', '')
        if team_lead_ids:
            res['team_lead_users'] = [(6, 0, [int(uid) for uid in team_lead_ids.split(',') if uid.isdigit()])]
        return res

    def set_values(self):
        super().set_values()
        params = self.env['ir.config_parameter'].sudo()
        team_lead_ids = ','.join(str(uid) for uid in self.team_lead_users.ids)
        params.set_param('project_task_timer_limit.team_lead_users', team_lead_ids)
