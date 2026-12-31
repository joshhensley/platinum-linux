# Crisp Charcoal at 12 pixels

Copy 99-platinum-charcoal.conf into ~/.config/fontconfig/conf.d/ and sign out and back in. For a custom XDG_CONFIG_HOME, use its fontconfig/conf.d folder. Remove the file and sign in again to undo.

The rule uses full hinting and monochrome edges for Platinum’s Charcoal.ttf at 12 physical pixels. It affects any app that uses that exact file at that size. Other sizes, Geneva labels and the Smooth and Large Text profiles retain their existing rendering. Applications can override Fontconfig. This is optional and is not installed by the packages.

RC7 includes this choice in **Platinum → Customize… → Fonts**. Use that control for RC7 and later. Remove the earlier manual rule before switching to Smooth.
