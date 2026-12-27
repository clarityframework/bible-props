import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from atelier import Workshop
room=sys.argv[1]
model=Workshop(room)
if room=='cell':
    from masonry680 import envelope
    envelope(model)
    if '--shell' not in sys.argv:
        from cell import furnish
        furnish(model)
else:
    from hall import palace
    palace(model)
model.finish()
