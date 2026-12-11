"""Changed rows share one contract; each coordinate domain supplies its painter."""

from abc import abstractmethod
from dataclasses import dataclass

from metaclass_registry.declared_family import DeclaredFamily

from live_surfaces.projection import SurfaceRepaint


class SurfaceDamage[Painter](DeclaredFamily, affix="Damage"):
    """A change owns how its native projection is invalidated."""

    @abstractmethod
    def changes_anything(self) -> bool: ...

    @abstractmethod
    def repaint(self, view: Painter) -> None: ...


@dataclass(frozen=True)
class SurfaceRowRange:
    """A half-open interval in document row coordinates."""

    start: int
    stop: int


@dataclass(frozen=True)
class SurfaceRowsDamage(SurfaceDamage[SurfaceRepaint]):
    """Only these document intervals changed; an empty set changes nothing."""

    rows: tuple[SurfaceRowRange, ...]

    def changes_anything(self) -> bool:
        return bool(self.rows)

    def repaint(self, view: SurfaceRepaint) -> None:
        for interval in self.rows:
            view.repaint_rows(interval.start, interval.stop)


@dataclass(frozen=True)
class WholeSurfaceDamage(SurfaceDamage[SurfaceRepaint]):
    """Document geometry changed, including rows which no longer exist."""

    def changes_anything(self) -> bool:
        return True

    def repaint(self, view: SurfaceRepaint) -> None:
        view.repaint_all()
