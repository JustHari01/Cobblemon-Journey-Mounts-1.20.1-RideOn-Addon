#!/usr/bin/env python3
"""Convert core Journey Mounts riding profiles to Cobblemon Ride On data."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path
from typing import Any


PROFILE_RE = re.compile(
    r"^data/cobblemon/species_additions/(generation[1-9]a?)/([^/]+)\.json$"
)
SPECIES_RE = re.compile(r"^data/cobblemon/species/generation[1-9]a?/([^/]+)\.json$")
MODE_MAP = {"LAND": "land", "LIQUID": "water", "AIR": "air"}
POSE_MAP = {
    "STAND": ("DEFAULT",),
    "WALK": ("WALKING",),
    "SWIM": ("SWIMMING", "DIVING"),
    "FLOAT": ("SUSPENDED",),
    "HOVER": ("HOVERING",),
    "FLY": ("FLYING",),
    "GLIDE": ("FLYING",),
}


def read_json(archive: zipfile.ZipFile, name: str) -> dict[str, Any]:
    with archive.open(name) as stream:
        return json.loads(stream.read().decode("utf-8-sig"))


def species_name_map(archive: zipfile.ZipFile) -> dict[str, str]:
    names: dict[str, str] = {}
    for name in archive.namelist():
        match = SPECIES_RE.match(name)
        if not match:
            continue
        slug = match.group(1).lower()
        data = read_json(archive, name)
        names.setdefault(slug, str(data.get("name") or slug))
    return names


def vector(value: dict[str, Any] | None) -> tuple[float, float, float]:
    value = value or {}
    return (float(value.get("x", 0)), float(value.get("y", 0)), float(value.get("z", 0)))


def add(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def subtract(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def as_json_vector(value: tuple[float, float, float]) -> dict[str, float]:
    return {"x": round(value[0], 7), "y": round(value[1], 7), "z": round(value[2], 7)}


def convert_seat(seat: dict[str, Any]) -> dict[str, dict[str, float]]:
    origin = vector(seat.get("offset"))
    pose_positions: dict[str, tuple[float, float, float]] = {}
    for pose in seat.get("poseOffsets", []):
        position = add(origin, vector(pose.get("offset")))
        for pose_type in pose.get("poseTypes", []):
            pose_key = str(pose_type).upper()
            for ride_state in POSE_MAP.get(pose_key, ()):
                # Ride On has one flying state. Prefer FLY over GLIDE if both exist.
                if ride_state == "FLYING" and pose_key == "GLIDE" and "FLYING" in pose_positions:
                    continue
                pose_positions[ride_state] = position

    default = pose_positions.get("DEFAULT", origin)
    converted = {"DEFAULT": as_json_vector(default)}
    for state, position in pose_positions.items():
        if state != "DEFAULT":
            converted[state] = as_json_vector(subtract(position, default))
    return converted


def speed_multiplier(value: Any) -> float:
    if not isinstance(value, str):
        raise ValueError(f"Expected a Journey Mounts SPEED range string, got {value!r}")
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*", value)
    if not match:
        raise ValueError(f"Unrecognized Journey Mounts SPEED range: {value!r}")
    low, high = map(float, match.groups())
    return round(((low + high) / 2) / 50.0, 4)


def convert_profile(source: dict[str, Any], name: str) -> dict[str, Any]:
    riding = source.get("riding") or {}
    behaviours = riding.get("behaviours") or {}
    seats = riding.get("seats") or []
    if not seats:
        raise ValueError(f"Profile {source.get('target', name)} has no riding seats")

    result: dict[str, Any] = {
        "name": name,
        "enabled": True,
        "offsets": convert_seat(seats[0]),
        "additionalSeats": [convert_seat(seat) for seat in seats[1:]],
        "shouldRiderSit": True,
        "baseSpeedModifier": 1.0,
        "landSpeedModifier": 0.0,
        "waterSpeedModifier": 0.0,
        "airSpeedModifier": 0.0,
        "forms": [],
    }

    for behaviour_key, destination in MODE_MAP.items():
        behaviour = behaviours.get(behaviour_key)
        if behaviour is None:
            continue
        stats = behaviour.get("stats") or {}
        result[f"{destination}SpeedModifier"] = speed_multiplier(stats.get("SPEED"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journey-mounts", required=True, type=Path)
    parser.add_argument("--cobblemon", required=True, type=Path, help="Cobblemon 1.5.2 JAR for exact target checks")
    parser.add_argument("--output", required=True, type=Path, help="Project resources root")
    args = parser.parse_args()

    destination = args.output / "data" / "cobbleride" / "rideable_species"
    species_count = 0
    skipped = 0
    with zipfile.ZipFile(args.cobblemon) as cobblemon:
        valid_species = species_name_map(cobblemon)
    with zipfile.ZipFile(args.journey_mounts) as upstream:
        for entry in upstream.namelist():
            match = PROFILE_RE.match(entry)
            if not match:
                continue
            generation, filename = match.groups()
            slug = Path(filename).stem.lower()
            if slug not in valid_species:
                skipped += 1
                continue
            source = read_json(upstream, entry)
            target = str(source.get("target", ""))
            target_slug = target.rsplit(":", 1)[-1].split("/")[-1].lower()
            if target_slug != slug:
                raise ValueError(f"Filename/target mismatch in {entry}: {slug!r} vs {target!r}")
            converted = convert_profile(source, valid_species[slug])
            out_file = destination / generation / f"{slug}.json"
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(json.dumps(converted, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            species_count += 1

    if species_count != 226:
        raise SystemExit(f"Expected 226 core profiles, generated {species_count}; skipped {skipped}.")
    print(f"Generated {species_count} Ride On profiles. Skipped {skipped} targets absent from Cobblemon 1.5.2.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
