---
description: List Apple Photos album names with icloud-photo-export-local. Accepts an optional keyword argument for filtering.
---

# List Albums

If the user supplied an argument, treat it as a substring filter and run:

```bash
icloud-photo-export-local albums list --match "$ARGUMENTS"
```

If the user supplied no argument, run:

```bash
icloud-photo-export-local albums list
```

Return the matching album names and the count. Do not export anything in this command.
