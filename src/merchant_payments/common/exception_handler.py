class MerchantPaymentError(Exception):
    error_code = "MP000"

class ConfigurationError(MerchantPaymentError):
    error_code = "MP001"

class ParameterValidationError(MerchantPaymentError):
    error_code = "MP002"
class SourceFileError(MerchantPaymentError):
    error_code = "MP003"

class SchemaValidationError(MerchantPaymentError):
    error_code = "MP004"

class DataQualityError(MerchantPaymentError):
    error_code = "MP005"

class TargetWriteError(MerchantPaymentError):
    error_code = "MP006"
class Reconciliation(MerchantPaymentError):
    error_code = "MP007"

class AuditError(MerchantPaymentError):
    error_code = "MP008"
class ManifestValidationError(MerchantPaymentError):
    error_code = "MP009"