from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple
import datetime


def _to_minutes(t: Any) -> int:
    """Convert a time (datetime.time or 'HH:MM' string) to minutes since 00:00."""
    if isinstance(t, datetime.time):
        return t.hour * 60 + t.minute
    if isinstance(t, str):
        dt = datetime.datetime.strptime(t.strip(), "%H:%M")
        return dt.hour * 60 + dt.minute
    raise ValueError("Unsupported time format: must be datetime.time or 'HH:MM' string")


@dataclass
class _Interval:
    start: int
    end: int
    data: Any


class IntervalNode:
    """Simple interval tree node for overlap queries.

    This is a recursive implementation using a center point. It's efficient
    for our moderate-sized schedule lists and avoids an external dependency.
    """

    def __init__(self, intervals: List[_Interval]):
        if not intervals:
            self.center = None
            self.intervals = []
            self.left = None
            self.right = None
            return

        starts = [iv.start for iv in intervals]
        ends = [iv.end for iv in intervals]
        self.center = (max(starts) + min(ends)) // 2

        left_list: List[_Interval] = []
        right_list: List[_Interval] = []
        center_list: List[_Interval] = []

        for iv in intervals:
            if iv.end < self.center:
                left_list.append(iv)
            elif iv.start > self.center:
                right_list.append(iv)
            else:
                center_list.append(iv)

        self.intervals = center_list
        self.left = IntervalNode(left_list) if left_list else None
        self.right = IntervalNode(right_list) if right_list else None

    def query(self, start: int, end: int) -> List[_Interval]:
        """Return intervals that overlap [start, end)."""
        result: List[_Interval] = []
        if self.center is None:
            return result

        # check center intervals
        for iv in self.intervals:
            if iv.start < end and start < iv.end:
                result.append(iv)

        if start <= self.center and self.left is not None:
            result.extend(self.left.query(start, end))
        if end >= self.center and self.right is not None:
            result.extend(self.right.query(start, end))

        return result


def detect_schedule_conflict(schedules: Iterable[Dict]) -> List[Dict]:
    """Detect schedule conflicts.

    Input: iterable of schedule dicts with keys:
      - hari (str)
      - jam_mulai (datetime.time or 'HH:MM')
      - jam_selesai (datetime.time or 'HH:MM')
      - ruangan (str)
      - dosen (str or id)

    Output: list of conflicts where each conflict is a dict containing:
      - type: 'room_conflict' | 'lecturer_conflict' | 'time_overlap'
      - affected_schedules: [sched1, sched2]

    Algorithm: for each day, build an interval tree and query overlaps. For
    every overlapping pair we classify the conflict by the rules:
      1) same day AND time overlap AND same room -> room_conflict
      2) same day AND time overlap AND same lecturer -> lecturer_conflict
      3) otherwise time_overlap
    """

    # Normalize and group by day
    by_day: Dict[str, List[Tuple[int, int, Dict, int]]] = {}
    for idx, s in enumerate(schedules):
        if not all(k in s for k in ("hari", "jam_mulai", "jam_selesai", "ruangan", "dosen")):
            raise ValueError("Each schedule must include hari, jam_mulai, jam_selesai, ruangan, dosen")

        start = _to_minutes(s["jam_mulai"])
        end = _to_minutes(s["jam_selesai"])
        if end <= start:
            raise ValueError("jam_selesai must be after jam_mulai")

        by_day.setdefault(s["hari"], []).append((start, end, s, idx))

    conflicts = []
    seen_pairs = set()

    for hari, intervals_raw in by_day.items():
        intervals = [_Interval(start, end, (sched, idx)) for (start, end, sched, idx) in intervals_raw]
        tree = IntervalNode(intervals)

        for iv in intervals:
            overlapping = tree.query(iv.start, iv.end)
            for ov in overlapping:
                if ov is iv:
                    continue
                # enforce ordered pair to avoid duplicates
                a_idx = iv.data[1]
                b_idx = ov.data[1]
                if a_idx >= b_idx:
                    continue
                pair_key = (a_idx, b_idx)
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)

                a_sched = iv.data[0]
                b_sched = ov.data[0]

                # classification
                if a_sched["ruangan"] == b_sched["ruangan"]:
                    ctype = "room_conflict"
                elif a_sched["dosen"] == b_sched["dosen"]:
                    ctype = "lecturer_conflict"
                else:
                    ctype = "time_overlap"

                conflicts.append({"type": ctype, "affected_schedules": [a_sched, b_sched]})

    return conflicts


__all__ = ["detect_schedule_conflict"]
