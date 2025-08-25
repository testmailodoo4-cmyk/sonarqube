from odoo import models, api, fields, _
from odoo.exceptions import UserError

class ProjectTask(models.Model):
    _inherit = 'project.task'

    def action_timer_resume(self):
        if self.user_timer_id.timer_start and self.user_timer_id.timer_pause:
            duration_hours = (self.user_timer_id.timer_pause - self.user_timer_id.timer_start).total_seconds() / 3600.0
            if duration_hours >= self.allocated_hours:
                raise UserError(_(
                    "You cannot resume the timer as it exceeds the allocated hours for this task. "
                    "Please stop the timer and adjust the task's allocated hours if necessary."
                ))
        return super().action_timer_resume()

    def action_timer_start(self):
        print(sum(self.timesheet_ids.mapped('unit_amount')))
        if sum(self.timesheet_ids.mapped('unit_amount')) >= self.allocated_hours:
            raise UserError("You cannot start the timer as it exceeds the allocated hours for this task. ")
        return super().action_timer_start()

    def action_timer_pause(self):
        if self.env.context.get('time_limit_reached'):
            team_lead_param = self.env['ir.config_parameter'].sudo().get_param(
                'project_task_timer_limit.team_lead_users', '[]'
            )
            team_lead_ids = eval(team_lead_param) if team_lead_param else []
            team_leads = self.env['res.users'].browse(team_lead_ids).filtered(lambda u: u.exists())

            # Prepare email string + object list for template
            emails = ",".join(team_leads.mapped("email_formatted"))

            template_lead = self.env.ref('project_task_timer_limit.email_template_timer_limit_reached')
            template_lead.with_context(email_to=emails, team_leads=team_leads).send_mail(self.id, force_send=True)

            template_assignee = self.env.ref('project_task_timer_limit.email_template_task_assignee_notification')
            template_assignee.with_context(team_leads=team_leads).send_mail(self.id, force_send=True)

        return super().action_timer_pause()
