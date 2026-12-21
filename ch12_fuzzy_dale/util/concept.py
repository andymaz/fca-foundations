from typing import List
from element import Element


class Concept:
    """Represents a two-sided formal concept containing a fuzzy extent and intent."""

    def __init__(self, extent: List[Element], intent: List[Element]):
        self._extent = extent
        self._intent = intent

    @property
    def extent(self) -> List[Element]:
        return self._extent

    @property
    def intent(self) -> List[Element]:
        return self._intent

    def to_str_extent(self) -> List[str]:
        return [str(e) for e in self.extent]

    def to_str_intent(self) -> List[str]:
        return [str(e) for e in self.intent]

    def __str__(self) -> str:
        extent_str = ', '.join(str(e) for e in self.extent)
        intent_str = ', '.join(str(e) for e in self.intent)
        return f'<{{{extent_str}}}, {{{intent_str}}}>'

    def str(self) -> str:
        """Explicit string method to support legacy call sites in the pipeline."""
        return self.__str__()

    def __repr__(self) -> str:
        return f"Concept(extent={self.extent!r}, intent={self.intent!r})"
