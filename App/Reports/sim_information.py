import logging
import aiohttp
import asyncio
from dataclasses import dataclass, field
from App.Utils.logger import Logger

@dataclass 
class Sim:
    url: str
    id_sims: list
    headers: dict
    log: Logger = field(default_factory=lambda: Logger("app.log", logging.INFO))
    retries: int = field(default=3)

    async def get_label(self):
        try:
            if self.id_sims==None or self.id_sims ==[]:
                return []
            async with aiohttp.ClientSession() as session:
                try:
                    for i in self.id_sims:
                        endpoint = f"{self.url}/sims/find?search={i['Id']}"  # Usamos i['id'] en lugar de i.get('id')
                        async with session.get(endpoint, headers=self.headers) as response:
                            response.raise_for_status()
                            response_dic = await response.json()


                            if response_dic:  # Asegurarse de que la lista no esté vacía
                                label = response_dic[0]["label"]  # Obtener el label del primer diccionario en la lista
                                # activated=response_dic[0]["activated"]
                                # i["Activated"]=activated
                                i["Label"] = label  # Agregar la nueva clave a i}
                except aiohttp.ClientError as e:
                    self.log.log(logging.ERROR, f"Error en la solicitud: {e}. Reintentando...")
                    await asyncio.sleep(2)
                    self.retries -= 1
                    if self.retries == 0:
                        self.log.log(logging.ERROR, "Número máximo de reintentos alcanzados")
                        return self.id_sims  # Retorna lo que se haya recopilado hasta ahora
            # print(self.id_sims)
            return self.id_sims  # Devolver la lista con la clave adicional

        except aiohttp.ClientError as e:
                    self.log.log(logging.ERROR, f"Error en la solicitud: {e}. Reintentando...")
                    await asyncio.sleep(2)
                    self.retries -= 1
                    if self.retries == 0:
                        self.log.log(logging.ERROR, "Número máximo de reintentos alcanzados")
                        return self.id_sims  # Retorna lo que se haya recopilado hasta ahora       

