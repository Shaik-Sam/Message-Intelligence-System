import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--messages", required=True)
    parser.add_argument("--mandatory-ids", required=True)
    parser.add_argument("--output-dir", default="outputs")
    args = parser.parse_args()

    result = run_pipeline(args.messages, args.mandatory_ids, args.output_dir)
    print(result["summary"])


if __name__ == "__main__":
    main()
