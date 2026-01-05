# src/logger.py
import logging
import sys

def get_logger(name: str) -> logging.Logger:
    """
    Tworzy i zwraca loggera o podanej nazwie.
    Jeśli logger nie ma jeszcze skonfigurowanych handlerów, dodaje StreamHandler z formatowaniem.
    """
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        logger.setLevel(logging.DEBUG)
        # Handler wypisujący komunikaty do konsoli
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        # Opcjonalnie można dodać FileHandler, aby zapisywać logi do pliku:
        # file_handler = logging.FileHandler("app.log")
        # file_handler.setLevel(logging.INFO)
        # file_handler.setFormatter(formatter)
        # logger.addHandler(file_handler)
    return logger
