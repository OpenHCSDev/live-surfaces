"""Reader-local row bounds and scrolling, independent of any display toolkit."""

from abc import abstractmethod

from live_surfaces.projection import SurfaceRepaint
from live_surfaces.surface import TextSurface


class SurfaceViewport(SurfaceRepaint):
    """A reader's window onto borrowed rows; scrolling never mutates their resource."""

    surface: TextSurface

    def retire(self) -> None:
        """A plain viewport holds no resources; borrowing readers release theirs here."""

    @property
    def first_row(self) -> int:
        return 0

    @property
    def visible_rows(self) -> int:
        return self.surface.row_count

    def scroll_rows(self, delta: float) -> bool:
        """An unbounded reader leaves scrolling to its surrounding history."""
        return False


class BoundedSurfaceViewport(SurfaceViewport):
    """A finite reader retains a fractional wheel offset and shares no scroll position."""

    _top_row: float = 0.0

    @property
    @abstractmethod
    def max_rows(self) -> int:
        """The row limit supplied by this reader's configuration."""

    @property
    def visible_rows(self) -> int:
        return min(self.max_rows, self.surface.row_count)

    @property
    def last_start(self) -> int:
        return max(0, self.surface.row_count - self.visible_rows)

    @property
    def first_row(self) -> int:
        return int(min(self._top_row, self.last_start))

    def scroll_rows(self, delta: float) -> bool:
        top = min(self._top_row, self.last_start)
        moved = max(0.0, min(top + delta, self.last_start))
        if moved == top:
            return False
        self._top_row = moved
        if int(top) != int(moved):
            self.repaint_all()
        return True
