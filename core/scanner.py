import os
import hashlib

def calculate_hash(path):
    sha256 = hashlib.sha256()

    try:
        with open(path, "rb") as file:
            for chunk in iter(
                lambda: file.read(1024 * 1024), b""
            ):
                sha256.update(chunk)

        return sha256.hexdigest()

    except (OSError, PermissionError):
        return None


def scan_folder(folder):
    results = []

    for root, dirs, files in os.walk(folder):
        for name in files:
            path = os.path.join(root, name)

            file_hash = calculate_hash(path)

            if file_hash:
                results.append({
                    "file": path,
                    "sha256": file_hash
                })

    return results