from merchant_payments.common.schema_builder import build_schema
from merchant_payments.common.exception_handler import SourceFileError , SchemaValidationError

class FileReader:   
    SUPPORTED_FORMATS = {
        "csv","json","parquet","text"
    }

    def __init__(self,spark,logger):
        self.spark = spark
        self.logger = logger


    def read(self,dataset_config,source_path):

        source = dataset_config["source"]
        file_format = source["file_format"]
        read_options = source.get("read_options",{})
        file_pattern = source.get("file_pattern")

        if file_format not in self.SUPPORTED_FORMATS:
            raise SourceFileError(f"Unsupported format: {file_format}")

        try:
            self.logger.info(f"Reading {file_format} source")

            reader = self.spark.read.format(file_format).options(**read_options)

            if file_pattern:
                reader = reader.option("pathGlobFilter",file_pattern)


            if file_format in {"csv","json"}:

                schema = build_schema(dataset_config["schema"])

                reader = reader.schema(schema)

                df = reader.load(source_path)

                return df

            if file_format == "parquet":

                df = reader.load(source_path)

                self.validate_schema(df,dataset_config)

                return df

            df = reader.load(source_path)

            return df

        except SchemaValidationError:
            raise
        except Exception as error:
            raise SourceFileError("Unable to read source format") from error

    @staticmethod

    def validate_schema(df,dataset_config):

        expected_schema = build_schema(dataset_config["schema"])

        expected = {field.name: field.dataType for field in expected_schema.fields}

        actual = {field.name: field.dataType
                for field in df.schema.fields
                  }
        if expected != actual:
            raise SchemaValidationError("Source schema does not match configured schema")
