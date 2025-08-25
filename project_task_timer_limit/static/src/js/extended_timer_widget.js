/** @odoo-module */
import { TimerStartField } from "@timer/component/timer_start_field/timer_start_field"; // Import the class (adjust path if needed)
import { timerStartField as originalTimerStartField } from "@timer/component/timer_start_field/timer_start_field"; // Import the registration object (adjust path if needed)
import { useService } from "@web/core/utils/hooks";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class ExtendedTimerStartField extends TimerStartField {
    setup() {
        super.setup();
        this.orm = useService("orm");
        }
        startTimer(timerStart, timerPause) {
            if (timerStart) {
                let currentTime;
                if (timerPause) {
                    currentTime = timerPause;
                    this.timerReactive.computeOffset(currentTime);
                } else {
                    currentTime = this.timerReactive.getCurrentTime();
                    this.timerReactive.setTimer(0, timerStart, currentTime);
                    this.timerReactive.formatTime();
                    clearInterval(this.timerReactive.timer);
                    this.timerReactive.timer = setInterval(() => {
                        const currentTimerPause = this.props.record.data.timer_pause; // Dynamically check in case it changes
                        if (currentTimerPause) {
                            clearInterval(this.timerReactive.timer);
                        } else {
                            this.timerReactive.updateTimer(timerStart);
                            this.timerReactive.formatTime();
                            // Live check: Stop timer if elapsed time >= allocated_hours (only if allocated_hours > 0)
                            const allocatedHours = this.props.record.data.allocated_hours || 0;
                            if (allocatedHours > 0 && (this.timerReactive.toSeconds/3600 + this.props.record.data.effective_hours ) >= allocatedHours) {
                                this.stopTimerAutomatically();
                            }
                        }
                    }, 1000);
                }
            } else if (!timerPause) {
                clearInterval(this.timerReactive.timer);
                this.timerReactive.clearTimer();
            }
        }
        async stopTimerAutomatically() {
            clearInterval(this.timerReactive.timer);
            this.timerReactive.clearTimer();
            // Call the server action to stop the timer
            await this.orm.call(
                'project.task',
                "action_timer_pause",
                [[this.props.record.resId]],
                {
                    context: {
                        ...this.props.record.context,
                        time_limit_reached: true
                    }
                }
            );
            const taskData = {
                name: this.props.record.data.name || 'Current Task',
                id: this.props.record.resId,
                project: this.props.record.data.project_id ? this.props.record.data.project_id[1] : null
            };
            await this._showTimeLimitPopup(taskData);
            await this.props.record.load();
        }
        async _showTimeLimitPopup(taskData) {
    const popupWidth = 420;
    const popupHeight = 180;
    const screenLeft = window.screenLeft !== undefined ? window.screenLeft : screen.left;
    const screenTop = window.screenTop !== undefined ? window.screenTop : screen.top;
    const width = window.innerWidth || document.documentElement.clientWidth || screen.width;
    const height = window.innerHeight || document.documentElement.clientHeight || screen.height;
    const left = screenLeft + (width / 2) - (popupWidth / 2);
    const top = screenTop + (height / 2) - (popupHeight / 2);

    const htmlContent = `
    <!DOCTYPE html>
    <html>
      <head>
        <meta charset="UTF-8" />
        <title>Time Limit Exceeded</title>
        <style>
          html,body{height:100%;margin:0}
          body{
            font-family: Arial, sans-serif;
            background:#f4f6f9;
            display:flex;align-items:center;justify-content:center;
          }
          .box{
            background:#fff;border:1px solid #ddd;border-radius:6px;
            max-width:380px;width:calc(100% - 32px);
            padding:24px 20px;text-align:center;
            box-shadow:0 4px 10px rgba(0,0,0,.08)
          }
          .message{font-size:15px;color:#333;line-height:1.5}
          .message strong{color:#000}
          .btn{
            margin-top:18px;padding:8px 16px;font-size:14px;
            border:none;border-radius:4px;background:#007bff;color:#fff;cursor:pointer
          }
          .btn:hover{background:#0056b3}
        </style>
      </head>
      <body>
        <div class="box">
          <div class="message">
            Time limit exceeded for task: <strong>${taskData?.name || "Current Task"}</strong>.<br />
            The timer has been automatically stopped.
          </div>
          <button class="btn" onclick="window.close()">OK</button>
        </div>
      </body>
    </html>`;

    const specs = `width=${popupWidth},height=${popupHeight},top=${top},left=${left},` +
                  `resizable=no,scrollbars=no,location=no,toolbar=no,menubar=no`;

    // Give a unique window name each time so multiple popups can exist
    const popup = window.open('', 'TimeLimitExceededPopup_' + Date.now(), specs);

    if (popup) {
        popup.document.open();
        popup.document.write(htmlContent);
        popup.document.close();
    } else {
        this.notification?.add?.(
          `Time limit exceeded for task "${taskData?.name || "Current Task"}".`,
          { type: "warning", title: "Timer Stopped", sticky: true }
        );
    }
}
    }
export const extendedTimerStartField = {
    component: ExtendedTimerStartField,
    fieldDependencies: [
        ...(originalTimerStartField.fieldDependencies || []),
        { name: "allocated_hours", type: "float" }, // Ensure allocated_hours is available
    ],
    // Add or override other properties from originalTimerStartField if needed (e.g., template if not static on class)
};
registry.category("fields").add("extended_timer_start_field", extendedTimerStartField);
