from django.http import HttpResponse
from django.urls import re_path

from care_eraktkosh.api.viewsets.eraktkosh_lookup import ERaktKoshLookupViewSet


def healthy(request):
    return HttpResponse("OK")


urlpatterns = [
    re_path(r"^health/$", healthy),
    re_path(
        r"^facility/(?P<facility_id>[^/]+)/master/$",
        ERaktKoshLookupViewSet.as_view({"get": "master"}),
        name="eraktkosh-master",
    ),
    re_path(
        r"^facility/(?P<facility_id>[^/]+)/blood-banks/$",
        ERaktKoshLookupViewSet.as_view({"get": "blood_banks"}),
        name="eraktkosh-blood-banks",
    ),
    re_path(
        r"^facility/(?P<facility_id>[^/]+)/blood-centres/$",
        ERaktKoshLookupViewSet.as_view({"get": "blood_centres"}),
        name="eraktkosh-blood-centres",
    ),
    re_path(
        r"^facility/(?P<facility_id>[^/]+)/blood-availability/$",
        ERaktKoshLookupViewSet.as_view({"get": "blood_availability"}),
        name="eraktkosh-blood-availability",
    ),
]
