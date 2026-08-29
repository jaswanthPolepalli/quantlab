"""
quantlab_evidence.search
=========================
Full-text and structured evidence search.

The :class:`EvidenceSearchEngine` works entirely in-memory over an iterable
of :class:`~quantlab_evidence.evidence.Evidence` records.  It is designed to
be called by the store after it has assembled the candidate set.

Search strategies
-----------------
1. **Structured query** – evaluated via :func:`~quantlab_evidence.query.matches`.
2. **Text search**      – matches ``notes`` and tag values (case-insensitive).
3. **Combined**         – structured AND text (default when both are provided).

The engine returns results in reverse-chronological order (newest first) by
default, with an optional cap via ``EvidenceQuery.max_results``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from quantlab_evidence.query import EvidenceQuery, matches

if TYPE_CHECKING:
    from quantlab_evidence.evidence import Evidence


class EvidenceSearchEngine:
    """Stateless search engine over an iterable of Evidence records.

    Parameters
    ----------
    evidence_iter:
        Any iterable of :class:`~quantlab_evidence.evidence.Evidence` objects.
    """

    def __init__(self, evidence_iter: list["Evidence"]) -> None:
        self._evidence: list[Evidence] = list(evidence_iter)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def query(
        self,
        q: EvidenceQuery,
        *,
        text: str | None = None,
    ) -> list["Evidence"]:
        """Execute a structured query with optional text search.

        Parameters
        ----------
        q:
            Declarative filter specification.
        text:
            Optional free-text search term applied to ``notes`` and ``tags``
            (case-insensitive substring match).

        Returns
        -------
        list[Evidence]
            Filtered list, newest-first, capped at ``q.max_results`` when > 0.
        """
        results: list[Evidence] = []

        for ev in self._evidence:
            if not matches(ev, q):
                continue
            if text is not None and not _text_matches(ev, text):
                continue
            results.append(ev)

        # Sort newest-first
        results.sort(key=lambda e: e.created_at, reverse=True)

        if q.max_results > 0:
            results = results[: q.max_results]

        return results

    def search_text(self, text: str) -> list["Evidence"]:
        """Simple text search across all evidence (no structural filter).

        Parameters
        ----------
        text:
            Case-insensitive substring matched against ``notes``, ``tags``,
            and ``experiment_id``.
        """
        if not text or not text.strip():
            return list(self._evidence)

        results = [ev for ev in self._evidence if _text_matches(ev, text)]
        results.sort(key=lambda e: e.created_at, reverse=True)
        return results

    def filter_by(self, **kwargs: Any) -> list["Evidence"]:
        """Convenience wrapper – build a query from kwargs and execute it.

        Only fields present in :class:`~quantlab_evidence.query.EvidenceQuery`
        are accepted.

        Examples
        --------
        >>> engine.filter_by(experiment_id="exp-1", tags=["production"])
        """
        q = EvidenceQuery(**kwargs)
        return self.query(q)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _text_matches(evidence: "Evidence", text: str) -> bool:
    """Return True when ``text`` (case-insensitive) appears in searchable fields."""
    term = text.lower()
    if term in evidence.notes.lower():
        return True
    if any(term in tag.lower() for tag in evidence.tags):
        return True
    if term in evidence.experiment_id.lower():
        return True
    if term in evidence.hypothesis_id.lower():
        return True
    return False
