# app/config_loader.py

import yaml

def load_config(path: str = "app/config.yaml"):
    with open(path, "r") as f:
        config = yaml.safe_load(f)
    return config
