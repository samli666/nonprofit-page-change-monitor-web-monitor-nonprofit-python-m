"""Nonprofit page monitoring with receipt, reminder, and report models."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Mapping

import requests


class InfraiError(RuntimeError):
    """An envelope returned by Infrai with ok=false."""


@dataclass(frozen=True)
class DonorReceipt:
    donor_name: str
    amount: str
    campaign: str


@dataclass(frozen=True)
class VolunteerReminder:
    volunteer_name: str
    shift: str
    location: str


@dataclass(frozen=True)
class CampaignReport:
    campaign: str
    donor_count: int
    volunteer_count: int
    changed: bool


@dataclass(frozen=True)
class PageChange:
    url: str
    previous: str
    current: str

    @property
    def changed(self) -> bool:
        return self.previous != self.current


class InfraiClient:
    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc") -> None:
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _post(self, path: str, payload: Mapping[str, Any]) -> Mapping[str, Any]:
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        delay = 1.0
        for attempt in range(4):
            response = requests.post(self.base_url + path, json=dict(payload), headers=headers, timeout=20)
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error", {})
                if response.status_code == 429 and attempt < 3:
                    retry_after = response.headers.get("Retry-After")
                    time.sleep(float(retry_after) if retry_after else delay)
                    delay *= 2
                    continue
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")))
            return envelope
        raise InfraiError("REQUEST_REJECTED")

    def scrape(self, url: str) -> str:
        envelope = self._post("/v1/web/scrape", {"url": url, "format": "text"})
        data = envelope.get("data", {})
        return str(data.get("content", data.get("text", "")))

    def send_alert(self, recipient: str, url: str, previous: str, current: str) -> str:
        body = f"The monitored page changed: {url}\n\nPrevious:\n{previous}\n\nCurrent:\n{current}"
        envelope = self._post(
            "/v1/email/send",
            {"to": recipient, "subject": "Nonprofit page changed", "body": body},
        )
        data = envelope.get("data", {})
        return str(data.get("message_id", ""))


def decide_change(previous: str, current: str) -> PageChange:
    """Keep the alert decision pure so a scheduled job can test it cheaply."""
    return PageChange(url="", previous=previous, current=current)


def check_page(client: InfraiClient, url: str, recipient: str, previous: str) -> PageChange:
    current = client.scrape(url)
    change = PageChange(url=url, previous=previous, current=current)
    if change.changed:
        client.send_alert(recipient, url, previous, current)
    return change


if __name__ == "__main__":
    monitor_url = os.environ["NONPROFIT_PAGE_URL"]
    recipient = os.environ["ALERT_RECIPIENT"]
    prior_snapshot = os.environ.get("PREVIOUS_PAGE_TEXT", "")
    result = check_page(InfraiClient(), monitor_url, recipient, prior_snapshot)
    print("changed" if result.changed else "unchanged")
