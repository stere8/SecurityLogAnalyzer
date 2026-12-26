import csv
import re
import datetime
import ipaddress


def read_csv(path):
    required_heads = {"timestamp", "source_ip", "username", "outcome"}
    good_data = []
    bad_data = []
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        csv_header = reader.fieldnames
        if csv_header is None:
            raise ValueError("The header of the csv are empty")
        else:
            csv_header_set = set(csv_header)
            missing = required_heads - csv_header_set
            if len(missing) > 0:
                raise ValueError(f"Missing header(s) {missing}")

        for data in reader:
            missing_fields = check_for_missing_fields(data)
            if not check_no_additional_data(data):
                bad_data.append(
                    {
                        "line_number": reader.line_num,
                        "reason": "This line contains additional data",
                    }
                )
            elif len(missing_fields) > 0:
                bad_data.append(
                    {
                        "line_number": reader.line_num,
                        "reason": f"Missing Fields : {missing_fields}",
                    }
                )
            elif not check_username(data):
                bad_data.append(
                    {"line_number": reader.line_num, "reason": "Username is blank"}
                )
            elif not check_timestamp(data):
                bad_data.append(
                    {
                        "line_number": reader.line_num,
                        "reason": "Timestamp is blank or errored",
                    }
                )
            elif not check_source_ip(data):
                bad_data.append(
                    {
                        "line_number": reader.line_num,
                        "reason": "Source IP is invalid or blank",
                    }
                )
            elif not check_outcome(data):
                bad_data.append(
                    {
                        "line_number": reader.line_num,
                        "reason": "Outcome is invalid or blank",
                    }
                )
            else:
                good_data.append(data)

    good_data.sort(key=lambda datum: datum["timestamp"])

    return good_data, bad_data


def check_for_missing_fields(row):
    missing_fields = []
    for key, value in row.items():
        if value is None:
            missing_fields.append(key)
    return missing_fields


def check_username(input):
    username = input.get("username")
    if username is not None and username.strip() != "":
        return True
    else:
        return False


def check_timestamp(input):
    timestamp = input.get("timestamp")
    if timestamp is not None and timestamp.strip() != "":
        match = re.fullmatch(
            "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", timestamp
        )
        if match is not None:
            try:
                datetime.datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")
                return True
            except ValueError:
                return False
        else:
            return False
    else:
        return False


def check_source_ip(input):
    ip_address = input.get("source_ip")
    if ip_address is not None and ip_address.strip() != "":
        try:
            ipaddress.ip_address(ip_address)
            return True
        except ValueError:
            return False
    else:
        return False


def check_outcome(input):
    outcome = input.get("outcome")
    if outcome is not None and outcome.strip() != "":
        if outcome == "success" or outcome == "failure":
            return True
    return False


def check_no_additional_data(input):
    additional_data = input.get(None)
    if additional_data is None:
        return True
    return False


if __name__ == "__main__":
    try:

        paths = [
            "auth_test_valid_long.csv",
            "auth_test_usernames_long.csv",
            "auth_test_header_only.csv",
            "auth_test_empty.csv",
            "auth_test_missing_outcome_long.csv",
        ]
        for path in paths:
            print(
                f"Doing {path}..................................................................................................................."
            )
            try:
                right_data, wrong_data = read_csv(f"examples/{path}")
                print(f"Good data {right_data}")
                print(
                    ".................................................................................................................................."
                )
                print(f"Wrong data {wrong_data}")
            except FileNotFoundError as fileError:
                print(f"File Not found Error :{fileError}")
            except ValueError as ve:
                print(f"Value Error : {ve}")

            print(
                "------------------------------------------------------------------------------------------------------------------------------------"
            )

    except FileNotFoundError as fileError:
        print(f"File Not found Error :{fileError}")
    except ValueError as ve:
        print(f"Value Error : {ve}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        print(f"Error type: {type(e).__name__}")
