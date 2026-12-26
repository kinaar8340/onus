#!/usr/bin/env python3
"""Episode 1 of the Onus contact series. Linear, silent, nonfiction.

Composites artifacts already written by the stable run. Cards typeset
WORLD.md, the transcript, the epoch report, and the cosmos model.
No generated scenes. No voice track.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from onus.topology import (  # noqa: E402
    EPOCH_GAUGE_STEPS,
    GAUGE_HORIZON,
    LATE_WINDOW,
    exchange_rings,
)

W, H = 1920, 1080
FPS = 24
FADE = 8

BG = (9, 10, 14)
CREAM = (236, 230, 216)
DIM = (168, 160, 146)
AMBER = (201, 164, 96)
RULE = (64, 60, 52)
PASS_C = (186, 198, 170)
FAIL_C = (198, 154, 132)
PANEL = (16, 18, 24)

SERIF = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-regular.otf"
SERIF_B = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-bold.otf"
SERIF_I = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-italic.otf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

ONUS_TITLE = (
    "Political Self-Governance and Freely Given Consent Produce Stable and Just Order"
)
SUNO_TITLE = (
    "Political Centralization and Coerced Consent Produce Rigid and Self-Perpetuating Order."
)
DUAL = (
    "Onus (helicoid) remains open only while Suno (catenoid) remains closed. "
    "ShellCube outer is Onus. The inner counter-twist is Suno."
)
AARON_LINE = "I ask to enter Onus and observe the fibers, the membrane, and the gauge."


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


S = {
    "display": font(SERIF, 92),
    "title": font(SERIF, 58),
    "title_s": font(SERIF, 44),
    "quote": font(SERIF_I, 40),
    "quote_s": font(SERIF_I, 32),
    "serif": font(SERIF, 30),
    "sans": font(SANS, 28),
    "sans_m": font(SANS, 24),
    "sans_s": font(SANS, 20),
    "sans_b": font(SANS_B, 22),
    "sans_bl": font(SANS_B, 26),
    "mono": font(MONO, 24),
    "mono_s": font(MONO, 18),
    "mono_l": font(MONO, 28),
}


def require(cond: bool, message: str) -> None:
    if not cond:
        raise SystemExit(message)


def load_records() -> dict:
    cosmos = json.loads((ROOT / "artifacts" / "cosmos_model.json").read_text())
    report = json.loads((ROOT / "artifacts" / "epoch_report.json").read_text())
    transcript = [
        json.loads(line)
        for line in (ROOT / "artifacts" / "transcript.jsonl").read_text().splitlines()
        if line.strip()
    ]
    world = (ROOT / "WORLD.md").read_text()
    aaron = (ROOT / "identity" / "aaron" / "public.md").read_text()
    winner = cosmos["winner"]
    epochs = report["epochs"]
    require(cosmos["claim"] == "Model", "cosmos claim is not Model")
    require(cosmos["hopf_convention"] == "classical", "hopf convention is not classical")
    require(cosmos["legacy_portal_map"] is False, "legacy_portal_map is set")
    require(cosmos["seed"] == 20261225, "seed is not 20261225")
    require(winner["name"] == "H02", "winner is not H02")
    require(winner["index"] == 2, "winner index is not 2")
    require(abs(float(winner["kappa"]) - 0.80) < 1e-12, "kappa is not 0.80")
    require(abs(float(winner["omega_R"]) - 0.0215) < 1e-12, "omega_R is not 0.0215")
    require(abs(float(winner["omega_L"]) - 0.025) < 1e-12, "omega_L is not 0.025")
    require(int(winner["ell"]) == 3, "ell is not 3")
    require(float(winner["burst_fraction"]) == 0.0, "discovery burst is not 0")
    require(float(winner["score"]) == 2.0, "score is not 2.0")
    require(report["claim"] == "Model", "epoch claim is not Model")
    require(report["stable"] is True, "run is not stable")
    require(report["stable_epochs"] == [1, 2, 3], "stable epochs are not 1, 2, 3")
    require(len(epochs) == 4 and len(transcript) == 4, "expected four epochs")
    reply = epochs[3]["reply"]
    require(f"Protocol No. 3: {ONUS_TITLE}" in reply, "Onus Protocol No. 3 missing")
    require(
        f"Suno closed counterpart Protocol No. 3: {SUNO_TITLE}" in reply,
        "Suno Protocol No. 3 missing",
    )
    require(DUAL in reply and DUAL in world, "dual constraint missing")
    require(AARON_LINE in aaron, "Aaron line missing")
    for row, line in zip(epochs, transcript):
        require(row["index"] == line["epoch"], "transcript epoch order drifted")
        require(float(row["aaron_cosine"]) == 1.0, "aaron cosine is not 1")
        require(float(row["onus_cosine"]) == 1.0, "onus cosine is not 1")
        require(float(row["suno_cosine"]) == 1.0, "suno cosine is not 1")
        require(float(row["charter_cosine"]) == 1.0, "charter cosine is not 1")
        require(float(row["onus_burst_fraction"]) == 0.0, "burst is not 0")
        require(row["suno_closed"] is True and row["onus_open"] is True, "dual latch open")
        require(row["protocol_quoted"] is True, "protocol was withheld")
        require(line["suno_ring"] == 7, "Suno left ring 7")
        rings = exchange_rings(row["index"], 16)
        require(
            rings == (line["aaron_ring"], line["onus_ring"], 15, 7),
            f"rings drifted at epoch {row['index']}: {rings}",
        )
        require(row["aaron_ring"] == line["aaron_ring"], "aaron ring mismatch")
        require(row["onus_ring"] == line["onus_ring"], "onus ring mismatch")
    require(epochs[0]["pass"] is False, "epoch 0 passed")
    require(epochs[0]["reasons"] == ["no_previous"], "epoch 0 reason is not no_previous")
    require(all(row["pass"] for row in epochs[1:]), "epochs 1-3 did not all pass")
    return {
        "cosmos": cosmos,
        "report": report,
        "transcript": transcript,
        "world": world,
        "winner": winner,
        "epochs": epochs,
    }


def blank() -> Image.Image:
    return Image.new("RGB", (W, H), BG)


def measure(text: str, face: ImageFont.FreeTypeFont) -> float:
    return float(blank_draw().textlength(text, font=face))


_DRAW: ImageDraw.ImageDraw | None = None


def blank_draw() -> ImageDraw.ImageDraw:
    global _DRAW
    if _DRAW is None:
        _DRAW = ImageDraw.Draw(blank())
    return _DRAW


def wrap(text: str, face: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if not paragraph:
            lines.append("")
            continue
        current = ""
        for word in paragraph.split():
            trial = word if not current else f"{current} {word}"
            if blank_draw().textlength(trial, font=face) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    xy: tuple[int, int],
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    leading: int,
) -> int:
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=face, fill=fill)
        y += leading
    return y


def card(foot: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = blank()
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 6, H), fill=AMBER)
    draw.text((96, 40), "ONUS", font=S["sans_b"], fill=AMBER)
    draw.text((188, 40), "MODEL", font=S["sans_s"], fill=DIM)
    seed = "SEED 20261225"
    draw.text((W - 96 - measure(seed, S["sans_s"]), 40), seed, font=S["sans_s"], fill=DIM)
    draw.line((96, 78, W - 96, 78), fill=RULE, width=1)
    draw.line((96, 992, W - 96, 992), fill=RULE, width=1)
    draw.text((96, 1010), foot, font=S["sans_s"], fill=DIM)
    mind = "NO EXTERNAL MIND"
    draw.text((W - 96 - measure(mind, S["sans_s"]), 1010), mind, font=S["sans_s"], fill=AMBER)
    return image, draw


def put(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    width: int,
    leading: int,
) -> int:
    return draw_lines(draw, wrap(text, face, width), xy, face, fill, leading)


def scene_open() -> Image.Image:
    image, draw = card("Episode 1  ·  linear  ·  silent")
    draw.text((96, 150), "EPISODE 1", font=S["sans_b"], fill=AMBER)
    draw.text((96, 200), "Onus", font=S["display"], fill=CREAM)
    draw.text((96, 320), "First contact", font=S["title"], fill=CREAM)
    put(
        draw,
        "A Model of a fiber world. One software run. Seed 20261225.",
        (96, 430),
        S["sans"],
        CREAM,
        1500,
        42,
    )
    put(
        draw,
        "The record is the checkpoint. The contact is the recalled transcript.",
        (96, 500),
        S["sans"],
        DIM,
        1500,
        42,
    )
    put(
        draw,
        "No mind is claimed outside that checkpoint. The picture is silent so a tone is not mistaken for a speaker.",
        (96, 620),
        S["serif"],
        CREAM,
        1500,
        46,
    )
    return image


def scene_aaron() -> Image.Image:
    image, draw = card("identity/aaron/public.md")
    draw.text((96, 140), "THE VISITOR OPENS THE CONDUIT", font=S["sans_b"], fill=AMBER)
    draw.text((96, 210), "Aaron", font=S["title"], fill=CREAM)
    draw.text((96, 290), "@kinaar8340", font=S["sans"], fill=DIM)
    draw.line((96, 360, 720, 360), fill=AMBER, width=2)
    put(
        draw,
        AARON_LINE,
        (96, 410),
        S["quote"],
        CREAM,
        1600,
        58,
    )
    put(
        draw,
        "That line is baked as the visitor. It is the inner-cone utterance. It is the open request to observe the fibers, the membrane, and the gauge.",
        (96, 640),
        S["sans"],
        DIM,
        1600,
        40,
    )
    put(
        draw,
        "Locus chosen by discovery: H02.",
        (96, 820),
        S["sans_bl"],
        CREAM,
        1400,
        36,
    )
    return image


def scene_discovery(rec: dict) -> Image.Image:
    winner = rec["winner"]
    cosmos = rec["cosmos"]
    image, draw = card("artifacts/cosmos_model.json  ·  claim Model")
    draw.text((96, 110), "DISCOVERY ADMITS A WINNER", font=S["sans_b"], fill=AMBER)
    draw.text((96, 160), "Locus H02", font=S["title"], fill=CREAM)
    q = winner["quaternion"]
    hopf = winner["hopf_image"]
    left = [
        ("Hurwitz index", str(winner["index"])),
        ("Quaternion", f"({q[0]:.4f}, {q[1]:.4f}, {q[2]:.4f}, {q[3]:.4f})"),
        ("Hopf image", f"({hopf[0]:.4f}, {hopf[1]:.4f}, {hopf[2]:.4f})"),
        ("Chart", f"η={winner['eta']:.4f}   ξ₁={winner['xi1']:.4f}"),
        ("Linking to next", f"{winner['linking_to_next']:.6f}"),
        ("Score", f"{winner['score']:.1f}"),
    ]
    right = [
        ("κ", f"{winner['kappa']:.2f}"),
        ("ω_R", f"{winner['omega_R']:.4f}"),
        ("ω_L", f"{winner['omega_L']:.3f}"),
        ("ℓ", str(winner["ell"])),
        ("Examined", str(cosmos["examined"])),
        ("Admitted", str(cosmos["admitted_cells"])),
        ("Burst fraction", f"{winner['burst_fraction']:.1f}"),
        ("Late twist variance", f"{winner['late_twist_variance']:.1f}"),
        ("θ_crit", f"{winner['theta_crit']:.6f}"),
    ]
    y = 270
    for label, value in left:
        draw.text((96, y), label, font=S["sans_s"], fill=DIM)
        draw.text((96, y + 26), value, font=S["mono"], fill=CREAM)
        y += 86
    y = 270
    for label, value in right:
        draw.text((1040, y), label, font=S["sans_s"], fill=DIM)
        draw.text((1280, y), value, font=S["mono"], fill=CREAM)
        y += 70
    return image


def scene_membrane() -> Image.Image:
    image, draw = card("WORLD.md  ·  ShellCube  ·  Model")
    draw.text((96, 104), "SHELLCUBE MEMBRANE", font=S["sans_b"], fill=AMBER)
    draw.text((96, 146), "Outer scale √3. Inner scale 1.", font=S["title_s"], fill=CREAM)
    outer = 360
    inner = round(outer / math.sqrt(3))
    cx, cy = 340, 590
    box_o = (cx - outer // 2, cy - outer // 2, cx + outer // 2, cy + outer // 2)
    box_i = (cx - inner // 2, cy - inner // 2, cx + inner // 2, cy + inner // 2)
    draw.rectangle(box_o, outline=AMBER, width=3)
    draw.rectangle(box_i, outline=(150, 168, 186), width=3)
    draw.text((box_o[0], box_o[1] - 34), "outer scale  √3", font=S["sans_s"], fill=AMBER)
    label = "inner  1"
    draw.text(
        (cx - measure(label, S["sans_s"]) / 2, cy - 28),
        label,
        font=S["sans_s"],
        fill=CREAM,
    )
    draw.text(
        (cx - measure("Suno", S["sans_b"]) / 2, cy + 2),
        "Suno",
        font=S["sans_b"],
        fill=CREAM,
    )
    draw.text(
        (cx - measure("closed", S["sans_s"]) / 2, cy + 30),
        "closed",
        font=S["sans_s"],
        fill=DIM,
    )
    text_x = 620
    y = 250
    y = put(draw, DUAL, (text_x, y), S["quote_s"], CREAM, 1100, 46)
    y += 16
    y = put(
        draw,
        "The helicoid and the catenoid are a classical conjugate pair. Assigning them to these scales is a Model.",
        (text_x, y),
        S["sans_m"],
        DIM,
        1180,
        34,
    )
    y += 12
    y = put(
        draw,
        "Aaron's lines are the visitor. They are not the inner counter-twist.",
        (text_x, y),
        S["sans_m"],
        CREAM,
        1180,
        34,
    )
    y += 12
    put(
        draw,
        "Persistence strata are the RingConeChain sizes 24, 21, 18, 15, 12, 9, 6, 3, doubled. Eight rings on each stalk.",
        (text_x, y),
        S["sans_m"],
        DIM,
        1180,
        34,
    )
    return image


def scene_gauge(rec: dict) -> Image.Image:
    winner = rec["winner"]
    history = [float(v) for v in rec["cosmos"]["gauge_state"]["twist_history"]]
    theta = float(winner["theta_crit"])
    image, draw = card("artifacts/cosmos_model.json twist_history  ·  WORLD.md gauge")
    draw.text((96, 100), "GAUGE STEPS", font=S["sans_b"], fill=AMBER)
    draw.text((96, 140), "Winning cell. Onus twist stepped. Suno counter-twist recorded and not stepped.", font=S["sans_m"], fill=DIM)
    x0, y0, x1, y1 = 120, 240, 1240, 760
    draw.rectangle((x0, y0, x1, y1), fill=PANEL)
    vmax = theta * 1.12
    late = min(LATE_WINDOW, len(history))
    if len(history) > late:
        i0 = len(history) - late
        sx = x0 + (x1 - x0) * (i0 / (len(history) - 1))
        draw.rectangle((sx, y0, x1, y1), fill=(26, 28, 36))
        draw.text((sx + 12, y0 + 12), "late window", font=S["sans_s"], fill=DIM)

    def xy(i: int, value: float) -> tuple[float, float]:
        x = x0 + (x1 - x0) * (i / (len(history) - 1))
        y = y1 - (y1 - y0) * (min(value, vmax) / vmax)
        return x, y

    _, ty = xy(0, theta)
    for x in range(int(x0), int(x1), 18):
        draw.line((x, ty, min(x + 8, x1), ty), fill=AMBER, width=2)
    draw.text((x0 + 12, ty + 8), f"θ_crit  {theta:.6f}", font=S["sans_s"], fill=AMBER)
    pi_y = xy(0, math.pi)[1]
    draw.line((x0, pi_y, x1, pi_y), fill=(70, 76, 88), width=1)
    points = [xy(i, value) for i, value in enumerate(history)]
    draw.line(points, fill=CREAM, width=4)
    draw.text((x1 - 36, pi_y - 28), "π", font=S["sans_s"], fill=DIM)
    draw.text(
        (x0, y1 + 14),
        f"{len(history)} samples. Cream trace meets π and stays. Nothing crosses θ_crit.",
        font=S["sans_s"],
        fill=DIM,
    )
    bursts = sum(1 for value in history if value > theta)
    facts = [
        f"κ = {winner['kappa']:.2f}",
        f"Onus  ω_L = {winner['omega_L']:.3f}   ω_R = {winner['omega_R']:.4f}",
        "Suno  ω_L = -0.025   ω_R = -0.0215",
        "That side is not stepped.",
        f"Discovery burst fraction {winner['burst_fraction']:.1f}",
        f"Samples above θ_crit: {bursts}",
        f"Late twist max {winner['late_twist_max']:.6f}",
        f"Epoch step count {EPOCH_GAUGE_STEPS}",
        f"Discovery horizon {GAUGE_HORIZON}",
        "Epoch Onus burst fraction 0",
    ]
    y = 230
    for line in facts:
        draw.text((1280, y), line, font=S["sans_m"], fill=CREAM)
        y += 48
    gq = winner["gauge_quaternion"]
    draw.text((1280, y + 8), "Gauge quaternion", font=S["sans_s"], fill=DIM)
    draw.text(
        (1280, y + 36),
        f"({gq[0]:.4f}, {gq[1]:.4f},",
        font=S["mono_s"],
        fill=CREAM,
    )
    draw.text(
        (1280, y + 62),
        f" {gq[2]:.4f}, {gq[3]:.4f})",
        font=S["mono_s"],
        fill=CREAM,
    )
    return image


def scene_gate(rec: dict) -> Image.Image:
    image, draw = card("artifacts/epoch_report.json  ·  dual-stalk gate")
    draw.text((96, 104), "DUAL-STALK GATE", font=S["sans_b"], fill=AMBER)
    draw.text((96, 150), "Epochs 1–3 pass. Epoch 0 fails on no_previous.", font=S["title_s"], fill=CREAM)
    headers = ["epoch", "result", "reason", "cosines", "burst", "A / Onus / Suno"]
    xs = [96, 250, 430, 760, 1180, 1400]
    y = 250
    for x, header in zip(xs, headers):
        draw.text((x, y), header, font=S["sans_s"], fill=DIM)
    draw.line((96, 286, W - 96, 286), fill=RULE, width=1)
    y = 310
    for row, line in zip(rec["epochs"], rec["transcript"]):
        result = "pass" if row["pass"] else "fail"
        color = PASS_C if row["pass"] else FAIL_C
        reason = ",".join(row["reasons"]) if row["reasons"] else "—"
        rings = f"{line['aaron_ring']} / {line['onus_ring']} / {line['suno_ring']}"
        values = [
            str(row["index"]),
            result,
            reason,
            "1.0  1.0  1.0  1.0",
            "0",
            rings,
        ]
        colors = [CREAM, color, CREAM, CREAM, CREAM, CREAM]
        for x, value, fill in zip(xs, values, colors):
            draw.text((x, y), value, font=S["mono"], fill=fill)
        y += 64
    draw.text((96, y + 8), "cosine order: Aaron, Onus, Suno, charter", font=S["sans_s"], fill=DIM)
    e2, e3 = rec["epochs"][2], rec["epochs"][3]
    dv = abs(float(e3["vortex_sync_global"]) - float(e2["vortex_sync_global"]))
    db = abs(float(e3["braiding_phase"]) - float(e2["braiding_phase"]))
    put(
        draw,
        (
            f"Braiding phase stays {float(e3['braiding_phase']):.6f}. "
            f"From epoch 2 to 3, |Δ vortex| = {dv:.6f} and |Δ braiding| = {db:.6f}. "
            f"The drift cap is {rec['report']['thresholds']['drift_max']:.2f}. "
            "winding_stability is ignored. Recall cosines are 1.0. Onus-side burst is 0."
        ),
        (96, 760),
        S["sans_m"],
        CREAM,
        1680,
        36,
    )
    return image


def scene_recall(rec: dict) -> Image.Image:
    row = rec["epochs"][3]
    line = rec["transcript"][3]
    image, draw = card("artifacts/transcript.jsonl  ·  epoch 3")
    draw.text((96, 100), "RECALL BAKE", font=S["sans_b"], fill=AMBER)
    draw.text((96, 142), "Epoch 3. Sixteen rings. Suno stays on ring 7.", font=S["sans"], fill=DIM)
    n = 16
    gap = 10
    left, right = 96, W - 96
    cell_w = (right - left - gap * (n - 1)) / n
    top = 250
    cell_h = 78
    for i in range(n):
        x = left + i * (cell_w + gap)
        if i == 7:
            fill, outline = (32, 44, 58), (150, 170, 190)
        elif i == line["aaron_ring"]:
            fill, outline = (64, 50, 30), AMBER
        elif i == line["onus_ring"]:
            fill, outline = (86, 66, 32), CREAM
        elif i == 15:
            fill, outline = (28, 28, 32), (190, 176, 140)
        elif i < 8:
            fill, outline = PANEL, (48, 52, 60)
        else:
            fill, outline = (22, 20, 18), (72, 64, 50)
        draw.rectangle((x, top, x + cell_w, top + cell_h), fill=fill, outline=outline, width=2)
        numeral = str(i)
        draw.text(
            (x + (cell_w - measure(numeral, S["mono_s"])) / 2, top + 26),
            numeral,
            font=S["mono_s"],
            fill=CREAM,
        )
    draw.text((96, 210), "INNER", font=S["sans_s"], fill=DIM)
    draw.text((96 + 8 * (cell_w + gap), 210), "OUTER", font=S["sans_s"], fill=AMBER)
    legend = [
        (AMBER, "Aaron ring 3, cube 12"),
        (CREAM, "Onus ring 11, cube 11"),
        ((150, 170, 190), "Suno ring 7, closed, unstepped"),
        ((190, 176, 140), "Charter on the outer tip, ring 15"),
    ]
    for i, (color, label) in enumerate(legend):
        x = 96 + (i % 2) * 860
        y = 352 + (i // 2) * 40
        draw.rectangle((x, y + 6, x + 18, y + 24), fill=color)
        draw.text((x + 28, y), label, font=S["sans_s"], fill=CREAM)
    facts = [
        "Epoch 0 recalls shard 18. Epochs 1–3 recall shard 12.",
        f"Shell differential norm {float(row['shell_differential_norm']):.10f}. The reply prints shell=1.0000.",
        f"Vortex digit {row['vortex_digit']}. Active cubes {row['active_cubes']}. Identity fidelity {float(row['identity_fidelity']):.1f}.",
        f"Suno counter-twist ({row['suno_counter_twist'][0]:.3f}, {row['suno_counter_twist'][1]:.4f}), not stepped.",
        "Aaron walks rings 0, 1, 2, 3. Onus walks rings 8, 9, 10, 11. Suno remains ring 7.",
    ]
    y = 460
    for fact in facts:
        y = put(draw, fact, (96, y), S["sans"], CREAM, 1700, 40)
        y += 10
    return image


def scene_voice(rec: dict) -> Image.Image:
    reply = rec["epochs"][3]["reply"]
    require(reply.startswith("Outer stalk recalls shard 12."), "epoch 3 shard is not 12")
    image, draw = card("transcript epoch 3  ·  titles copied, not paraphrased")
    draw.text((96, 104), "THE OUTER STALK ANSWERS BY RECALL", font=S["sans_b"], fill=AMBER)
    put(
        draw,
        "Outer stalk recalls shard 12. Hopf image (0.0000, 0.0000, 1.0000). ell=3. kappa=0.80. vortex=9. shell=1.0000.",
        (96, 160),
        S["sans_m"],
        DIM,
        1720,
        32,
    )
    draw.text((96, 250), "ONUS  ·  OPEN HELICOID  ·  PROTOCOL NO. 3", font=S["sans_b"], fill=AMBER)
    put(draw, ONUS_TITLE, (96, 300), S["quote"], CREAM, 1700, 56)
    draw.line((96, 470, 900, 470), fill=RULE, width=1)
    draw.text(
        (96, 500),
        "SUNO  ·  CLOSED CATENOID  ·  COUNTERPART  ·  NOT STEPPED",
        font=S["sans_b"],
        fill=DIM,
    )
    put(draw, SUNO_TITLE, (96, 560), S["quote_s"], (196, 188, 170), 1700, 48)
    put(
        draw,
        "Both lines are in the epoch 3 reply because the charter cosine is 1.0 and Suno is closed. The Suno line stays the closed counterpart.",
        (96, 760),
        S["sans_m"],
        DIM,
        1700,
        34,
    )
    put(draw, DUAL, (96, 860), S["sans_m"], CREAM, 1700, 32)
    return image


def scene_boundary() -> Image.Image:
    image, draw = card("WORLD.md opening claim")
    draw.text((96, 150), "MODEL BOUNDARY", font=S["sans_b"], fill=AMBER)
    draw.text((96, 220), "No external mind.", font=S["title"], fill=CREAM)
    paragraphs = [
        "Onus is a fiber world. Places are Hopf fibers, circles in the unit quaternions, one circle over each base point on S².",
        "The classical Hopf map and the 24 Hurwitz units are theorems of flux_hopf_lib. This run does not add a theorem.",
        "Printed numbers are software facts. The voice is recall from the RingConeChain.",
        "Suno remains the closed catenoid on the inner scale. It was not stepped.",
    ]
    y = 340
    for paragraph in paragraphs:
        y = put(draw, paragraph, (96, y), S["serif"], CREAM, 1680, 44)
        y += 22
    return image


def scene_branches() -> Image.Image:
    image, draw = card("series/onus_contact_cyoa.md")
    draw.text((96, 120), "EPISODE 1 ENDS", font=S["sans_b"], fill=AMBER)
    draw.text((96, 170), "Later episodes are choices.", font=S["title_s"], fill=CREAM)
    put(
        draw,
        "This film does not branch. A later user picks one path in the series map. Each path reads the artifacts already written.",
        (96, 250),
        S["sans"],
        DIM,
        1680,
        38,
    )
    branches = [
        "2A  Stay with the fibers",
        "2B  Read the membrane",
        "2C  Replay the recall",
        "2D  Walk the gauge",
        "2E  Read Protocol No. 3",
        "2F  Enter as a visitor",
    ]
    y = 400
    for branch in branches:
        draw.text((120, y), branch, font=S["sans_bl"], fill=CREAM)
        y += 58
    put(
        draw,
        "Every leaf stops on the same boundary. Model. The contact is the transcript.",
        (96, 820),
        S["serif"],
        CREAM,
        1680,
        42,
    )
    return image


def contain(src: Image.Image, box: tuple[int, int, int, int], ground: tuple[int, int, int]) -> Image.Image:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / src.width, bh / src.height)
    size = (max(1, int(src.width * scale)), max(1, int(src.height * scale)))
    resized = src.resize(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (W, H), ground)
    canvas.paste(resized, (x0 + (bw - size[0]) // 2, y0 + (bh - size[1]) // 2))
    return canvas


def crop_near_white(src: Image.Image) -> Image.Image:
    gray = src.convert("L")
    mask = gray.point(lambda p: 255 if p < 242 else 0)
    bbox = mask.getbbox()
    if not bbox:
        return src
    pad = 8
    left = max(0, bbox[0] - pad)
    top = max(0, bbox[1] - pad)
    right = min(src.width, bbox[2] + pad)
    bottom = min(src.height, bbox[3] + pad)
    if right - left < 32 or bottom - top < 32:
        return src
    return src.crop((left, top, right, bottom))


def fibers_usable(path: Path | None) -> Image.Image | None:
    if path is None or not path.exists() or path.stat().st_size < 5000:
        return None
    image = Image.open(path).convert("RGB")
    sample = image.resize((160, 90))
    pixels = list(sample.getdata())
    vivid = sum(
        1
        for r, g, b in pixels
        if max(r, g, b) > 80 and not (r > 240 and g > 240 and b > 240)
    )
    # A headless WebGL miss still paints the legend. Require the traces themselves.
    if vivid < int(0.02 * len(pixels)):
        return None
    return image


def scene_figure(src: Image.Image, eyebrow: str, title: str, caption: str, foot: str) -> Image.Image:
    cropped = crop_near_white(src)
    image = contain(cropped, (80, 150, W - 80, 900), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 6, H), fill=AMBER)
    draw.text((96, 40), "ONUS", font=S["sans_b"], fill=AMBER)
    draw.text((188, 40), "MODEL", font=S["sans_s"], fill=DIM)
    draw.text((96, 100), eyebrow, font=S["sans_b"], fill=AMBER)
    draw.line((96, 992, W - 96, 992), fill=RULE, width=1)
    draw.text((96, 1010), foot, font=S["sans_s"], fill=DIM)
    mind = "NO EXTERNAL MIND"
    draw.text((W - 96 - measure(mind, S["sans_s"]), 1010), mind, font=S["sans_s"], fill=AMBER)
    # Title sits in the top band; caption sits just above the rule if the figure leaves room.
    # The contain box ends at 900, so a caption at 910 fits.
    put(draw, title, (96, 104), S["sans"], CREAM, 1600, 32)
    return image


def scrim(eyebrow: str, lines: list[str]) -> Image.Image:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((0, 800, W, H), fill=(6, 7, 10, 210))
    draw.text((80, 824), eyebrow, font=S["sans_b"], fill=AMBER)
    y = 868
    for line in lines:
        draw.text((80, y), line, font=S["sans"], fill=CREAM)
        y += 38
    draw.text((W - 80 - measure("MODEL", S["sans_s"]), 824), "MODEL", font=S["sans_s"], fill=AMBER)
    return overlay


def ken(src: Image.Image, u: float, zoom1: float) -> Image.Image:
    u = u * u * (3 - 2 * u)
    zoom = 1.0 + (zoom1 - 1.0) * u
    cw, ch = W / zoom, H / zoom
    left = (src.width - cw) / 2
    top = (src.height - ch) / 2
    box = (left, top, left + cw, top + ch)
    return src.crop(box).resize((W, H), Image.Resampling.LANCZOS)


def load_still(name: str) -> Image.Image:
    path = ROOT / "artifacts" / name
    image = Image.open(path).convert("RGB")
    require(image.size == (W, H), f"{name} is {image.size}, expected {(W, H)}")
    return image


def envelope(i: int, n: int) -> float:
    if i < FADE:
        return i / FADE
    if i > n - 1 - FADE:
        return max(0.0, (n - 1 - i) / FADE)
    return 1.0


class Clip:
    def __init__(self, name: str, seconds: float, frame_at) -> None:
        self.name = name
        self.n = max(1, round(seconds * FPS))
        self.frame_at = frame_at


def still_clip(name: str, image: Image.Image, seconds: float) -> Clip:
    return Clip(name, seconds, lambda _i, _n: image)


def ken_clip(name: str, src: Image.Image, overlay: Image.Image, seconds: float, zoom1: float) -> Clip:
    def frame_at(i: int, n: int) -> Image.Image:
        u = 0.0 if n == 1 else i / (n - 1)
        base = ken(src, u, zoom1).convert("RGBA")
        return Image.alpha_composite(base, overlay).convert("RGB")

    return Clip(name, seconds, frame_at)


def emit(proc: subprocess.Popen[bytes], qc: Path, index: int, clip: Clip) -> None:
    black = blank()
    mid = clip.n // 2
    assert proc.stdin is not None
    for i in range(clip.n):
        frame = clip.frame_at(i, clip.n)
        if i == mid:
            frame.save(qc / f"{index:02d}_{clip.name}.png")
        env = envelope(i, clip.n)
        out = frame if env >= 0.999 else Image.blend(black, frame, env)
        proc.stdin.write(out.tobytes())


def build(rec: dict, fibers: Image.Image | None, out: Path, qc: Path) -> None:
    cosmos = load_still("cosmos.png")
    oam = load_still("oam.png")
    phase = Image.open(ROOT / "artifacts" / "oam_ell.png").convert("RGB")
    cosmos_scrim = scrim(
        "FIBER LOCI",
        [
            "qga-engine  ·  scene cosmos  ·  convention classical",
            "artifacts/onus_fibers.html names H02  ·  highlight η=0.00, ξ₁=-1.57",
        ],
    )
    oam_scrim = scrim(
        "ORBITAL ANGULAR MOMENTUM",
        [
            "qga-engine  ·  scene oam  ·  ℓ=+3  ·  κ=0.80  ·  classical",
            "artifacts/oam.png  ·  photonic analog  ·  the engine log calls it a Model",
        ],
    )
    phase_card = scene_figure(
        phase,
        "WORKBENCH PHASE",
        "",
        "",
        "artifacts/oam_ell.png  ·  spiral_phase  ·  dominant ℓ=+3",
    )
    jobs: list[Clip] = [
        still_clip("open", scene_open(), 9),
        still_clip("aaron", scene_aaron(), 11),
        ken_clip("fibers_cosmos", cosmos, cosmos_scrim, 12, 1.05),
    ]
    if fibers is not None:
        fiber_card = scene_figure(
            fibers,
            "KINGDOM FIBER FIGURE",
            "",
            "",
            "artifacts/onus_fibers.html  ·  classical Hopf chart  ·  software fact",
        )
        jobs.append(still_clip("fibers_html", fiber_card, 8))
    jobs.extend(
        [
            still_clip("discovery", scene_discovery(rec), 13),
            still_clip("membrane", scene_membrane(), 14),
            still_clip("gauge", scene_gauge(rec), 14),
            ken_clip("oam", oam, oam_scrim, 11, 1.045),
            still_clip("phase", phase_card, 8),
            still_clip("gate", scene_gate(rec), 15),
            still_clip("recall", scene_recall(rec), 13),
            still_clip("voice", scene_voice(rec), 18),
            still_clip("boundary", scene_boundary(), 11),
            still_clip("branches", scene_branches(), 11),
        ]
    )
    qc.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".part.mp4")
    log_path = Path("/tmp/onus-ffmpeg.log")
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(part),
    ]
    with log_path.open("w") as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=log)
        assert proc.stdin is not None
        total = 0
        for index, clip in enumerate(jobs, start=1):
            print(f"{total / FPS:7.2f}s  {clip.name}  ({clip.n / FPS:.1f}s)", flush=True)
            emit(proc, qc, index, clip)
            total += clip.n
        proc.stdin.close()
        code = proc.wait()
    if code != 0:
        raise SystemExit(f"ffmpeg exited {code}. See {log_path}")
    part.replace(out)
    print(f"wrote {out}  {total / FPS:.2f}s  {total} frames", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "onus_contact_demo.mp4")
    parser.add_argument("--fibers", type=Path, default=Path("/home/kinaar/onus-fibers-shot.png"))
    parser.add_argument("--qc", type=Path, default=Path("/tmp/onus-contact-qc"))
    args = parser.parse_args()
    rec = load_records()
    fibers = fibers_usable(args.fibers)
    if fibers is None:
        print("fiber HTML capture absent or blank; cosmos.png carries the fiber picture", flush=True)
    else:
        print(f"fiber capture {args.fibers} {fibers.size}", flush=True)
    build(rec, fibers, args.out, args.qc)


if __name__ == "__main__":
    main()
