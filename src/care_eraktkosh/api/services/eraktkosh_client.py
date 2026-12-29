import requests

from care_eraktkosh.settings import plugin_settings as settings


def _request(method, path, **kwargs):
    url = settings.ERAKTKOSH_API_ENDPOINT.rstrip("/") + path
    timeout = (settings.ERAKTKOSH_API_CONNECT_TIMEOUT, settings.ERAKTKOSH_API_READ_TIMEOUT)
    response = requests.request(method, url, timeout=timeout, **kwargs)
    response.raise_for_status()
    return response.json()


def fetch_master():
    return _request("POST", "/master/all", json={"hospitalCode": 100})


def fetch_blood_banks(state_code):
    return _request("GET", "/bloodbanks", params={"stateCode": state_code})


def fetch_blood_availability(state_code, district_id, component_id):
    # Upstream: omitting districtId = whole state; districtId=-1 or 0 returns [] (verified), so never send them.
    params = {"stateCode": state_code, "componentId": component_id}
    if district_id:
        params["districtId"] = district_id
    return _request("GET", "/blood-availability", params=params)


def fetch_blood_centres(state_code, district_code="-1"):
    # districtCode=-1 means all districts of the state.
    return _request("GET", "/bloodbank/nearest", params={"stateCode": state_code, "districtCode": district_code})
