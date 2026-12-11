"""Document-coordinate repaint contracts; toolkits own pixels and scheduling."""

from abc import ABC, abstractmethod


class SurfaceRepaint(ABC):
    """A native projection repaints only the document rows it is showing."""

    @abstractmethod
    def repaint_all(self) -> None:
        """Repaint the current viewport."""

    @abstractmethod
    def repaint_rows(self, start: int, stop: int) -> None:
        """Repaint this half-open document row interval, clipped to the viewport."""
