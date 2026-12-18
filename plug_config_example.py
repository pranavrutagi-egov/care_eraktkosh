# Copy this snippet into care's plug_config.py to register the plugin.

from plugs.plug import Plug

care_eraktkosh_plugin = Plug(
    name="care_eraktkosh",
    package_name="/app/care_eraktkosh",  # local dev path; use git+https://<repo>.git in production
    version="",  # keep empty for local dev; "@main" for production
    configs={},
)

# In plug_config.py, add to plugs list:
# plugs = [
#     care_eraktkosh_plugin,
# ]
