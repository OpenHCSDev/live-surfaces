"""Translate the terminal's two buffer bands into its one shared document."""

from dataclasses import dataclass
from itertools import groupby

from live_surfaces.projection import SurfaceRepaint
from live_surfaces.terminal.ansi.buffer import BufferRepaint, TerminalRepaint


@dataclass(frozen=True)
class DocumentBand(BufferRepaint):
    view: SurfaceRepaint
    offset: int
    height: int

    def whole(self) -> None:
        self.view.repaint_rows(self.offset, self.offset + self.height)

    def lines(self, line_numbers: set[int]) -> None:
        rows = sorted(row for row in line_numbers if 0 <= row < self.height)
        for _, group in groupby(enumerate(rows), key=lambda item: item[1] - item[0]):
            interval = tuple(row for _, row in group)
            self.view.repaint_rows(self.offset + interval[0], self.offset + interval[-1] + 1)


@dataclass(frozen=True)
class TerminalDocumentRepaint(TerminalRepaint):
    view: SurfaceRepaint
    main_height: int
    alternate_height: int

    def repaint_all(self) -> None:
        self.view.repaint_all()

    def buffer_repaints(self) -> tuple[DocumentBand, DocumentBand]:
        return (
            DocumentBand(self.view, 0, self.main_height),
            DocumentBand(self.view, self.main_height, self.alternate_height),
        )
