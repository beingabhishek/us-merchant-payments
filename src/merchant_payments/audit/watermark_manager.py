from datetime import timedelta
class WatermarkManager:
    def __init__(self,spark,table_name,logger,dry_run=False):
        self.spark = spark
        self.table_name = table_name
        self.logger = logger
        self.dry_run = dry_run
    
    def get_watermark(self,dataset,env):
        statement = """
        SELECT watermark_value FROM IDENTIFIER(:table_name) WHERE environment = :env
        AND dataset = :dataset
        """

        rows = self.spark.sql(statement,args={"table_name":self.table_name,"env":env,"dataset":dataset}).take(2)

        if len(rows) > 1:
            raise RuntimeError("Duplicate watermark control record")

        return rows[0]["watermark_value"] if rows else None
    
    def get_start_timestamp(self,dataset,env,lookback_minutes=60):
        watermark = self.get_watermark(dataset,env)

        if watermark is None:
            return None
        return watermark - timedelta(minutes=lookback_minutes)
    
    def update_watermark(self,dataset,env,watermark_column,watermark_value,run_id):
        if self.dry_run or watermark_value is None:
            return
        statement = """
        MERGE INTO IDENTIFIER(:table_name) as tgt
        USING (
            SELECT :dataset as dataset , :env as environment , :watermark_column AS watermark_column , CAST(:watermark_value AS TIMESTAMP) AS watermark_value, :run_id AS run_id
            ) AS src

            ON tgt.dataset = src.dataset
            AND tgt.environment = src.environment 
            WHEN MATCHED AND (
                tgt.watermark_value is Null OR
                src.watermark_value > tgt.watermark_value
                )
            THEN UPDATE SET 
            tgt.watermark_column = src.watermark_column,
            tgt.watermark_value = src.watermark_value , 
            tgt.last_success_run_id = src.run_id , 
            tgt.updated_at = current_timestamp()
            WHEN NOT MATCHED THEN INSERT (
                dataset,environment,watermark_column,watermark_value,last_success_run_id,updated_at) VALUES
                (src.dataset,src.environment,src.watermark_column,src.watermark_value,src.run_id,current_timestamp())
        """

        self.spark.sql(statement, args={"table_name": self.table_name , "dataset": dataset , "env":env , "watermark_value": watermark_value , "watermark_column": watermark_column , "run_id": run_id}).collect()