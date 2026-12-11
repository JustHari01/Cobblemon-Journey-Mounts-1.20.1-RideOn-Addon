# Porting notes

## Evidence and source scope

- The examined Journey Mounts 1.7.2 JAR is a resource/data package with 958 ZIP entries and no `.class` files.
- Its data contains 267 riding profile files: 226 in core generation directories, 31 under `ccclegends`, and 10 under `missingmon`.
- The separate CCC compatibility archive is excluded because it carries its own license and asset-permission terms.
- The upstream project reports MIT licensing and credits FactionVoid. The distributed JAR did not contain a `LICENSE` file; the project-page license declaration is the licensing evidence used here.
- REA 7.1.0 was used to inspect the upstream JAR and resource-pack inventories. Direct archive comparison found 343 upstream geometry files; 217 share a path with Cobblemon 1.5.2 models but differ, and 126 have no matching 1.5.2 model. The port therefore does not copy these overrides.

## Conversion rules

- Only the 226 core profiles are considered, and the converter can cross-check each target against a local Cobblemon 1.5.2 archive.
- Journey Mounts seat positions are converted into Ride On's per-pose offsets, including extra seats.
- `SPEED` rating-range midpoints are divided by 50 to create relative Ride On per-medium speed multipliers. Missing mediums receive a zero speed multiplier.
- `LAND`, `LIQUID`, and `AIR` map to Ride On land, water, and air speeds respectively.
- `STAND`, `WALK`, `SWIM`, `FLOAT`, `HOVER`, `FLY`, and `GLIDE` map to the closest available Ride On seat states. `SWIM` supplies both surface-swimming and diving offsets. `FLY` takes precedence over `GLIDE` when a profile has both because Ride On exposes one flying offset state.
- Journey Mounts' behavior keys, ride sounds, and separate acceleration/jump/skill/stamina ranges have no equivalent per-species fields in the 1.20.1 Ride On data format and are not reproduced.

## Test boundary

No client or server launch has been performed for this addon. A successful resource conversion or JAR build would not establish live ride behavior or visual seat alignment.
