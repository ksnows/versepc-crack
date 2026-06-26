#!/usr/bin/env python3

import argparse
import hashlib
import hmac
import json
import os
import platform
import socket
import subprocess
import sys

SECRET = "VersePC$ecureK3y#2026@Activation!Gen"
DEFAULT_HASH_LEN = 12
VERSIONS = ["1.3.0", "1.3.1", "1.3.2", "1.3.3", "1.0.0", "1.0.1"]


def _first_mac_address():
    try:
        output = subprocess.check_output(["ifconfig"], text=True, stderr=subprocess.DEVNULL)
    except Exception:
        return None

    for line in output.splitlines():
        line = line.strip()
        if "ether " in line:
            mac = line.split("ether ", 1)[1].split()[0].lower()
            if mac != "00:00:00:00:00:00":
                return mac
    return None


def get_machine_id(
    hostname=None,
    arch=None,
    platform_name=None,
    cpu_model=None,
    totalmem=None,
    macs=None,
):
    parts = []
    try:
        parts.append(hostname or socket.gethostname())
    except Exception:
        pass
    try:
        parts.append(arch or platform.machine())
    except Exception:
        pass
    try:
        parts.append(platform_name or platform.system().lower())
    except Exception:
        pass
    try:
        parts.append(cpu_model or platform.processor())
    except Exception:
        pass
    try:
        if totalmem is not None:
            parts.append(str(totalmem))
        else:
            parts.append(str(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")))
    except Exception:
        pass
    try:
        if macs:
            for mac in macs:
                if mac and mac != "00:00:00:00:00:00":
                    parts.append(mac)
                    break
        else:
            mac = _first_mac_address()
            if mac:
                parts.append(mac)
    except Exception:
        pass

    raw = "|".join(parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest().upper()[:16]


def _hmac_sha256(key, message):
    return hmac.new(key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest().upper()


def generate_activation_code(machine_id, type_, version=None, hash_len=DEFAULT_HASH_LEN):
    if not machine_id or not type_:
        raise ValueError("machineId and type are required")

    type_ = type_.lower()
    if type_ not in ("permanent", "single"):
        raise ValueError('type must be "permanent" or "single"')

    if type_ == "permanent":
        message = f"{machine_id}|PERM"
        prefix = "VP"
        third_part = machine_id
    else:
        if not version:
            version = VERSIONS[-1]
        if version not in VERSIONS:
            raise ValueError(f"Invalid version. Allowed: {', '.join(VERSIONS)}")
        message = f"{machine_id}|SINGLE|{version}"
        prefix = "VS"
        third_part = version

    full_hash = _hmac_sha256(SECRET, message)
    truncated_hash = full_hash[:hash_len]
    code = f"{prefix}-{truncated_hash}"
    if third_part:
        code += f"-{third_part}"

    result = {
        "code": code,
        "machineId": machine_id,
        "type": type_,
        "hashLength": hash_len,
    }
    if type_ == "single":
        result["version"] = version
    return result


def parse_args(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--auto" in argv:
        argv.remove("--auto")
        type_ = next((a for a in argv if a in ("permanent", "single")), "permanent")
        version = next((a for a in argv if a in VERSIONS), None)
        hash_len = next((int(a) for a in argv if a.isdigit()), DEFAULT_HASH_LEN)
        return {"auto": True, "type": type_, "version": version, "hash_len": hash_len}

    if len(argv) >= 2:
        machine_id, type_ = argv[0], argv[1]
        version = argv[2] if len(argv) >= 3 else None
        hash_len = int(argv[3]) if len(argv) >= 4 else DEFAULT_HASH_LEN
        return {
            "auto": False,
            "machine_id": machine_id,
            "type": type_,
            "version": version,
            "hash_len": hash_len,
        }

    return {"auto": False}


def main(argv=None):
    args = parse_args(argv)
    if args.get("auto"):
        machine_id = get_machine_id()
        print("Current Machine ID:", machine_id)
        result = generate_activation_code(
            machine_id,
            args["type"],
            args["version"],
            args["hash_len"],
        )
        print("Generated:", json.dumps(result, ensure_ascii=False))
        return 0

    if "machine_id" in args:
        try:
            print(json.dumps(
                generate_activation_code(
                    args["machine_id"],
                    args["type"],
                    args["version"],
                    args["hash_len"],
                ),
                indent=2,
                ensure_ascii=False,
            ))
            return 0
        except Exception as e:
            print("Error:", str(e), file=sys.stderr)
            return 1

    print("Usage:")
    print("  python3 keygen.py <machineId> permanent|single [version] [hashLen]")
    print("  python3 keygen.py --auto [permanent|single] [version] [hashLen]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
