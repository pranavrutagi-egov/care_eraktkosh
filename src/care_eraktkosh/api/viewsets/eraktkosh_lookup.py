import logging

import requests
from care.facility.models import Facility
from care.security.authorization.base import AuthorizationController
from care.utils.pagination.care_pagination import CareLimitOffsetPagination
from care.utils.shortcuts import get_object_or_404
from django.core.cache import cache
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from care_eraktkosh.api.services import eraktkosh_client as client
from care_eraktkosh.api.services.blood_stock import (
    BLOOD_GROUPS,
    clean_text,
    has_stock,
    normalize_blood_group,
    sort_availability,
)
from care_eraktkosh.settings import plugin_settings as settings

logger = logging.getLogger(__name__)

# Bump when the cached value shape changes so stale entries from older versions are never read.
CACHE_VERSION = "v3"


def _key(*parts):
    return ":".join(("eraktkosh", CACHE_VERSION, *parts))


def _missing(names):
    return Response(
        {"error": f"Missing required query parameter(s): {', '.join(names)}", "code": "MISSING_PARAMETER"},
        status=status.HTTP_400_BAD_REQUEST,
    )


def _bad_gateway():
    return Response(
        {"error": "Failed to fetch data from eRaktKosh", "code": "ERAKTKOSH_API_ERROR"},
        status=status.HTTP_502_BAD_GATEWAY,
    )


def _cached_data(key, ttl, fetch, valid=None):
    """Cached upstream body, or None when upstream failed (caller returns 502)."""
    data = cache.get(key)
    if data is not None and valid and not valid(data):
        logger.warning("eRaktKosh stale/invalid cache entry ignored | key=%s", key)
        data = None
    if data is None:
        try:
            data = fetch()
        except (requests.exceptions.RequestException, ValueError):
            logger.exception("eRaktKosh API call failed | key=%s", key)
            return None
        if valid and not valid(data):
            # Never cache a 200 with an unexpected body; it would poison the cache for the full TTL.
            logger.error("eRaktKosh API returned unexpected body | key=%s type=%s", key, type(data).__name__)
            return None
        cache.set(key, data, ttl)
    return data


def _cached(key, ttl, fetch, valid=None):
    data = _cached_data(key, ttl, fetch, valid)
    return _bad_gateway() if data is None else Response(data)


class ERaktKoshPagination(CareLimitOffsetPagination):
    default_limit = 15
    max_limit = 100

    def get_paginated_response(self, data):
        # Core's envelope ({count, results}) plus next/previous links.
        return Response(
            {
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )


def _norm(value):
    return clean_text(value).casefold()


def _filter_types(request, records):
    params = request.query_params
    wanted = {"type": _norm(params.get("type")), "hospitalType": _norm(params.get("hospital_type"))}
    return [r for r in records if all(not value or _norm(r.get(field)) == value for field, value in wanted.items())]


def _paginate(request, view, records):
    paginator = ERaktKoshPagination()
    page = paginator.paginate_queryset(records, request, view=view)
    return paginator.get_paginated_response(page)


def _valid_records(data):
    return isinstance(data, list) and all(isinstance(record, dict) for record in data)


def _valid_master(data):
    states = data.get("statesWithDistricts") if isinstance(data, dict) else None
    return isinstance(states, list) and bool(states)


def _component_name(component_id):
    """Normalised selected component name from the cached master list; None if unavailable."""
    master = _cached_data(_key("master"), settings.ERAKTKOSH_MASTER_CACHE_TTL, client.fetch_master, _valid_master)
    for comp in (master or {}).get("componentList") or []:
        if str(comp.get("componentCode")) == str(component_id):
            return _norm(comp.get("componentName"))
    return None


def _bank_matches(record, search, blood_group, in_stock, component_name):
    if search and search not in _norm(record.get("hospitalname")):
        return False
    if not (blood_group or in_stock):
        return True
    components = record.get("components") or {}
    entries = [e for name, e in components.items() if component_name is None or _norm(name) == component_name]
    return any(has_stock((e or {}).get("available_WithQty"), blood_group) for e in entries)


@extend_schema(tags=["eRaktKosh: Lookup"])
class ERaktKoshLookupViewSet(ViewSet):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        facility = get_object_or_404(Facility, external_id=kwargs["facility_id"])
        if not AuthorizationController.call("can_view_eraktkosh_integration", request.user, facility):
            raise PermissionDenied("You are not authorized to use eRaktKosh plugin for this facility")

    def master(self, request, *args, **kwargs):
        return _cached(_key("master"), settings.ERAKTKOSH_MASTER_CACHE_TTL, client.fetch_master, _valid_master)

    def blood_banks(self, request, *args, **kwargs):
        state_code = request.query_params.get("state_code")
        if not state_code:
            return _missing(["state_code"])
        banks = _cached_data(
            _key("blood-banks", state_code),
            settings.ERAKTKOSH_BLOOD_BANKS_CACHE_TTL,
            lambda: client.fetch_blood_banks(state_code),
            _valid_records,
        )
        if banks is None:
            return _bad_gateway()
        search = _norm(request.query_params.get("search"))
        if search:
            banks = [b for b in banks if search in _norm(b.get("hospitalName"))]
        return _paginate(request, self, banks)

    def blood_availability(self, request, *args, **kwargs):
        params = request.query_params
        state_code, component_id = params.get("state_code"), params.get("component_id")
        if not (state_code and component_id):
            return _missing([n for n, v in (("state_code", state_code), ("component_id", component_id)) if not v])
        district_id = params.get("district_id") or ""  # optional; empty = whole state
        blood_group = None
        if params.get("blood_group"):
            blood_group = normalize_blood_group(params["blood_group"])
            if blood_group not in BLOOD_GROUPS:
                return Response(
                    {
                        "error": f"Invalid blood_group; expected one of {', '.join(BLOOD_GROUPS)}",
                        "code": "INVALID_PARAMETER",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        banks = _cached_data(
            _key("availability", state_code, district_id or "all", component_id),
            settings.ERAKTKOSH_AVAILABILITY_CACHE_TTL,
            lambda: sort_availability(client.fetch_blood_availability(state_code, district_id, component_id)),
            _valid_records,
        )
        if banks is None:
            return _bad_gateway()
        search = _norm(params.get("search"))
        in_stock = params.get("in_stock", "").lower() in ("true", "1")
        # Only stock filtering needs the component name; if master is unavailable, any component counts.
        component_name = _component_name(component_id) if (blood_group or in_stock) else None
        banks = [b for b in banks if _bank_matches(b, search, blood_group, in_stock, component_name)]
        return _paginate(request, self, _filter_types(request, banks))

    def blood_centres(self, request, *args, **kwargs):
        state_code = request.query_params.get("state_code")
        if not state_code:
            return _missing(["state_code"])
        district_code = request.query_params.get("district_code") or "-1"  # optional; -1 = all districts
        centres = _cached_data(
            _key("blood-centres", state_code, district_code),
            settings.ERAKTKOSH_BLOOD_CENTRES_CACHE_TTL,
            lambda: client.fetch_blood_centres(state_code, district_code),
            _valid_records,
        )
        if centres is None:
            return _bad_gateway()
        search = _norm(request.query_params.get("search"))
        if search:
            centres = [c for c in centres if search in _norm(c.get("name")) or search in _norm(c.get("address"))]
        return _paginate(request, self, _filter_types(request, centres))
