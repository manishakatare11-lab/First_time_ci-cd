
import logging
import os

class Log_Maker:

    @staticmethod
    def log_gen():

        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        log_dir = os.path.join(project_root, "Logs")

        os.makedirs(log_dir, exist_ok=True)

        log_file = os.path.join(log_dir, "nopcommerce.log")

        logging.basicConfig(
            filename=log_file,
            format='%(asctime)s:%(levelname)s:%(message)s',
            level=logging.INFO,
            force=True
        )

        logger = logging.getLogger()

        return logger
