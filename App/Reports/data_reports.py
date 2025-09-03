from dataclasses import dataclass, field
import logging
from typing import Any
import datetime
import aiohttp
import asyncio

from App.Utils.logger import Logger

@dataclass
class DataReport:
    time_zone: str
    headers: dict
    URL_ENDPOIND: str
    session: Any = field(default=None)
    day_prior_to_current_date: datetime.datetime = field(default_factory=lambda: datetime.datetime.now() - datetime.timedelta(days=1))
    total_list: list = field(default_factory=list)
    retries: int = field(default=20)
    exist_next_page: bool = field(default=True)
    log: Logger = field(default_factory=lambda: Logger("app.log", logging.INFO))

    async def __fetch_data_usage(self) -> list:
        """
        Fetches usage data from the API endpoint.
        """
        endpoint = f"{self.URL_ENDPOIND}/usage?filter=time:{self.day_prior_to_current_date}"
        while self.exist_next_page:
            try:
                async with self.session.get(endpoint, headers=self.headers) as response:
                    response.raise_for_status()
                    response_dict = await response.json()
                    status_page = response_dict.get("pagination", {})
                    self.total_list.extend(response_dict.get("usage", []))
                    self.exist_next_page = status_page.get("has_more", False)

                    if self.exist_next_page:
                        endpoint = f"{self.URL_ENDPOIND}/usage?next_page={status_page.get('next_page')}&filter=time:{self.day_prior_to_current_date}"
                    else:
                        return self.total_list
            except aiohttp.ClientError as e:
                self.log.log(logging.ERROR, f"Error en la solicitud: {e}. Reintentando...")
                await asyncio.sleep(2)
                self.retries -= 1
                if self.retries == 0:
                    self.log.log(logging.ERROR, "Número máximo de reintentos alcanzados")
                    return self.total_list

    async def __process_usage_data(self, usage_list: list) -> list:
        """
        Calcula el consumo total diario por SIM.
        """
        bytes_per_sim = {}
        for usage in usage_list:
            sim_id = usage["sim_id"]
            bytes_used = usage["bytes"]
            bytes_per_sim[sim_id] = bytes_per_sim.get(sim_id, 0) + bytes_used

        # Convertimos a KB
        result = [
            {"Id": sim_id, "Kilobytes (KB)": round(float(bytes_used)/1000, 3)}
            for sim_id, bytes_used in bytes_per_sim.items()
        ]
        return result

    async def get_report(self):
        """
        Obtiene el reporte diario total de consumo por SIM.
        """
        try:
            async with aiohttp.ClientSession() as session:
                self.session = session
                information_usage = await self.__fetch_data_usage()
                if not information_usage:
                    return []

                # Eliminamos duplicados
                unique_usage = []
                for i in information_usage:
                    if i not in unique_usage:
                        unique_usage.append(i)

                daily_usage = await self.__process_usage_data(unique_usage)
                return daily_usage
        except Exception as e:
            self.log.log(logging.ERROR, str(e))
            return []
