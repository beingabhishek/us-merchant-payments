import logging
import sys
import time

def get_logger( name="merchant_master",run_id="NA",dataset="NA",env="NA",level="INFO"):

    logger = logging.getLogger(name)
    logger.setLevel(level.upper())
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)

        formatter = logging.Formatter("%(asctime)sZ | %(levelname)s | %(env)s | %(dataset)s | %(run_id)s | %(message)s")

        formatter.converter = time.gmtime()

        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logging.LoggerAdapter(logger,{"env": env , "dataset":dataset, "run_id": run_id})

