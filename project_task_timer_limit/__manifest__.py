{
    'name': 'Project Task Timer Limit ',
    'version': '18.0.2.0.0',
    'category': 'Project',
    'summary': 'Task Timer limit real-time monitoring',
    'description': """
        Project task timer control:
        - Extends Odoo's owl timer functionality
        - Real-time monitoring of allocated hours in frontend
        - Automatically stops timer when allocation reached
        - Creates timesheet immediately when limit exceeded
        - Uses existing Odoo 18 allocated_hours field
        """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'depends': [
        'project', 'hr_timesheet', 'mail', 'web','timer', 'timesheet_grid',
    ],
    'data': [
        'data/ir_cron.xml',
        'data/daily_employee_email_notification_template.xml',
        'data/template_email_task_timer_limit.xml',
        'views/project_task_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'project_task_timer_limit/static/src/js/extended_timer_widget.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
