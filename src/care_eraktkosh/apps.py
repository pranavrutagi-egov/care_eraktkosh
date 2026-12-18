from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _

PLUGIN_NAME = "care_eraktkosh"


class CareERaktKoshConfig(AppConfig):
    name = PLUGIN_NAME
    verbose_name = _("Care eRaktKosh")

    def ready(self):
        import care_eraktkosh.signals  # noqa: F401
        import care_eraktkosh.tasks  # noqa: F401
