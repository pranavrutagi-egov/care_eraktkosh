from care.security.authorization import AuthorizationController
from care.security.authorization.base import AuthorizationHandler

from care_eraktkosh.security.permissions import CareERaktKoshPermissions


class CareERaktKoshAccess(AuthorizationHandler):
    """
    Check if the user has permission to view/use/manage eRaktKosh integration in the facility
    """

    def can_view_eraktkosh_integration(self, user, facility):
        return self.check_permission_in_facility_organization(
            [CareERaktKoshPermissions.can_view_eraktkosh_integration.name],
            user,
            facility=facility,
        )

    def can_use_eraktkosh_integration(self, user, facility):
        return self.check_permission_in_facility_organization(
            [CareERaktKoshPermissions.can_use_eraktkosh_integration.name],
            user,
            facility=facility,
        )

    def can_manage_eraktkosh_integration(self, user, facility):
        return self.check_permission_in_facility_organization(
            [CareERaktKoshPermissions.can_manage_eraktkosh_integration.name],
            user,
            facility=facility,
        )


AuthorizationController.register_internal_controller(CareERaktKoshAccess)
