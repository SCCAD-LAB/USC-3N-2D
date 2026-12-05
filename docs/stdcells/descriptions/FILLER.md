+++
title = "Filler"
category = "physical"
priority = "P0"
planned_drives = ["x1", "x2", "x4", "x8", "x16"]
+++

Filler cells close gaps between placed cells, keeping the wells, implants and power rails continuous. Here the drive suffix is the width in sites (the site is 0.042 µm wide): `FILLERx1` = 1 site, …, `FILLERx16` = 16 sites. A 1-site filler is needed for every placement to be legal. Fillers have no `.lib` timing.
