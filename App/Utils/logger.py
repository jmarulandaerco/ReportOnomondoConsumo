from dataclasses import dataclass, field
import logging
import os

@dataclass
class Logger:
    log_file: str = "app.log"
    level: int = logging.INFO
    logger: logging.Logger = field(init=False, default_factory=lambda: logging.getLogger(__name__))

    def __post_init__(self):
        self.logger.setLevel(self.level)

        if not os.path.exists(self.log_file):
            open(self.log_file, 'w').close()

        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        # Verificar si el FileHandler ya está agregado
        if not any(isinstance(handler, logging.FileHandler) for handler in self.logger.handlers):
            file_handler = logging.FileHandler(self.log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

        # Verificar si el StreamHandler ya está agregado
        if not any(isinstance(handler, logging.StreamHandler) for handler in self.logger.handlers):
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)

    def log(self, level: int, message: str):
        if level == logging.DEBUG:
            self.logger.debug(message)
        elif level == logging.INFO:
            self.logger.info(message)
        elif level == logging.WARNING:
            self.logger.warning(message)
        elif level == logging.ERROR:
            self.logger.error(message)
        elif level == logging.CRITICAL:
            self.logger.critical(message)
