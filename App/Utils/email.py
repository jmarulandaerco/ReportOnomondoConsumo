from dataclasses import dataclass,field
import logging
import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta
import pytz
import pandas as pd
import io


from App.Utils.logger import Logger

@dataclass
class ReportMailer:
    date_minus_one_day: datetime 

    SMTP_SERVER: str = 'smtp.gmail.com'  
    SMTP_PORT: int = 465  
    EMAIL_ADDRESS: str = 'info@contacto.neu.com.co'
    EMAIL_PASSWORD: str = 'tepcclckxudyxwik'  
    log: Logger = field(default_factory=lambda: Logger("app.log", logging.INFO))



    def send_email(self, recipients, subject, excel_file=None):
        try:
            if excel_file != None:
                email = EmailMessage()
                email['From'] = self.EMAIL_ADDRESS
                email['To'] = ', '.join(recipients)
                email['Subject'] = subject
                
                template='App/Utils/template/bill_notification.html'
                with open( template, 'r', encoding='utf-8') as file:
                    html_message = file.read()
                current_year = datetime.now().year  

                html_message = html_message.replace('{1}', str(current_year)) 

                email.add_alternative(html_message, subtype='html')  
                email.add_attachment(excel_file.read(),
                                        maintype='application',
                                        subtype='vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                                        filename=f'report-{self.date_minus_one_day}.xlsx')

                with smtplib.SMTP_SSL(self.SMTP_SERVER, self.SMTP_PORT) as server:
                    server.login(self.EMAIL_ADDRESS, self.EMAIL_PASSWORD) 
                    server.send_message(email)  


        except Exception as e:
            self.log(logging.ERROR,f"Error sending email: {e}")


    def generate_excel_in_memory(self, dataExcess, dataLower):
        try:
            output = io.BytesIO()

            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                workbook = writer.book
                worksheet_charts = workbook.add_worksheet('Charts')

                excess_start_row = 0
                lower_start_row = excess_start_row + (len(dataExcess) + 2 if dataExcess else 0)
                chart_positions = ['E1', f'E{lower_start_row + 10}']

                def create_chart(df, start_row, position, color, label):
                    if df.empty:
                        self.log.log(logging.INFO, f"No hay datos para graficar en {label}.")
                        return

                    chart = workbook.add_chart({'type': 'column'})
                    chart.add_series({
                        'name': f'Data Consumption (KB) - {label}',
                        'categories': ['Charts', start_row + 1, 0, start_row + len(df), 0],
                        'values': ['Charts', start_row + 1, 1, start_row + len(df), 1],
                        'fill': {'color': color}
                    })
                    chart.set_x_axis({'name': 'Id SIM'})
                    chart.set_y_axis({'name': 'Consumption (KB)'})
                    worksheet_charts.insert_chart(position, chart)

                # Inicializar los DataFrames para evitar errores
                df_excess = pd.DataFrame()
                df_lower = pd.DataFrame()

                if dataExcess and isinstance(dataExcess, list) and len(dataExcess) > 0:
                    df_excess = pd.DataFrame(dataExcess)
                    df_excess.rename(columns={
                        "Id": "Id SIM",
                        "Kilobytes (KB)": "Consumption (KB)",
                        "limit": "Excess Consumption Limit (KB)"
                    }, inplace=True)
                    df_excess.to_excel(writer, index=False, sheet_name='Charts', startrow=excess_start_row, startcol=0)
                    create_chart(df_excess, excess_start_row, chart_positions[0], '#7CFC00', 'Excess Data')

                if dataLower and isinstance(dataLower, list) and len(dataLower) > 0:
                    
                    df_lower = pd.DataFrame(dataLower)
                    df_lower.rename(columns={
                        "Id": "Id SIM",
                        "Kilobytes (KB)": "Lower Data Consumption (KB)",
                        "limit": "Lower Consumption Limit (KB)"
                    }, inplace=True)
                    df_lower.to_excel(writer, index=False, sheet_name='Charts', startrow=lower_start_row, startcol=0)
                    if dataExcess and isinstance(dataExcess, list) and len(dataExcess) > 0:

                        create_chart(df_lower, lower_start_row, chart_positions[1], '#FF5733', 'Lower Data')
                    else:
                        create_chart(df_lower, lower_start_row, chart_positions[0], '#FF5733', 'Lower Data')

                # Ajustar el ancho de las columnas
                worksheet_charts = writer.sheets['Charts']
                for df, start_row in [(df_excess, excess_start_row), (df_lower, lower_start_row)]:
                    if not df.empty:
                        for idx, col in enumerate(df.columns):
                            max_length = max(df[col].astype(str).apply(len).max(), len(col))
                            worksheet_charts.set_column(idx, idx, max_length + 2)

            output.seek(0)
            return output

        except Exception as e:
            self.log.log(logging.ERROR, f"Error al generar el archivo Excel: {e}")
            raise
