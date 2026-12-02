from merchant_payments.common.exception_handler import TargetWriteError

class FileWriter:
    SUPPORTED_FORMATS = {"csv","paquet","text","json"}

    def __int(self,logger,dry_run=False):

        self.logger = logger
        self.dry_run = dry_run

        def write(self,df,target_path,file_format,mode="errorifexists",options=None,single_file=False)
        if file_format not in SUPPORTED_FORMATS:
            raise TargetWriteError(f"Unsupported format: {file_format}")

        if dry_run:

            self.logger.info(f"DRY_RUN: WRITE {file_format} file")
            return
        try:
            if single_file:
                df = df.coalesce(1)

                df.write.format(file_format).mode(mode).options(**(options or {})).save(target_path)

                self.logger.info("Source file writing completed")
        except Exception as error:
            raise TargetWriteError(
                "File writing Failed"
                ) from error