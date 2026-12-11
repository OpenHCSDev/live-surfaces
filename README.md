# Live surfaces

Shared live-display state for terminal screens and interactive HUDs, used by model and comms.

The terminal engine is hoisted from the comms client, not copied. It owns ANSI parsing, styled text, main/alternate buffers, scrollback, cursor modes, key encoding, and damage. Native frontends own painting and event scheduling; model-specific game controls remain in model.

```python
from live_surfaces.terminal.ansi import TerminalState
```

Declaration families live in `metaclass_registry.declared_family`, below both this library and Core. This library does not depend on the bus, a GUI toolkit, or training code.

## Styled HUDs

`RichSurface` materializes Rich content into the same borrowed `SurfaceRow` contract as terminals. `RecordSurface` keeps a captured native record as its content source. Spans, links and Rich metadata survive rendering; unchanged rows retain their revisions. Document-row damage and independent subscriptions use the shared projection and reader-scope contracts. `SurfaceDamage` also supplies the terminal and buffer damage contracts without changing their coordinate-specific painters.

## Integration work

Terminal/model consumers and the retained team-board provider have scoped real-consumer evidence. Message-carried provider references, the NRA HUD provider, grouped configuration and shared Core execution lifetime are still being integrated. Source application, full audits and installed acceptance are separate.

## License and origin

The terminal code originated in OpenHCSDev/toad (upstream Batrachian Toad). Its GNU Affero General Public License version 3 is preserved in `LICENSE`; moving the code does not relicense it. New work in this repository uses the same license.
