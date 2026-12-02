from time import perf_counter


class SQLExecutor:

    def __init__(
        self,
        spark,
        logger,
        dry_run=False
    ):

        self.spark = spark
        self.logger = logger
        self.dry_run = dry_run

    def execute(
        self,
        statement,
        operation="SQL",
        args=None
    ):

        start_time = perf_counter()

        self.logger.info(
            f"Starting operation: {operation}"
        )

        if self.dry_run:

            self.logger.info(
                f"DRY RUN: {operation}"
            )

            return None

        try:

            result = self.spark.sql(
                statement,
                args=args
            )

            # Intended for DDL and DML operations
            result.collect()

            duration = (
                perf_counter() - start_time
            )

            self.logger.info(
                f"{operation} completed in "
                f"{duration:.2f} seconds"
            )

            return result

        except Exception:

            self.logger.exception(
                f"{operation} failed"
            )

            raise

    def query(self, statement, args=None):

        if self.dry_run:
            return None

        return self.spark.sql(
            statement,
            args=args
        )

executor = SQLExecutor(
    spark=spark,
    logger=logger,
    dry_run=params.dry_run
)