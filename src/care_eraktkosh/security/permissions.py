import enum

from care.security.permissions.constants import Permission, PermissionContext
from care.security.roles.role import (
    ADMIN_ROLE,
    DOCTOR_ROLE,
    FACILITY_ADMIN_ROLE,
    NURSE_ROLE,
    PHARMACIST_ROLE,
    STAFF_ROLE,
)


class CareERaktKoshPermissions(enum.Enum):
    can_view_eraktkosh_integration = Permission(
        "Can View eRaktKosh Integration In Facility",
        "",
        PermissionContext.FACILITY,
        [FACILITY_ADMIN_ROLE, ADMIN_ROLE, PHARMACIST_ROLE, DOCTOR_ROLE, NURSE_ROLE, STAFF_ROLE],
    )
    can_use_eraktkosh_integration = Permission(
        "Can Use eRaktKosh Integration In Facility",
        "",
        PermissionContext.FACILITY,
        [FACILITY_ADMIN_ROLE, ADMIN_ROLE, PHARMACIST_ROLE],
    )
    can_manage_eraktkosh_integration = Permission(
        "Can Manage eRaktKosh Integration In Facility",
        "",
        PermissionContext.FACILITY,
        [FACILITY_ADMIN_ROLE, ADMIN_ROLE],
    )
