from odoo import models, fields, api, _
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class HrTimesheet(models.Model):
    _inherit = 'hr.timesheet'

    @api.model
    def check_daily_timesheet_hours(self, check_date=None):
        """
        Check if employees completed 8 hours on a specific date
        Called by scheduled action
        """
        if not check_date:
            # Check previous day by default
            check_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

        _logger.info(f"Checking timesheet hours for date: {check_date}")

        # Get all timesheet entries for the specified date
        timesheet_entries = self.search([
            ('date', '=', check_date),
            ('employee_id', '!=', False),
            ('project_id', '!=', False),
        ])

        if not timesheet_entries:
            _logger.info(f"No timesheet entries found for {check_date}")
            return

        # Group by employee and calculate total hours
        employee_hours = {}

        for entry in timesheet_entries:
            employee = entry.employee_id
            if employee.id not in employee_hours:
                employee_hours[employee.id] = {
                    'employee': employee,
                    'total_hours': 0.0,
                    'tasks': [],
                    'user_id': employee.user_id
                }

            employee_hours[employee.id]['total_hours'] += entry.unit_amount
            employee_hours[employee.id]['tasks'].append({
                'project': entry.project_id.name,
                'task': entry.task_id.name if entry.task_id else 'General',
                'hours': entry.unit_amount,
                'description': entry.name
            })

        # Find employees with incomplete hours
        incomplete_employees = []
        for emp_id, data in employee_hours.items():
            if data['total_hours'] < 8.0:
                incomplete_employees.append(data)

        if incomplete_employees:
            self._send_timesheet_notifications(incomplete_employees, check_date)
        else:
            _logger.info(f"All employees completed 8 hours on {check_date}")

    def _send_timesheet_notifications(self, incomplete_employees, check_date):
        """Send notifications using single template"""

        # Get team lead configuration
        team_lead_param = self.env['ir.config_parameter'].sudo().get_param(
            'project_task_timer_limit.team_lead_users', '[]'
        )
        team_lead_ids = eval(team_lead_param) if team_lead_param else []
        team_leads = self.env['res.users'].browse(team_lead_ids).filtered(lambda u: u.exists())

        if not team_leads:
            _logger.warning("No team leads configured")
            return

        # Get email template
        template = self.env.ref('your_module.email_template_timesheet_notification', False)
        if not template:
            _logger.error("Email template not found")
            return

        # Send to team leads (summary report)
        team_lead_emails = ",".join(team_leads.mapped("email_formatted"))
        if team_lead_emails:
            try:
                # Create context for template
                template_ctx = {
                    'recipient_type': 'team_lead',
                    'check_date': check_date,
                    'incomplete_employees': incomplete_employees,
                    'employee_count': len(incomplete_employees)
                }

                # Send email
                template.with_context(**template_ctx).send_mail(
                    self.env.user.id,  # Use current user as record
                    email_values={
                        'email_to': team_lead_emails,
                        'subject': f'Daily Timesheet Report - {check_date} ({len(incomplete_employees)} incomplete)',
                    },
                    force_send=True
                )
                _logger.info(f"Team lead summary sent to {len(team_leads)} recipients")
            except Exception as e:
                _logger.error(f"Failed to send team lead notification: {e}")

        # Send to individual employees
        for emp_data in incomplete_employees:
            employee = emp_data['employee']
            if employee.user_id and employee.user_id.email:
                try:
                    template_ctx = {
                        'recipient_type': 'employee',
                        'check_date': check_date,
                        'employee_data': emp_data,
                        'missing_hours': 8.0 - emp_data['total_hours']
                    }

                    template.with_context(**template_ctx).send_mail(
                        employee.user_id.id,
                        email_values={
                            'email_to': employee.user_id.email_formatted,
                            'subject': f'Timesheet Reminder - {check_date} (Missing {8.0 - emp_data["total_hours"]:.1f}h)',
                        },
                        force_send=True
                    )
                    _logger.info(f"Employee reminder sent to {employee.name}")
                except Exception as e:
                    _logger.error(f"Failed to send employee notification to {employee.name}: {e}")
