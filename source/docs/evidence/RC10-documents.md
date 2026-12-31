# RC10 document icon remaster

[Document family gallery](v1.0.0-rc.10/documents.png) · [Pixel checks](v1.0.0-rc.10/documents.txt) · [Visual audit](icon-remaster-direction.md)

Platinum's original [document generator](../../tools/document_icons.py) supplies nine variants for 63 icon names. It uses one folded-paper silhouette and a restrained edge, bevel and fold palette. Distinct lines, landscape, note, zip, link, play and question-mark motifs identify common file types. Empty files get a blank page. Generic files have an ellipsis, and the question mark is reserved for the unknown-file icon.

The aliases cover text, common photos, audio, video, archives and shortcut files. Named application and vendor-specific document icons such as PDF retain their artwork. Filesystem symbolic links still use the linked file's own icon and Xfce's emblem lookup. The paper drawings are original. Pinned upstream files and checksum records remain available for the icon names that still use them and for historical comparisons.

The [test](../../tests/icons/documents.py) checks shared silhouettes, four logical sizes, binary alpha, unique grayscale badge patterns and placement inside the page. It also renders the pictured 16px, 24px, 32px and 48px samples on light and dark backgrounds. The theme's integer enlargement and GTK name lookup checks cover the installed 1×–4× files.

~~~sh
python -B tests/icons/documents.py --gallery docs/evidence/v1.0.0-rc.10/documents.png
~~~
