# Cobblemon Journey Mounts: Ride On Addon (UNOFFICIAL)

An unofficial Minecraft 1.20.1 Fabric compatibility addon that converts the core ride profiles from Cobblemon Journey Mounts 1.7.2 into the data format used by the 1.20.1 Cobblemon: Ride On port.

## Requirements

- Minecraft 1.20.1
- Fabric Loader 0.15.11 or newer
- Fabric API
- Cobblemon 1.5.2 for Minecraft 1.20.1
- Cobblemon: Ride On for Minecraft 1.20.1

Install the addon on both client and server. The Ride On mod supplies the riding code; this project supplies compatible species profiles.

## What is adapted

- 226 core species profiles from Journey Mounts 1.7.2 that are present in Cobblemon 1.5.2
- Primary and additional passenger seats
- Seat offsets translated for standing, walking, swimming, diving, hovering, suspended, and flying poses
- Journey Mounts speed ratings translated into Ride On land, water, and air speed modifiers

The `CCC Legends` and `MissingMons` compatibility profiles are excluded. The addon does not redistribute Journey Mounts' 1.21.1 model overrides or resource-pack assets; those models target newer Cobblemon assets and could replace or break 1.20.1 models.

## Compatibility limits

This is a data adapter, not a port of Cobblemon 1.7.1's native riding implementation. Ride On controls movement and stamina. Journey Mounts' separate acceleration, jump, skill, and stamina rating ranges are not represented by Ride On's per-species data format. Species movement permissions continue to follow Cobblemon 1.5.2 and Ride On behavior.

This initial release has not been verified in a live client. Treat it as Alpha until the client and server behavior are checked together.

## Build

Requires Java 17 or newer. Build with the included Gradle Wrapper:

- Windows: `gradlew.bat build`
- macOS/Linux: `./gradlew build`

The output JAR is written to `build/libs/`.

To regenerate the profiles from the original Journey Mounts JAR and a Cobblemon 1.5.2 JAR:

```text
python tools/convert_upstream.py --journey-mounts path/to/cobblemon-journey-mounts-1.7.2.jar --cobblemon path/to/cobblemon-fabric-1.5.2+1.20.1.jar --output src/main/resources
```

The upstream JAR is not included in this repository.

## Credits and license

Cobblemon Journey Mounts was created by FactionVoid and is listed under the MIT License. This addon is unofficial and is not affiliated with or endorsed by FactionVoid, the Cobblemon team, or the Cobblemon: Ride On author. The original Journey Mounts project and its compatibility credits are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The original Journey Mounts profile data remains credited to its author and is distributed under the upstream MIT license. The converter, new project icon, and other port files are also distributed under this project's MIT license.

AI assistance was used to inspect the upstream data, write the compatibility converter, prepare the port documentation and release metadata, and create the original project icon.
