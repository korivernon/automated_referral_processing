import requests
from requests.auth import HTTPBasicAuth
import xmltodict
from typing import Any, Dict, Optional


class GMedAPI:
    """
    Minimal Python client for the gMed MU3 API.

    This version:
    - Uses HTTP Basic auth
    - Parses XML responses into Python dicts via xmltodict
    - Raises for HTTP errors instead of silently returning junk
    """

    BASE_URL = "https://mu3.gmed.com/api"

    def __init__(
        self,
        practice_id: str,
        username: str,
        password: str,
        timeout: int = 10,
        base_url: Optional[str] = None,
    ):
        self.practice_id = practice_id
        self.timeout = timeout
        self.base_url = (base_url or self.BASE_URL).rstrip("/")

        self.auth = HTTPBasicAuth(username, password)

    # --------------------------
    # internal helpers
    # --------------------------
    def _url(self, *parts: str) -> str:
        """
        Build URL as: {base}/{practice_id}/part1/part2/...
        """
        clean_parts = [self.base_url, self.practice_id]
        clean_parts.extend(p.strip("/") for p in parts if p)
        return "/".join(clean_parts)

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = self._url(endpoint)

        res = requests.get(
            url,
            auth=self.auth,
            params=params,
            timeout=self.timeout,
        )

        # Throw on HTTP errors
        try:
            res.raise_for_status()
        except requests.HTTPError as e:
            # Try to expose a useful message
            msg = res.text
            try:
                j = res.json()
                if isinstance(j, dict) and "message" in j:
                    msg = j["message"]
            except Exception:
                pass
            raise RuntimeError(f"gMed API error {res.status_code}: {msg}") from e

        # XML ➜ dict
        try:
            return xmltodict.parse(res.text)
        except Exception:
            # If parsing fails for some reason, just return raw text
            return res.text

    # --------------------------
    # PATIENT SEARCH
    # --------------------------
    def search_patients(
        self,
        first_name: str = "",
        last_name: str = "",
        dob: str = "",
    ) -> Any:
        """
        Search for patients by first name, last name, and/or DOB (YYYY-MM-DD).

        At least one of these should be provided.
        """
        if not (first_name or last_name or dob):
            raise ValueError("Provide at least one of first_name, last_name, or dob")

        params: Dict[str, Any] = {}
        # Param names may differ per implementation; adjust if gMed says otherwise.
        if first_name:
            params["firstName"] = first_name
        if last_name:
            params["lastName"] = last_name
        if dob:
            params["dob"] = dob

        return self._get("patient/patientsearch", params=params)

    # --------------------------
    # DEMOGRAPHICS
    # --------------------------
    def demographic(self, patient_id: str, field: str) -> Any:
        """
        Get a specific demographic field for a patient.

        field = name | gender | race | ethnicity | dob | language | careteam
        """
        return self._get(f"patient/{patient_id}/{field}")

    # optional convenience helpers if you want them:
    def name(self, patient_id: str) -> Any:
        return self.demographic(patient_id, "name")

    def gender(self, patient_id: str) -> Any:
        return self.demographic(patient_id, "gender")

    def dob_field(self, patient_id: str) -> Any:
        return self.demographic(patient_id, "dob")

    # --------------------------
    # CLINICAL DATA
    # --------------------------
    def clinical(
        self,
        patient_id: str,
        section: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> Any:
        """
        section = allergies | assessment | goals | healthconcerns | immunizations |
                  implantabledevices | labtest | medications | planoftreatment |
                  procedures | problems | results | smokingstatus | vitalsigns
        """
        params: Dict[str, Any] = {}
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to

        return self._get(f"patient/{patient_id}/{section}", params=params)

    # --------------------------
    # CCDA
    # --------------------------
    def single_ccda(
        self,
        patient_id: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> Any:
        params: Dict[str, Any] = {}
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to

        return self._get(f"patient/{patient_id}/singleccda", params=params)

    def full_ccda(
        self,
        patient_id: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> Any:
        params: Dict[str, Any] = {}
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to

        return self._get(f"patient/{patient_id}/fullccda", params=params)

