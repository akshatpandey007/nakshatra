from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from nakshatra.core.enums.planet import Planet


@dataclass(frozen=True)
class DashaPeriod:
    lord: Planet
    start: date
    end: date
    level: int                              # 1=Maha, 2=Antar, 3=Pratyantar
    sub_periods: tuple[DashaPeriod, ...] = field(default_factory=tuple)

    def contains(self, on: date) -> bool:
        return self.start <= on < self.end

    def duration_remaining(self, on: date) -> tuple[int, int, int]:
        """Returns (years, months, days) remaining from `on` until self.end."""
        if on >= self.end:
            return (0, 0, 0)
        delta = self.end - on
        total_days = delta.days
        years, rem = divmod(total_days, 365)
        months, days = divmod(rem, 30)
        return (years, months, days)


@dataclass(frozen=True)
class DashaTimeline:
    birth_date: date
    maha_dashas: tuple[DashaPeriod, ...]    # all 9 from birth (120 years)

    def _find_maha(self, on: date) -> DashaPeriod | None:
        for md in self.maha_dashas:
            if md.contains(on):
                return md
        return None

    def _find_antar(self, on: date) -> DashaPeriod | None:
        md = self._find_maha(on)
        if md is None:
            return None
        for ad in md.sub_periods:
            if ad.contains(on):
                return ad
        return None

    def _find_pratyantar(self, on: date) -> DashaPeriod | None:
        ad = self._find_antar(on)
        if ad is None:
            return None
        for pd in ad.sub_periods:
            if pd.contains(on):
                return pd
        return None

    def current_snapshot(self, on: date) -> tuple[
        DashaPeriod | None,
        DashaPeriod | None,
        DashaPeriod | None,
    ]:
        """Return (maha, antar, pratyantar) active on `on`."""
        md = self._find_maha(on)
        ad = self._find_antar(on)
        pd = self._find_pratyantar(on)
        return md, ad, pd

    def next_maha(self, on: date) -> DashaPeriod | None:
        for i, md in enumerate(self.maha_dashas):
            if md.contains(on) and i + 1 < len(self.maha_dashas):
                return self.maha_dashas[i + 1]
        return None

    def next_antar(self, on: date) -> DashaPeriod | None:
        md = self._find_maha(on)
        if md is None:
            return None
        for i, ad in enumerate(md.sub_periods):
            if ad.contains(on):
                if i + 1 < len(md.sub_periods):
                    return md.sub_periods[i + 1]
                # last antar in this maha — first antar of next maha
                next_md = self.next_maha(on)
                if next_md and next_md.sub_periods:
                    return next_md.sub_periods[0]
        return None

    def next_pratyantar(self, on: date) -> DashaPeriod | None:
        ad = self._find_antar(on)
        if ad is None:
            return None
        for i, pd in enumerate(ad.sub_periods):
            if pd.contains(on):
                if i + 1 < len(ad.sub_periods):
                    return ad.sub_periods[i + 1]
                # last pratyantar — first of next antar
                next_ad = self.next_antar(on)
                if next_ad and next_ad.sub_periods:
                    return next_ad.sub_periods[0]
        return None
