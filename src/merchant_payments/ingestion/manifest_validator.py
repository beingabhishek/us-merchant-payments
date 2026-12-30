import hashlib
import json
import sys

from pathlib import Path
SRC_DIR = Path.cwd() / ".." / ".." 
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0,str(SRC_DIR))

from merchant_payments.common.exception_handler import ManifestValidationError

class ManifestValidator:
    REQUIRED_FIELDS = {
        "source_system",
        "file_name",
        "business_date",
        "record_count",
        "schema_version",
        "checksum_algorithm",
        "checksum",
        "status"
    }

    @staticmethod
    def calculate_checksum(file_path):
        sha256 = hashlib.sha256()
    
        with open(file_path,"rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024),b""):
                sha256.update(chunk)
            return sha256.hexdigest()
    
    def validate(self,manifest_path,source_file_path,actual_record_count):
        with open(manifest_path,"r",encoding="utf-8") as file:

            manifest = json.load(file)

            missing_fields = self.REQUIRED_FIELDS - set(manifest)

            if missing_fields:
                raise ManifestValidationError(f"Missing fields: {missing_fields}")

            if manifest["status"] != "READY":
                raise ManifestValidationError(f"Source Delivery file is not ready")

            if manifest["file_name"] != Path(source_file_path).name:
                raise ManifestValidationError(f"Source filename mismatch")

            if manifest["record_count"] != actual_record_count:
                raise ManifestValidationError(f"Source Delivery file record count does not match")

            if manifest["checksum_algorithm"] != "SHA256":
                raise ManifestValidationError("unsupported checksum algorithm")

            actual_checksum = self.calculate_checksum(source_file_path)

            if actual_checksum != manifest["checksum"]:
                raise ManifestValidationError(f"Source Delivery file checksum does not match")
            return manifest