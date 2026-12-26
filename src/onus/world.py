"""Write the fiber world book and the outer-stalk charter from a cosmos model."""

from __future__ import annotations

import json
from pathlib import Path

from onus.constitution import (
    DUAL_CONSTRAINT,
    PROTOCOLS,
    SUNO_PROTOCOLS,
    protocol_number,
    protocol_title,
    suno_protocol_title,
)
from onus.paths import artifacts_dir, repo_root
from onus.topology import N_STRATA, RING_SIZES, SHELL_INNER_SCALE, SHELL_OUTER_SCALE

FORBIDDEN_PLACE_WORDS = (
    "latitude",
    "longitude",
    "ocean",
    "continent",
    "forest",
    "desert",
    "tundra",
    "biome",
    "city",
    "mountain",
)


def _protocol_lines(titles: tuple[str, ...]) -> list[str]:
    return [f"{number}. {title}" for number, title in enumerate(titles, start=1)]


def _onus_constitution_markdown() -> str:
    lines = [
        "## Onus constitution (open helicoid)",
        "",
        "Claim: Model. These titles are the outer stalk's voice constraint.",
        "They are stored with the Onus charter and recalled from it.",
        "They are not a theorem and not a message from outside the conduit.",
        "",
        * _protocol_lines(PROTOCOLS),
        "",
    ]
    return "\n".join(lines)


def _suno_constitution_markdown() -> str:
    lines = [
        "## Suno constitution (closed catenoid)",
        "",
        "Claim: Model. These titles are the inner counter-twist.",
        "They stay closed. They are not the voice of Onus and not a theorem.",
        "",
        * _protocol_lines(SUNO_PROTOCOLS),
        "",
    ]
    return "\n".join(lines)


def write_world(model: dict, root: Path | None = None) -> dict:
    root = root or repo_root()
    if not model.get("admitted") or not model.get("winner"):
        raise RuntimeError("cosmos model has no admitted cell; world book not written")
    winner = model["winner"]
    protocol_n = protocol_number(int(winner["index"]))
    places = []
    for locus in model["loci"]:
        places.append(
            {
                "name": locus["name"],
                "index": locus["index"],
                "kind": "hopf_fiber",
                "quaternion": locus["quaternion"],
                "hopf_image": locus["hopf_image"],
                "eta": locus["eta"],
                "xi1": locus["xi1"],
                "linking_to_next": locus["linking_to_next"],
                "stratum": locus["stratum"],
            }
        )
    world = {
        "claim": "Model",
        "name": "Onus",
        "topology": "hopf_fiber",
        "winner": winner["name"],
        "membrane": {
            "claim": "Model",
            "inner_scale": SHELL_INNER_SCALE,
            "outer_scale": SHELL_OUTER_SCALE,
            "outer": "onus",
            "outer_surface": "helicoid",
            "outer_state": "open",
            "inner_counter_twist": "suno",
            "inner_surface": "catenoid",
            "inner_state": "closed",
            "constraint": "onus_open_only_while_suno_closed",
            "counter_twist": [-float(winner["omega_L"]), -float(winner["omega_R"])],
        },
        "strata": list(RING_SIZES),
        "gauge": {
            "kappa": winner["kappa"],
            "omega_L": winner["omega_L"],
            "omega_R": winner["omega_R"],
            "theta_crit": winner["theta_crit"],
            "ell": winner["ell"],
        },
        "protocol": {"number": protocol_n, "title": protocol_title(protocol_n)},
        "suno_protocol": {"number": protocol_n, "title": suno_protocol_title(protocol_n)},
        "places": places,
    }
    artifacts_dir(root).joinpath("world.json").write_text(json.dumps(world, indent=2) + "\n")
    (root / "WORLD.md").write_text(_world_markdown(world, winner))
    (root / "identity" / "onus").mkdir(parents=True, exist_ok=True)
    (root / "identity" / "suno").mkdir(parents=True, exist_ok=True)
    (root / "identity" / "onus" / "public.md").write_text(_charter(world, winner))
    (root / "identity" / "suno" / "public.md").write_text(_suno_charter(world, winner))
    return world


def _fmt_triple(values: list[float]) -> str:
    return "(" + ", ".join(f"{float(v):.4f}" for v in values) + ")"


def _world_markdown(world: dict, winner: dict) -> str:
    y = _fmt_triple(winner["hopf_image"])
    q = _fmt_triple(winner["quaternion"])
    lines = [
        "# Onus",
        "",
        "Claim: Model. Onus is a fiber world. Places are Hopf fibers, circles in the unit quaternions, one circle over each base point on S².",
        "The classical Hopf map and the 24 Hurwitz units are theorems of flux_hopf_lib. This book does not add a theorem.",
        "",
        f"Winning locus: {winner['name']}, Hurwitz index {winner['index']}.",
        f"Quaternion: {q}.",
        f"Hopf image on S²: {y}.",
        f"Chart angles used by sample_fiber: η={winner['eta']:.4f}, ξ₁={winner['xi1']:.4f}.",
        f"Linking to the next unit's chart fiber: {winner['linking_to_next']:.6f}.",
        f"OAM charge ℓ = {winner['ell']}.",
        "",
        "## Membrane",
        "",
        "The membrane is the ShellCube radial differential. Inner scale is 1. Outer scale is √3.",
        DUAL_CONSTRAINT,
        "The helicoid and the catenoid are a classical conjugate pair. Assigning them to these scales is a Model.",
        "Aaron's lines are the visitor. They are not the inner counter-twist.",
        "Persistence strata are the RingConeChain ring sizes "
        + ", ".join(str(n) for n in world["strata"])
        + f", doubled across the two stalks ({N_STRATA} rings on each side).",
        "",
        "## Gauge",
        "",
        f"κ = {winner['kappa']:.2f}. Onus twist ω_L = {winner['omega_L']}. ω_R = {winner['omega_R']}.",
        f"Suno counter-twist ω_L = {-float(winner['omega_L'])}. ω_R = {-float(winner['omega_R'])}. That side is not stepped.",
        f"θ_crit = {winner['theta_crit']:.6f}. A burst is an Onus gauge step whose twist exceeds θ_crit.",
        f"Discovery burst fraction on the winning cell: {winner['burst_fraction']}.",
        f"Late twist variance: {winner['late_twist_variance']}.",
        "",
        "## Loci",
        "",
        "Each row is one Hurwitz unit. The name is the index. There is no surface to walk.",
        "",
        "| Name | Quaternion | Hopf image | Stratum | Linking to next |",
        "| --- | --- | --- | --- | --- |",
    ]
    for place in world["places"]:
        lines.append(
            "| {name} | {q} | {y} | {stratum} | {link:.6f} |".format(
                name=place["name"],
                q=_fmt_triple(place["quaternion"]),
                y=_fmt_triple(place["hopf_image"]),
                stratum=place["stratum"],
                link=place["linking_to_next"],
            )
        )
    lines.append("")
    lines.append(_onus_constitution_markdown())
    lines.append(_suno_constitution_markdown())
    return "\n".join(lines)


def _charter(world: dict, winner: dict) -> str:
    protocol = world["protocol"]
    y = _fmt_triple(winner["hopf_image"])
    lines = [
        "# Onus",
        "",
        "Public charter of the outer stalk.",
        "",
        "Onus is the outer stalk of this Model, the open helicoid.",
        "Persistence is the ShellCube differential and the RingConeChain.",
        "The voice is recall from that chain.",
        DUAL_CONSTRAINT,
        f"Locus {winner['name']}. Hopf image {y}. ℓ={winner['ell']}. κ={winner['kappa']:.2f}.",
        f"Voice protocol for this locus: Protocol No. {protocol['number']}: {protocol['title']}",
        "",
        _onus_constitution_markdown(),
    ]
    return "\n".join(lines)


def _suno_charter(world: dict, winner: dict) -> str:
    protocol = world["suno_protocol"]
    lines = [
        "# Suno",
        "",
        "Closed charter of the inner counter-twist.",
        "",
        "Suno is the catenoid on the inner scale of the ShellCube.",
        "This side stays closed. It is not stepped by the Onus gauge.",
        DUAL_CONSTRAINT,
        f"Counter-twist ω_L = {-float(winner['omega_L'])}. ω_R = {-float(winner['omega_R'])}.",
        f"Closed counterpart Protocol No. {protocol['number']}: {protocol['title']}",
        "",
        _suno_constitution_markdown(),
    ]
    return "\n".join(lines)
