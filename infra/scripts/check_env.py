import argparse
import getpass
import os
from pathlib import Path

OPERATION_ALL = "all"
OPERATION_COMPARE = "compare"

VAR_DEFAULT_VALUE_MAP = {
    "__USER_NAME__": os.environ.get("USER", getpass.getuser()),
}


def parse_file(path):
    vars = {}
    if path.exists():
        with path.open() as f:
            for line in f:
                line = line.strip()
                if line.startswith("#") or not line or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                vars[key] = value if value not in [f"__{key}__", "\n"] else ""
    return vars


def write_file(path, vars):
    with path.open("w") as f:
        for key, value in vars.items():
            f.write(f"{key}={value}\n")


def update_file(template_path, path):
    template_vars = parse_file(template_path)
    vars = parse_file(path)

    for key, value in template_vars.items():
        if key not in vars:
            vars[key] = value
    write_file(path, vars)

    vars = parse_file(path)
    for key, value in vars.items():
        for k, v in VAR_DEFAULT_VALUE_MAP.items():
            vars[key] = vars[key].replace(k, v)
    write_file(path, vars)


def compare_file(template_path, path, operation):
    template_vars = parse_file(template_path)
    vars = parse_file(path)

    if operation == OPERATION_COMPARE:
        diff_var_list = list(set(list(template_vars)) - set(list(vars)))
        if diff_var_list:
            print(
                f"[WARNING] Some of the variables present in the template file: {template_path} are not present in your env file: {path}.\n"
            )
            for var in diff_var_list:
                print(f"{var}\n")
            raise Exception
    else:
        for var in [key for key, value in vars.items() if not value]:
            print(f"[WARNING] No value has been assigned to the variable {var} in the {path}.\n")


def main():
    parser = argparse.ArgumentParser(description="Manage env files")
    parser.add_argument("template_path", type=Path, help="Path to the .env template file")
    parser.add_argument("path", type=Path, help="Path to the .env file")
    parser.add_argument(
        "operation",
        choices=[OPERATION_ALL, OPERATION_COMPARE],
        default=OPERATION_ALL,
        nargs="?",
    )
    arguments = parser.parse_args()

    if not arguments.template_path.exists():
        print(".env template file doesn't exist")
        raise Exception

    if arguments.operation == OPERATION_COMPARE and not arguments.path.exists():
        print(".env file doesn't exist")
        raise Exception

    if arguments.operation == OPERATION_ALL:
        update_file(arguments.template_path, arguments.path)
    compare_file(arguments.template_path, arguments.path, arguments.operation)


if __name__ == "__main__":
    main()
