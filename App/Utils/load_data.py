from dataclasses import dataclass, field
from dotenv import load_dotenv
import os

@dataclass
class LoadData:
    URL_ENDPOIND: str = field(default='')
    TIME_ZONE: str = field(default="")
    UMBRAL: int = field(default=0)
    UMBRAL_LOWER:int=field(default=0)
    HOUR: int = field(default=8)
    MINUTE: int = field(default=0)
    SECOND: int = field(default=0)
    MILLISECONDS: int = field(default=0)
    API_KEY:str=field(default="")
    EMAIL_RECIPIENTS:str=field(default="")
    def __post_init__(self):
        load_dotenv()

        self.URL_ENDPOIND = os.getenv("URL", self.URL_ENDPOIND)
        self.TIME_ZONE = os.getenv("TIME_ZONE", self.TIME_ZONE)
        
        self.UMBRAL = self._get_int_from_env("UMBRAL", self.UMBRAL)
        self.UMBRAL_LOWER = self._get_int_from_env("UMBRAL_LOWER", self.UMBRAL_LOWER)

        self.HOUR = self._get_int_from_env("HOUR", self.HOUR)
        self.MINUTE = self._get_int_from_env("MINUTE", self.MINUTE)
        self.SECOND = self._get_int_from_env("SECOND", self.SECOND)
        self.MILLISECONDS = self._get_int_from_env("MILLISECONDS", self.MILLISECONDS)
        self.API_KEY=os.getenv("API_KEY", self.API_KEY)
        self.EMAIL_RECIPIENTS=os.getenv("EMAIL_RECIPIENTS",self.EMAIL_RECIPIENTS)
       
    def _get_int_from_env(self, key: str, default: int) -> int:
        value = os.getenv(key)
        if value is not None:
            try:
                return int(value)
            except ValueError:
                print(f"Advertencia: {key} no es un valor entero válido. Usando valor por defecto.")
        return default
