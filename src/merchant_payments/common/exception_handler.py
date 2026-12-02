class MerchantPaymentError(Exception):
    error_code = "MP000"

class ConfigurationError(MerchantPaymentsError):
    error_code = "MP001"

class ParameterValidationError(MerchantPaymentsError):
    error_code = "MP002"
class SourceFileError(MerchantPaymentsError):
    error_code = "MP003"

class SchemaValidationError(MerchantPaymentsError):
    error_code = "MP004"

class DataQualityError(MerchantPaymentsError):
    error_code = "MP005"

class TargetWriteError(MerchantPaymentsError):
    error_code = "MP006"
class Reconciliation(MerchantPaymentsError):
    error_code = "MP007"

class AuditError(MerchantPaymentsError):
    error_code = "MP008"
class ManifestValidationError(MerchantPaymentsError):
    error_code = "MP009