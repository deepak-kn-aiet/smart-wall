class DuplicateEmailException(Exception):
    """Raised when registering a user with an email that already exists."""

    pass


class InvalidCredentialsException(Exception):
    """Raised when authentication credentials (email/password) are invalid."""

    pass


class InactiveUserException(Exception):
    """Raised when an inactive user attempts to authenticate."""

    pass


class CustomerNotFoundException(Exception):
    """Raised when a requested customer is not found or not owned by user."""

    pass


class BuildingNotFoundException(Exception):
    """Raised when a requested building is not found or not owned by user."""

    pass


class RoomNotFoundException(Exception):
    """Raised when a requested room is not found or not owned by user."""

    pass


class InvalidDimensionsException(Exception):
    """Raised when room measurements or opening areas are invalid."""

    pass


class PaintBrandNotFoundException(Exception):
    """Raised when a requested paint brand is not found."""

    pass


class PaintProductNotFoundException(Exception):
    """Raised when a requested paint product is not found."""

    pass


class MaterialNotFoundException(Exception):
    """Raised when a requested material is not found."""

    pass


class LabourRoleNotFoundException(Exception):
    """Raised when a requested labour role is not found."""

    pass


class LabourWorkTypeNotFoundException(Exception):
    """Raised when a requested labour work type is not found."""

    pass


class LabourRateNotFoundException(Exception):
    """Raised when a requested labour rate is not found."""

    pass


class EstimateNotFoundException(Exception):
    """Raised when a requested estimate is not found or not owned by user."""

    pass


class EstimateValidationException(Exception):
    """Raised when estimate creation or update validation fails (e.g., editing non-draft)."""

    pass


class QuotationNotFoundException(Exception):
    """Raised when a requested quotation is not found or not owned by user."""

    pass


class DuplicateQuotationException(Exception):
    """Raised when a quotation already exists for an estimate."""

    pass


class ProjectNotFoundException(Exception):
    """Raised when a requested project is not found or not owned by user."""

    pass


class ProjectDuplicateException(Exception):
    """Raised when a project already exists for an accepted quotation."""

    pass


class QuotationNotAcceptedException(Exception):
    """Raised when attempting to create a project from a non-accepted quotation."""

    pass


class InvalidProjectRelationshipException(Exception):
    """Raised when project relationships (customer, building, quotation) do not match."""

    pass


class ConstructionStageNotFoundException(Exception):
    """Raised when a requested construction stage is not found or not owned by user."""

    pass


class InvalidStageTransitionException(Exception):
    """Raised when an invalid construction stage transition is attempted."""

    pass


class SequentialStageViolationException(Exception):
    """Raised when starting a stage before all preceding stages are completed."""

    pass


class ProjectMaterialNotFoundException(Exception):
    """Raised when a requested project material tracking record is not found or access denied."""

    pass


class InvalidMaterialQuantityException(Exception):
    """Raised when material quantities are invalid (e.g., consumed > delivered or negative)."""

    pass


class DuplicateProjectMaterialException(Exception):
    """Raised when a project material record already exists for the project and material."""

    pass


class ProjectLabourNotFoundException(Exception):
    """Raised when a requested project labour assignment record is not found or access denied."""

    pass


class DuplicateProjectLabourException(Exception):
    """Raised when a project labour assignment already exists for the project, role, work type, and rate."""

    pass


class InvalidLabourRateRelationshipException(Exception):
    """Raised when a labour rate does not belong to the supplied role or work type."""

    pass


class ProjectExpenseNotFoundException(Exception):
    """Raised when a requested project expense record is not found or access denied."""

    pass


class ProjectWorkerNotFoundException(Exception):
    """Raised when a requested project worker record is not found or access denied."""

    pass


