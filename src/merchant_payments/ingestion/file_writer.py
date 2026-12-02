import sys
from pathlib import Path
SRC_DIR = Path.cwd() / ".." / ".." 
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0,str(SRC_DIR))
from merchant_payments.common.exception_handler import TargetWriteError

class FileWriter:
    SUPPORTED_FORMATS = {"csv","json","parquet","text"}

    def __init__(self,logger,dry_run=False):
        self.logger = logger
        self.dry_run = dry_run

    def write(self,df,target_path,file_format,mode="errorifexists",options=None,single_file=False):

        if file_format  not in self.SUPPORTED_FORMATS:
            raise TargetWriteError(f"Unsupported fileformat {file_format}")

        if self.dry_run:
            self.logger.info(f"DRY_RUN: {file_format} file")
            return
        try: 
            if single_file:
                df = df.coalesce(1)

            df.write.format(file_format).mode(mode).options(**(options or {})).save(target_path)

            self.logger.info(f"Source File writing completed")

        except Exception as e:
            raise TargetWriteError("File writing Failed") from e

    