# Live surfaces

Shared live-display state for terminal screens and interactive HUDs, used by model and comms.

The terminal engine is hoisted from the comms client, not copied. It owns ANSI parsing, styled text, main/alternate buffers, scrollback, cursor modes, key encoding, and damage. Native frontends own painting and event scheduling; model-specific game controls remain in model.

```python
from live_surfaces.terminal.ansi import TerminalState
```

Declaration families live in `metaclass_registry.declared_family`, below both this library and Core. This library does not depend on the bus, a GUI toolkit, or training code.

## Integration work

The initial owner extraction is implemented. Shared terminal/HUD projections, message delivery, and grouped configuration are being integrated. A source extraction is not a claim that all frontends or model consumers have been exercised.

## License and origin

The terminal code originated in OpenHCSDev/toad (upstream Batrachian Toad). Its GNU Affero General Public License version 3 is preserved in `LICENSE`; moving the code does not relicense it. New work in this repository uses the same license.
