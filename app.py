import asyncio
from datetime import datetime, timedelta
import logging
from App.Reports.sim_information import Sim
from App.Utils.email import ReportMailer
from App.Utils.load_data import LoadData
import pytz
from App.Reports.data_reports import DataReport
from App.Utils.logger import Logger

LOAD_DATA = LoadData()
COLOMBIA_TZ = pytz.timezone(LOAD_DATA.TIME_ZONE)
log = Logger("app.log", logging.INFO)  # Usa el mismo archivo de log

def get_reports():
    try:
        LOAD_DATA = LoadData()
        
        current_date = datetime.now(pytz.timezone(LOAD_DATA.TIME_ZONE))
        day_prior = current_date - timedelta(days=1)
        day_prior_to_current_date = day_prior.strftime("%Y-%m-%d")

        headers = {
            "Authorization": LOAD_DATA.API_KEY
        }

        # Crear DataReport sin UMBRAL
        data_report = DataReport(
            time_zone=LOAD_DATA.TIME_ZONE,
            headers=headers,
            URL_ENDPOIND=LOAD_DATA.URL_ENDPOIND,
            day_prior_to_current_date=day_prior_to_current_date
        )

        # Obtener consumo diario total
        list_sims = asyncio.run(data_report.get_report())

        # Obtener etiquetas de SIMs
        label_sim = Sim(
            LOAD_DATA.URL_ENDPOIND,
            list_sims,
            headers={"Authorization": LOAD_DATA.API_KEY}
        )
        list_total = asyncio.run(label_sim.get_label())

        # Configurar mail
        mailer = ReportMailer(date_minus_one_day=day_prior_to_current_date)
        recipients = LOAD_DATA.EMAIL_RECIPIENTS.split(",") if LOAD_DATA.EMAIL_RECIPIENTS else []
        subject = f'Reporte del Consumo de Datos - {day_prior_to_current_date}'

        if list_total:
            # Ya no se filtra por límites
            excel_memoria = mailer.generate_excel_in_memory(list_total, [])
            mailer.send_email(recipients, subject, excel_file=excel_memoria)

        return list_total

    except Exception as e:
        log.log(logging.ERROR, f"Error a la hora de crear el reporte: {e}")

if __name__ == "__main__":
    get_reports()
