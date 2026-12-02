from pyspark.sql import functions as f
from pyspark.sql.types import StringType
from pathlib import Path
import sys
SRC_DIR = Path.cwd() / ".." / ".."
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0,str(SRC_DIR))

from merchant_payments.common.exception_handler import (
    DataQualityError 
)


class DataQualityValidator:
    def __init__(self,logger):
        self.logger = logger,

    def validate(self,df,dataset_config):
        quality = dataset_config["quality"]
        mandatory_columns = set(quality.get("mandatory_columns",[]))

        mandatory_columns.update(column["name"] for column in dataset_config["schema"] if not column["nullable"])

        allowed_values = quality.get("allowed_values",{})


        required_columns = mandatory_columns | set(allowed_values)

        missing_columns = required_columns - set(df.columns)

        if missing_columns:
            raise DataQualityError(f"Missing columns: {missing_columns}")

        rules = []


        for columns in sorted(mandatory_columns):
            invalid = F.col(column).isNull()

            if isistance(df.schema[column].datatype , StringType):
                invalid = invalid - (F.trim(F.col(column)) == "")

            rules.append(F.when(invalid,F.lit(f"MANDATORY_{column}")))

            for column, values in allowed_values.items():

                invalid = (F.col(column).isNotNull() & ~F.col(column).isin(values))



                rules.append(F.when(invalid,F.lit(f"INVALID_{columns}")))

        if rules:

            validated_df = df.withColumn(
                "reject_reasons",
                F.filter(
                    F.array(*rules),
                    lambda reason: reason.isNotNull()
                )
            )

        else:

            validated_df = df.withColumn(
                "reject_reasons",
                F.array().cast("array<string>")
            )

        valid_df = validated_df.filter(
            F.size("reject_reasons") == 0
        ).drop("reject_reasons")

        rejected_df = validated_df.filter(
            F.size("reject_reasons") > 0
        )

        return valid_df, rejected_df
    
    @staticmethod
    def validate_threshold(
        source_count,
        rejected_count,
        threshold_pct
    ):

        if not 0 <= threshold_pct <= 100:

            raise ValueError(
                "Invalid rejection threshold"
            )

        reject_pct = (
            rejected_count / source_count * 100
            if source_count > 0
            else 0.0
        )

        if reject_pct > threshold_pct:

            raise DataQualityError(
                f"Reject percentage {reject_pct:.2f}% "
                f"exceeds threshold {threshold_pct}%"
            )

        return reject_pct