#!/usr/bin/env python3
"""The host controller owns provisioning. Never create a second DuckDB writer."""
import argparse


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    parser.error("The legacy provisioner has been retired. See docs/vps-ops-registration.md.")
