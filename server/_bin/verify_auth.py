#!/usr/bin/env python3
import argparse


def parse_payload(text):
    fields = {}
    parts = [p.strip() for p in text.split(";") if p.strip()]
    for part in parts:
        if "=" not in part:
            continue
        k, v = part.split("=", 1)
        fields[k.strip()] = v.strip()
    return fields


def main():
    parser = argparse.ArgumentParser(description="Verify structured authentication token.")
    parser.add_argument("--input", required=True, help="Recovered auth file")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        recovered = f.read().strip()

    fields = parse_payload(recovered)

    issuer = fields.get("ISSUER", "")
    content_type = fields.get("TYPE", "")
    date = fields.get("DATE", "")
    status = fields.get("STATUS", "")

    valid = True

    if issuer != "PTIT":
        valid = False
    if content_type != "BULLETIN":
        valid = False
    if len(date) != 8 or not date.isdigit():
        valid = False
    if status != "VALID":
        valid = False

    print("Recovered payload : %s" % recovered)
    print("ISSUER            : %s" % issuer)
    print("TYPE              : %s" % content_type)
    print("DATE              : %s" % date)
    print("STATUS            : %s" % status)

    if valid:
        print("AUTH RESULT       : VALID")
    else:
        print("AUTH RESULT       : INVALID")


if __name__ == "__main__":
    main()
