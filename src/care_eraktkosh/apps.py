from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _

PLUGIN_NAME = "care_eraktkosh"


class CareERaktKoshConfig(AppConfig):
    name = PLUGIN_NAME
    verbose_name = _("Care eRaktKosh")

    def ready(self):
        from care.security.permissions.base import PermissionController

        import care_eraktkosh.signals  # noqa: F401
        import care_eraktkosh.tasks  # noqa: F401
        from care_eraktkosh.security.permissions import CareERaktKoshPermissions

        PermissionController.register_permission_handler(CareERaktKoshPermissions)

        import care_eraktkosh.security.access  # noqa: F401
