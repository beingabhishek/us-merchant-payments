import re
from pyspark.sql.types import (StructType,StructField,StringType,IntegerType,LongType,DoubleType,BooleanType,DateType,TimestampType,DecimalType)

TYPE_MAPPING = {
    "string": StringType,
    "integer": IntegerType,
    "long": LongType,
    "double": DoubleType,
    "boolean": BooleanType,
    "date": DateType,
    "timestamp": TimestampType
}
def resolve_data_type(data_type):
    data_type = data_type.strip().lower()

    if data_type in TYPE_MAPPING:
        return TYPE_MAPPING[data_type]()
    decimal_match = re.fullmatch(r"decimal\((\d+),\s*(\d+)\)",data_type)


    if decimal_match: 
        precision = int(decimal_match.group(1))
        scale = int(decimal_match.group(2))

        if not 0 <= scale <= precision <= 38:
            raise ValueError(f"Invalid decimal scale: {scale}. Scale must be between 0 and precision ({precision}).")
        
        if precision == 0:
            raise ValueError("Decimal precision must be in Positive")
        return DecimalType(precision, scale)


def build_schema(schema_config):
    fields = []
    seen_columns = set()

    for column in schema_config:
        column_name = column["name"]

        if column_name.lower() in seen_columns:
            raise ValueError(f"Duplicate Columne {column_name}")
        seen_columns.add(column_name.lower())

        fields.append(StructField(name=column_name,dataType= resolve_data_type(column["type"]),nullable=column["nullable"]))

    return StructType(fields)