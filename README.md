# Care eRaktKosh

[![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com/care-ecosystem/care_eraktkosh)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/django-4.2%2B-green.svg)](https://www.djangoproject.com/)
[![eGov Foundation](https://img.shields.io/badge/eGov-Foundation-orange.svg)](https://egov.org.in)

eRaktKosh (blood bank) plugin for [CARE](https://github.com/ohcnetwork/care), following the `EMRBaseViewSet` + `EMRResource` pattern.

**Developed by**: [eGov Foundation](https://egov.org.in)

## Quick Links

- 📖 **CARE Platform**: [ohcnetwork/care](https://github.com/ohcnetwork/care)
- 🐛 **Report Issues**: [GitHub Issues](https://github.com/care-ecosystem/care_eraktkosh/issues)
- 🏢 **eGov Foundation**: [egov.org.in](https://egov.org.in)
- 📧 **Contact**: [pranav.rutagi@egovernments.org](mailto:pranav.rutagi@egovernments.org)

## Getting Started

### 1. Register with CARE
Copy `plug_config_example.py` snippet into `care/plug_config.py`.

### 2. Sync permissions
```bash
python manage.py sync_permissions_roles
```

## Architecture

| Layer | File |
|-------|------|
| Health check | `urls.py` (`/api/care_eraktkosh/health/`) |
| Lookup API | `api/viewsets/eraktkosh_lookup.py` (`/api/care_eraktkosh/facility/{facility_id}/…`) |
| eRaktKosh portal client | `api/services/eraktkosh_client.py` |
| Stock parsing and ordering | `api/services/blood_stock.py` |
| Permissions | `security/` |

The plugin is a read-only, cached proxy over the national eRaktKosh portal (`master/`, `blood-banks/`,
`blood-centres/`, `blood-availability/`) and has no models. See `design/eraktkosh-openapi.yaml`.

All settings are optional; endpoint, timeouts and cache TTLs default as in `settings.py`.

## GitHub Actions

`trigger-care-build.yml` dispatches a build event to the CARE backend repo on every push to `main` or `develop`.
Set the `CARE_REPO_DISPATCH_TOKEN` secret in your repo settings.
