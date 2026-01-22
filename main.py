import yaml
from core.executor import run_parallel
from reports.generate_report import generate_report


def main():
    # Loading servers info
    with open("inventory/servers.yaml") as f:
        inventory = yaml.safe_load(f)

    # Loading settings info
    with open("config/settings.yaml") as f:
        settings = yaml.safe_load(f)

    results = run_parallel(inventory["servers"], settings)
    generate_report()


if __name__ == "__main__":
    main()