from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pricing-cli")
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=10)
    return parser
