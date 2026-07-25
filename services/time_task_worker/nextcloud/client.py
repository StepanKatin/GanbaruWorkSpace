from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from xml.etree import ElementTree as ET

import httpx
from icalendar import Calendar

from core.config import settings

DAV = "DAV:"
CAL = "urn:ietf:params:xml:ns:caldav"
CS = "http://calendarserver.org/ns/"

# Публичный префикс за gateway (nginx: /cloud/ → nextcloud:80/)
# Внутри Docker Nextcloud слушает корень /, без /cloud
PUBLIC_WEBROOT = "/cloud"


@dataclass
class DueItem:
    nc_uid: str
    title: str
    due_at: datetime  # aware UTC


class NextcloudClient:
    def __init__(self) -> None:
        self.user = settings.NEXTCLOUD_USER
        self._http = httpx.AsyncClient(
            base_url=settings.NEXTCLOUD_URL.rstrip("/"),
            auth=(settings.NEXTCLOUD_USER, settings.NEXTCLOUD_APP_PASSWORD),
            timeout=120.0,
            headers={"User-Agent": "time-task-worker"},
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    def _normalize_href(self, href: str) -> str:
        """CalDAV href с overwritewebroot=/cloud → путь внутри контейнера."""
        if href.startswith(PUBLIC_WEBROOT + "/"):
            return href[len(PUBLIC_WEBROOT):]
        if href == PUBLIC_WEBROOT:
            return "/"
        return href

    async def fetch_due_items(self) -> list[DueItem]:
        calendars = await self._list_calendars()
        items: list[DueItem] = []
        for cal_path in calendars:
            items.extend(await self._report_vtodos(cal_path))
        return items

    async def _list_calendars(self) -> list[str]:
        path = f"/remote.php/dav/calendars/{self.user}/"
        body = f"""<?xml version="1.0"?>
<d:propfind xmlns:d="{DAV}" xmlns:c="{CAL}" xmlns:cs="{CS}">
  <d:prop>
    <d:resourcetype/>
    <d:displayname/>
  </d:prop>
</d:propfind>"""
        r = await self._http.request(
            "PROPFIND",
            path,
            content=body,
            headers={"Depth": "1", "Content-Type": "application/xml"},
        )
        r.raise_for_status()
        ns = {"d": DAV, "c": CAL}
        root = ET.fromstring(r.text)
        result: list[str] = []
        for resp in root.findall("d:response", ns):
            href = resp.findtext("d:href", default="", namespaces=ns)
            rtype = resp.find("d:propstat/d:prop/d:resourcetype", ns)
            if rtype is None:
                continue
            if rtype.find("c:calendar", ns) is not None and href:
                result.append(self._normalize_href(href))
        return result

    async def _report_vtodos(self, calendar_href: str) -> list[DueItem]:
        body = f"""<?xml version="1.0"?>
<c:calendar-query xmlns:d="{DAV}" xmlns:c="{CAL}">
  <d:prop>
    <d:getetag/>
    <c:calendar-data/>
  </d:prop>
  <c:filter>
    <c:comp-filter name="VCALENDAR">
      <c:comp-filter name="VTODO"/>
    </c:comp-filter>
  </c:filter>
</c:calendar-query>"""
        r = await self._http.request(
            "REPORT",
            calendar_href,
            content=body,
            headers={"Depth": "1", "Content-Type": "application/xml"},
        )
        if r.status_code >= 400:
            print(f"[NC] REPORT {calendar_href} -> {r.status_code}")
            return []
        ns = {"d": DAV, "c": CAL}
        root = ET.fromstring(r.text)
        items: list[DueItem] = []
        for resp in root.findall("d:response", ns):
            data = resp.findtext(
                "d:propstat/d:prop/c:calendar-data", default="", namespaces=ns
            )
            if not data.strip():
                continue
            items.extend(self._parse_ics(data))
        return items

    def _parse_ics(self, ics_text: str) -> list[DueItem]:
        cal = Calendar.from_ical(ics_text)
        out: list[DueItem] = []
        for component in cal.walk():
            if component.name != "VTODO":
                continue
            uid = str(component.get("uid", "")).strip()
            title = str(component.get("summary", "No title")).strip()
            due = component.get("due")
            if not uid or due is None:
                continue
            due_dt = due.dt
            if not isinstance(due_dt, datetime):
                due_dt = datetime(
                    due_dt.year, due_dt.month, due_dt.day, tzinfo=timezone.utc
                )
            elif due_dt.tzinfo is None:
                due_dt = due_dt.replace(tzinfo=timezone.utc)
            else:
                due_dt = due_dt.astimezone(timezone.utc)
            out.append(DueItem(nc_uid=uid, title=title, due_at=due_dt))
        return out