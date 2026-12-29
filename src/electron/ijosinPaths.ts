// ----- Ijosin -----
// The app is called Ijosin Deck, but its settings stay in the "Ijosin" folder used before the rename,
// so churches keep their settings when they update. Imported first in index.ts.
import { app } from "electron"
import path from "path"

app.setPath("userData", path.join(app.getPath("appData"), "Ijosin"))
