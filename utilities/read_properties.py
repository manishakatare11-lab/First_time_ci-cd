
import configparser
import os
import logging
from pathlib import Path


# ----------------------------------------------------------
# PROJECT CONFIGURATION
# ----------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_PATH = BASE_DIR / "config.ini"

config = configparser.RawConfigParser()

# Local config.ini load
if CONFIG_PATH.exists():

    config.read(CONFIG_PATH)

    logging.info("Local config.ini loaded successfully")

else:

    logging.info(
        "config.ini not found. Using environment variables."
    )


# ----------------------------------------------------------
# CONFIGURATION READER
# ----------------------------------------------------------

class Read_Config:

    SECTION = "admin login info"

    @staticmethod
    def get_value(env_key, config_key, required=True):

        # 1. First priority: GitHub Actions / Environment Variables
        value = os.getenv(env_key)

        if value:
            return value.strip()

        # 2. Second priority: Local config.ini
        if config.has_option(Read_Config.SECTION, config_key):

            value = config.get(
                Read_Config.SECTION,
                config_key
            )

            if value:
                return value.strip()

        # 3. Missing configuration handling
        if required:

            raise ValueError(
                f"Configuration missing: {env_key}. "
                f"Set environment variable or add "
                f"'{config_key}' in config.ini."
            )

        return None

    @staticmethod
    def get_admin_page_url():

        return Read_Config.get_value(
            "APP_URL",
            "admin_page_url"
        )

    @staticmethod
    def get_username():

        return Read_Config.get_value(
            "ADMIN_USERNAME",
            "username"
        )

    @staticmethod
    def get_password():

        return Read_Config.get_value(
            "ADMIN_PASSWORD",
            "password"
        )

    @staticmethod
    def get_invalid_login():

        return Read_Config.get_value(
            "INVALID_PASSWORD",
            "invalid_password"
        )
