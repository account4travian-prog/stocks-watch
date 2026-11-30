"""Session calendar built from Archive facts (Worker B).

The calendar is derived exclusively through Worker A's documented Archive
API (``visible_facts(cutoff_us, instrument_id=None, field=None)``), under
DUAL ELIGIBILITY (Jordan's decision, 2026-11-28): session EXISTENCE facts
derive eligibility from the published exchange calendar; all PRICE facts
(closes) stay gated at their own ``ts_recv``.  Nothing about price
eligibility loosens -- this module changes only how the base session set
is read; price paths live in ``pit.clock`` / ``pit.archive`` and are
untouched.

- Sessions are facts with ``field == "session"`` and ``economic_key`` the
  session date ``YYYY-MM-DD``.  ``value_text`` may be ``"regular"``,
  ``"session"`` or ``"early_close"`` (an early close is still a session).
  A session whose recorded ``value_int`` is 0 is not a session.
- Amendments are facts with ``field == "calendar_notice"`` and
  ``economic_key`` the AFFECTED session date.  ``value_text`` is either a
  plain token (``"closure"`` / ``"closed"`` / ``"cancel"`` removes the
  session; ``"open"`` / ``"add_session"`` adds it) or a JSON object such as
  ``{"action": "closure", "session": "2025-01-09", "reason": "..."}``.

DERIVATION -- why session existence is NOT read at the origin cutoff
--------------------------------------------------------------------
The sealed real archive's session facts carry no calendar-publication
bound.  They were ingested by the Phase 2 statistics adapter from the
tape, and each session fact's stored ``eligible_us`` is a tape-derived
stamp: that session's own last ``ts_recv`` (about 20:00 UTC on the
session day).  Read at an origin cutoff, that stamp hides every FUTURE
session -- no horizon target is ever projectable -- even though the
session's existence was knowable long before it traded.

The calendar layer therefore derives existence-eligibility in TWO
CLASSES, keyed on the stamp of the FIRST listing of each session (the
earliest non-tombstone version of the session key by source sequence,
read via ``archive.fact_history``).  Listed-ness itself is decided
first, by an as-of read of the ``session`` facts at a far-future bound
(``_LISTING_BOUND_US``) applying the Archive's own winner / tombstone /
quarantine semantics (see the caveat below); the class rule then sets
WHEN a listed session's existence becomes eligible:

- TAPE-STAMPED class -- the first listing's stamp falls within the
  session's own day in America/New_York ([midnight ET on the session
  date, midnight ET on the next day)).  That is exactly the sealed
  archive's shape: the statistics adapter stamps ``release_upper`` with
  the session's own last ``ts_recv``, so the stamp could only have been
  produced by the session's own trading.  A record that exists because
  the session traded evidences a listing in the standing published
  exchange calendar (design sections 2 / 4.3: scheduled sessions are
  seeded from exchange-published calendars, knowable in advance; the
  standing annual calendar is public before the periods it covers),
  whose publication bound precedes every origin that can project the
  session -- for the sealed archive, it precedes the replay window.
  Existence is therefore eligible at EVERY cutoff.  The within-day
  test is what identifies a tape stamp: a calendar published in
  advance cannot be stamped by the session's own trading, and a stamp
  produced by that trading cannot be a publication bound.
- PUBLICATION-STAMPED class -- the first listing's stamp falls outside
  its own session day.  The stamp then IS the publication bound of the
  calendar version that first lists the session, and existence is
  eligible only at cutoffs strictly after it (the Archive's usual
  strict-before rule: bound < cutoff).  Phase 1 fixtures live here:
  they stamp session facts with a calendar-publication eligibility
  (an EARLY bound before all sessions), so their sessions are listed
  at every fixture cutoff, exactly as under the old cutoff read.  A
  retroactive listing stamped long after its session -- a future
  calendar file appended later, e.g. a 2025-03-03 session first
  published 2026-01-05 -- is NOT visible at earlier origins: design
  section 5's prefix rule (later records, future calendar files
  included, must not alter earlier slices).

Amendments (notices) keep ANNOUNCEMENT eligibility, exactly as before:
they are read at the true cutoff and applied in deterministic content
order, a closure discarding and an open adding its session.  That is the
asymmetry that matters (design section 2): a closure notice announced on
Dec 30 removes Jan 9 only for cutoffs after the notice became eligible.
An origin decided before the notice still projects Jan 9 as its ordinal
target; after the notice, a timestamped target amendment records the
moved target.

TOMBSTONE / CONFLICT CAVEAT (honest limit of the listed-ness gate):
listed-ness is the REALIZED listing set.  If a session key's winning
version at the far bound is a tombstone, or the key is excluded by the
Archive's F1 same-sequence-conflict rule, the session is not listed at
ANY cutoff -- including cutoffs before the tombstone's (or the
conflicting version's) own eligibility.  The enumeration therefore
changes when a tombstoned session disappears: a session removed by a
later tombstone vanishes from earlier-known calendars too, unlike a
notice-driven closure, which remains cutoff-relative.  (The two-class
existence bound above applies only to sessions that pass this gate;
it does not resurrect an unlisted key at any cutoff.)  No such
tombstone or conflict exists in the sealed real archive (0 tombstones,
verified at smoke-run intake), so the caveat is a stated limit, not an
observed effect there.

KNOWN LIMIT (never-traded sessions): a closure announced later for a
session that never traded cannot appear as a pre-announcement session
under this derivation.  Example: 2025-01-09 in the real archive has NO
session fact (no tape that day, so the adapter recorded no listing), so
it is absent from the base set at every cutoff, before and after its
closure announcement alike.  The realized listing set IS the calendar.
The amendment mechanism is unaffected where a listing and a notice both
exist (the Phase 1 Jan-9 fixture: listed session + closure notice gives
the full before/after asymmetry).

Notice dicts carry a stable content-derived ``notice_id`` (see
``_stable_notice_id``), never the Archive's surrogate ``fact_id``: no
consumer of ``Calendar.notices`` can receive an ingest-order-dependent
identifier.
"""
import hashlib
import json
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

CHICAGO = ZoneInfo("America/Chicago")
NEW_YORK = ZoneInfo("America/New_York")
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

FIELD_SESSION = "session"
FIELD_NOTICE = "calendar_notice"

# Far-future as-of bound for enumerating the recorded session listing set
# (dual eligibility: see the module docstring's DERIVATION section).  The
# same bound pit.clock._candidate_sessions and pit.book's realized
# calendar already use for ever-recorded / realized reads.
_LISTING_BOUND_US = 1 << 62

_CLOSE_TOKENS = {"closure", "closed", "close", "cancel", "cancelled", "remove"}
_OPEN_TOKENS = {"open", "add_session", "add", "special_open"}


def us_from_dt(dt):
    """Integer microseconds UTC for an aware datetime (exact arithmetic)."""
    return (dt - EPOCH) // timedelta(microseconds=1)


def dt_from_us(us):
    return EPOCH + timedelta(microseconds=int(us))


def session_pm_cutoff_us(session):
    """22:00 America/Chicago on the session date, as integer us UTC."""
    d = date.fromisoformat(session)
    return us_from_dt(datetime.combine(d, time(22, 0), tzinfo=CHICAGO))


def session_am_boundary_us(session):
    """07:00 America/Chicago on the session date, as integer us UTC."""
    d = date.fromisoformat(session)
    return us_from_dt(datetime.combine(d, time(7, 0), tzinfo=CHICAGO))


def _session_day_window_us(session):
    """[midnight ET on ``session``, midnight ET on the next day), in us.

    Each midnight is localized separately, so DST transition days span
    23 or 25 hours.  None when ``session`` is not an ISO date.
    """
    try:
        d = date.fromisoformat(session)
    except (ValueError, TypeError):
        return None
    start = us_from_dt(datetime.combine(d, time(0, 0), tzinfo=NEW_YORK))
    end = us_from_dt(datetime.combine(d + timedelta(days=1), time(0, 0),
                                      tzinfo=NEW_YORK))
    return (start, end)


def _first_listing_stamp(archive, winner):
    """``eligible_us`` of the first listing of the winner's session key:
    the earliest non-tombstone version by source sequence, via
    ``archive.fact_history`` (which orders by source sequence, then
    fact id).  Falls back to the winning version's own stamp when the
    archive exposes no history."""
    history = getattr(archive, "fact_history", None)
    if history is not None:
        versions = history(winner.get("instrument_id"), FIELD_SESSION,
                           winner["economic_key"])
        for version in versions or ():
            if not version.get("tombstone"):
                return version.get("eligible_us")
    return winner.get("eligible_us")


def _existence_bound_us(archive, winner):
    """Existence bound for one LISTED session (dual eligibility).

    None means the tape-stamped class: the first listing's stamp falls
    within the session's own America/New_York day, so the record exists
    because the session traded and its existence (a standing published
    calendar listing) is eligible at every cutoff.  Otherwise the stamp
    is the publication bound of the calendar version that first listed
    the session, and existence is eligible strictly after it.
    """
    stamp = _first_listing_stamp(archive, winner)
    if stamp is None:
        return None
    window = _session_day_window_us(winner["economic_key"])
    if window is not None and window[0] <= stamp < window[1]:
        return None
    return stamp


def _canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def _stable_notice_id(fact, kind, session, reason):
    """Content-derived notice identifier (F3 residual fix).

    SHA-256 of the canonical JSON of the notice's own visible content:
    the affected session, the notice kind, the announced/eligible time,
    the reason, the instrument, and the ``source_revision_key`` when the
    fact carries one (the ``visible_facts`` dicts do not currently expose
    it, so it falls back to None and the remaining content fields still
    pin the identity).  Identical content yields the identical identifier
    regardless of ingest order: no surrogate ``fact_id`` (or any other
    DB-row identifier) enters the derivation.
    """
    payload = {
        "instrument_id": fact.get("instrument_id"),
        "session": session,
        "kind": kind,
        "eligible_us": fact.get("eligible_us"),
        "reason": reason,
        "source_revision_key": (fact.get("source_revision_key")
                                or fact.get("source_revision")),
    }
    return hashlib.sha256(_canonical_bytes(payload)).hexdigest()


def _parse_notice(fact):
    """Normalize a calendar_notice fact to a dict, or None if unparsable."""
    text = fact.get("value_text")
    action = None
    session = fact.get("economic_key")
    reason = None
    if text:
        try:
            obj = json.loads(text)
        except (ValueError, TypeError):
            obj = None
        if isinstance(obj, dict):
            action = obj.get("action") or obj.get("kind")
            session = obj.get("session") or session
            reason = obj.get("reason")
        else:
            action = text.strip().lower()
    if action is None:
        return None
    action = action.strip().lower()
    if action in _CLOSE_TOKENS:
        kind = "closure"
    elif action in _OPEN_TOKENS:
        kind = "open"
    else:
        return None
    return {
        "kind": kind,
        "session": session,
        "eligible_us": fact.get("eligible_us"),
        "notice_id": _stable_notice_id(fact, kind, session, reason),
        "reason": reason,
    }


class Calendar:
    """The session list as knowable at one cutoff, plus applied notices."""

    def __init__(self, sessions, notices=(), cutoff_us=None):
        self.sessions = sorted(set(sessions))
        self._set = set(self.sessions)
        self.notices = list(notices)
        self.cutoff_us = cutoff_us

    # -- construction from the Archive ------------------------------------
    @classmethod
    def from_archive(cls, archive, cutoff_us, instrument_id=None):
        # DUAL ELIGIBILITY -- base session EXISTENCE (module docstring,
        # DERIVATION).  Listed-ness comes from the recorded listing set
        # at the far-future bound: visible_facts there applies the
        # Archive's own winner/tombstone/quarantine semantics, so a key
        # whose winning version is a tombstone, or that is excluded by
        # the F1 same-sequence-conflict rule, is not listed.  Each
        # listed session is then gated by its two-class existence
        # bound: tape-stamped listings (first stamp within the
        # session's own ET day -- the sealed archive's tape-derived
        # stamps) are eligible at every cutoff; publication-stamped
        # listings are eligible only strictly after the publication
        # bound of the calendar version that first listed them.
        # Notices below are still read at the TRUE cutoff
        # (announcement eligibility).
        base = []
        for fact in archive.visible_facts(_LISTING_BOUND_US, instrument_id,
                                          FIELD_SESSION):
            if fact.get("tombstone"):
                continue
            if fact.get("value_int") is not None and fact.get("value_int") == 0:
                continue
            bound = _existence_bound_us(archive, fact)
            if bound is not None and bound >= cutoff_us:
                continue
            base.append(fact["economic_key"])
        notices = []
        sessions = set(base)
        raw = archive.visible_facts(cutoff_us, instrument_id, FIELD_NOTICE)
        # Deterministic content order (never ingest/row order): apply
        # notices by eligibility, ties broken by their visible content,
        # so Calendar.notices is a pure function of visible content.
        for fact in sorted(raw, key=lambda f: (f.get("eligible_us") or 0,
                                               f.get("economic_key") or "",
                                               f.get("value_text") or "")):
            if fact.get("tombstone"):
                continue
            notice = _parse_notice(fact)
            if notice is None or not notice["session"]:
                continue
            notices.append(notice)
            if notice["kind"] == "closure":
                sessions.discard(notice["session"])
            else:
                sessions.add(notice["session"])
        return cls(sorted(sessions), notices, cutoff_us)

    @classmethod
    def sessions_known_at(cls, archive, cutoff_us, instrument_id=None):
        """Session list as knowable at ``cutoff_us``: the recorded listing
        set, each listed session gated by its two-class existence bound
        (tape-stamped listings eligible at every cutoff;
        publication-stamped listings strictly after their publication
        bound; see the module docstring), as amended by the notices
        eligible strictly before ``cutoff_us``."""
        return cls.from_archive(archive, cutoff_us, instrument_id).sessions

    # -- ordinal helpers ----------------------------------------------------
    def __contains__(self, session):
        return session in self._set

    def __len__(self):
        return len(self.sessions)

    def index(self, session):
        return self.sessions.index(session)

    def nth_subsequent_session(self, origin_session, n):
        """The n-th session strictly after ``origin_session``, or None."""
        if n < 1:
            raise ValueError("horizon must be >= 1")
        try:
            i = self.sessions.index(origin_session)
        except ValueError:
            return None
        j = i + n
        return self.sessions[j] if j < len(self.sessions) else None

    def projected_target_date(self, origin_session, horizon):
        return self.nth_subsequent_session(origin_session, horizon)

    # Alias matching the design wording.
    target_session = projected_target_date

    def next_session(self, session):
        return self.nth_subsequent_session(session, 1)

    def previous_sessions(self, origin_session, count):
        """Up to ``count`` sessions strictly before origin, ascending."""
        try:
            i = self.sessions.index(origin_session)
        except ValueError:
            return []
        return self.sessions[max(0, i - count):i]

    # -- amendments ---------------------------------------------------------
    def target_amendments(self, later_calendar, origin_session, horizons):
        """Target amendments moving from this (earlier-known) calendar to a
        later-known calendar, for one origin and the given horizons.

        Each amendment is timestamped with the eligibility of the notice
        that caused the change (the earliest closure/open notice in the
        later calendar affecting the old or new target), per design sec. 2.
        """
        amendments = []
        for h in horizons:
            old = self.nth_subsequent_session(origin_session, h)
            new = later_calendar.nth_subsequent_session(origin_session, h)
            if old == new:
                continue
            stamp = None
            for notice in later_calendar.notices:
                if notice["session"] in (old, new):
                    stamp = notice["eligible_us"]
                    break
            amendments.append({
                "type": "target_amendment",
                "origin_session": origin_session,
                "horizon": h,
                "old_target_session": old,
                "new_target_session": new,
                "notice_eligible_us": stamp,
                "reason": "unscheduled_closure" if new is None or (old is not None and new > old)
                          else "calendar_amendment",
            })
        return amendments


def amendment_application(earlier_calendar, later_calendar, origin_session, horizons):
    """Module-level form of Calendar.target_amendments."""
    return earlier_calendar.target_amendments(later_calendar, origin_session, horizons)
