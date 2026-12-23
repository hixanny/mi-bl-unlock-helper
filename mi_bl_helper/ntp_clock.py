"""Pure-stdlib SNTP client for Beijing Time (UTC+8) calibration & manual countdown."""

from __future__ import annotations

import datetime as dt
import socket
import struct
import time
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

NTP_EPOCH_DELTA = 2208988800  # seconds between 1900-01-01 and 1970-01-01
CST = dt.timezone(dt.timedelta(hours=8), name="UTC+8")

DEFAULT_NTP_SERVERS: Tuple[str, ...] = (
    "ntp.aliyun.com",
    "pool.ntp.org",
    "time.windows.com",
)


@dataclass(frozen=True)
class NtpResult:
    server: str
    ntp_utc: dt.datetime
    local_utc: dt.datetime
    offset_seconds: float
    rtt_ms: float

    @property
    def beijing_time(self) -> dt.datetime:
        return self.ntp_utc.astimezone(CST)


def parse_ntp_packet(data: bytes) -> float:
    """Decode transmit timestamp (seconds since Unix epoch) from a 48-byte NTP packet."""
    if len(data) < 48:
        raise ValueError(f"NTP response too short: {len(data)} bytes (expected >= 48)")
    unpacked = struct.unpack("!12I", data[:48])
    tx_seconds = unpacked[10] - NTP_EPOCH_DELTA
    tx_fraction = unpacked[11] / (2 ** 32)
    return tx_seconds + tx_fraction


def query_ntp(
    servers: Sequence[str] = DEFAULT_NTP_SERVERS,
    timeout: float = 3.0,
) -> Optional[NtpResult]:
    """Query the first reachable NTP server over UDP/123 using only stdlib."""
    packet = b"\x1b" + 47 * b"\0"
    for host in servers:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(timeout)
        try:
            t1 = time.time()
            sock.sendto(packet, (host, 123))
            data, _ = sock.recvfrom(1024)
            t4 = time.time()
        except OSError:
            continue
        finally:
            sock.close()

        try:
            tx_ts = parse_ntp_packet(data)
        except ValueError:
            continue

        rtt_s = max(0.0, t4 - t1)
        # Estimate UTC instant at packet arrival (half-RTT adjustment)
        ntp_ts = tx_ts + rtt_s / 2.0
        offset = ntp_ts - t4
        return NtpResult(
            server=host,
            ntp_utc=dt.datetime.fromtimestamp(ntp_ts, tz=dt.timezone.utc),
            local_utc=dt.datetime.fromtimestamp(t4, tz=dt.timezone.utc),
            offset_seconds=offset,
            rtt_ms=rtt_s * 1000.0,
        )
    return None


def seconds_until_next_cst_midnight(now_utc: dt.datetime) -> Tuple[dt.datetime, float]:
    """Return (next_midnight_cst, remaining_seconds) for manual Xiaomi Community window."""
    if now_utc.tzinfo is None:
        now_utc = now_utc.replace(tzinfo=dt.timezone.utc)
    now_cst = now_utc.astimezone(CST)
    next_date = (now_cst + dt.timedelta(days=1)).date()
    next_midnight = dt.datetime.combine(next_date, dt.time(0, 0, 0), tzinfo=CST)
    remaining = max(0.0, (next_midnight - now_cst).total_seconds())
    return next_midnight, remaining


def format_duration(seconds: float) -> str:
    total = int(max(0, round(seconds)))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
