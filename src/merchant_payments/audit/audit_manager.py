class AuditManager:
    def __init__(self,spark,audit_table,logger,dry_run=False):
        self.spark = spark
        self.audit_table = audit_table
        self.logger = logger
        self.dry_run = dry_run

    def start_run(self,params,pipeline_name):
        if self.dry_run:
            return 
        statement = """
        INSERT INTO INDENTIFIER(:table_name)
        (
            run_id,
            environment,
            dataset,
            pipeline_name,
            run_date,
            run_mode,
            start_timestamp,
            status,
            created_at,
            updated_at
            )
            VALUES
            (
            :run_id,
            :enviroment,
            :dataset,
            :pipeline_name,
            :CAST(run_date as DATE),
            :run_mode,
            :CURRENT_TIMESTAMP(),
            :'running',
            CURRENT_TIMESTAMP(),
            CURRENT_TIMESTAMP()    
            )
        """

        self.spark.sql(statement,args={"table_name":self.audit_table ,"run_id": params.run_id , "environment": params.env , "dataset": params.dataset , "pipeline_name": pipeline_name , "run_date": params.run_date , "run_mode": params.run_mode}).collect()


        self.logger.info("Audit run initialised")

        def complete_run(self,run_id , source_count=None,accepted_count=None,rejected_count=None,inserted_count=None,updated_count=None):

            if self.dry_run: 
                return
            
            statement = """
            UPDATE INDENTIFER(:table_name)
            SET 
            status = 'SUCCESS',
            end_timestamp = current_timestamp(),
            duration_seconds = timestampdiff(MICROSECOND,start_timestamp,current_timestamp()) / 1000000.0 ,
            source_count = :source_count,
            accepted_count = :accepted_count,
            rejected_count = :rejected_count,
            inserted_count = :inserted_count,
            updated_count = :updated_count,
            updated_at = current_timestamp()
            WHERE run_id = :run_id 
            AND status = 'RUNNING'
            """

            self.spark.sql(statement, args={"table_name": self.audit_table , "run_id": run_id , "source_count": source_count , "accepted_count": accepted_count , "rejected_count": rejected_count , "inserted_count": inserted_count ,"updated_count" :updated_count}).collect()


            self.logger.info("Audit run Completed")



            def fail_run(self,run_id , error_code ,error_message):
                if self.dry_run:
                    return
                
                statement = """
                UPDATE INDENTIFIER(:table_name)
                SET staus = 'FAILED',
                end_timestamp = current_timestamp(),
                duration_seconds = timestampdiff(MICROSECOND,start_timestamp,current_timestamp()) / 1000000.0 ,
                error_code = :error_code,
                error_message = :error_message,
                updated_at = current_timestamp()

                WHERE run_id = :run_id
                AND status = 'RUNNING
                """


                self.spark.sql(statement,args={"table_name": self.audit_table , "run_id": run_id , "error_code": error_code , "error_message": error_message[200]}).collect()

                self.logger.info("Audit run Failed")