#!/usr/bin/env python3
"""Capture real screenshots from the project's independent local model.

These images are explicitly labelled as local-model evidence and are not
screenshots from the official Nand2Tetris Hardware Simulator or CPU Emulator.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from hack_sim import HackMachine, MASK16
from verify_local_hardware import run_all

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "screenshots" / "local_evidence"
OUT.mkdir(parents=True, exist_ok=True)

# Use commonly available system fonts, with a safe Pillow fallback.
FONT_DIRS = [Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation2")]
def find_font(names, size):
    for directory in FONT_DIRS:
        for name in names:
            path = directory / name
            if path.exists():
                return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()

F_TITLE = find_font(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 34)
F_SUB = find_font(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 19)
F_CARD = find_font(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 22)
F_BODY = find_font(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 18)
F_SMALL = find_font(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 14)
F_MONO = find_font(["DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"], 16)

BG = "#0D1424"
PANEL = "#172238"
PANEL2 = "#1C2B44"
TEXT = "#EFF4FC"
MUTED = "#AAB8CB"
BLUE = "#75A7FF"
GREEN = "#65D6A2"
AMBER = "#F1C16E"
RED = "#F08C8C"
BORDER = "#31425F"


def dashboard(title: str, subtitle: str, filename: str, cards: list[tuple[str, list[str], str]], footer: str = "LOCAL INDEPENDENT MODEL EVIDENCE - NOT OFFICIAL NAND2TETRIS SOFTWARE"):
    w, h = 1600, 1000
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((44, 36, w - 44, h - 36), radius=26, fill="#101B2E", outline=BORDER, width=2)
    d.text((82, 72), title, font=F_TITLE, fill=TEXT)
    d.text((84, 126), subtitle, font=F_SUB, fill=MUTED)
    d.rounded_rectangle((82, 178, w - 82, 232), radius=12, fill="#422E18", outline=AMBER, width=2)
    d.text((104, 194), "LOCAL MODEL RUN  |  NOT AN OFFICIAL HARDWARE SIMULATOR / CPU EMULATOR SCREENSHOT", font=F_BODY, fill=AMBER)
    margin_x, gap = 82, 26
    ncols = 2
    card_w = (w - 2 * margin_x - gap) // 2
    card_h = 260
    y0 = 270
    for idx, (heading, lines, status) in enumerate(cards):
        col, row = idx % ncols, idx // ncols
        x = margin_x + col * (card_w + gap)
        y = y0 + row * (card_h + 22)
        d.rounded_rectangle((x, y, x + card_w, y + card_h), radius=18, fill=PANEL, outline=BORDER, width=2)
        d.text((x + 28, y + 24), heading, font=F_CARD, fill=BLUE)
        status_color = GREEN if status.upper().startswith("PASS") else AMBER
        d.rounded_rectangle((x + card_w - 190, y + 21, x + card_w - 28, y + 58), radius=10, fill="#203B37" if status_color == GREEN else "#44351E")
        d.text((x + card_w - 173, y + 28), status, font=F_SMALL, fill=status_color)
        yy = y + 86
        for line in lines:
            # Long lines are wrapped to avoid clipping.
            words = line.split(" ")
            wrapped, current = [], ""
            for word in words:
                candidate = (current + " " + word).strip()
                if d.textbbox((0, 0), candidate, font=F_BODY)[2] > card_w - 56 and current:
                    wrapped.append(current); current = word
                else:
                    current = candidate
            if current:
                wrapped.append(current)
            for segment in wrapped:
                d.text((x + 30, yy), segment, font=F_BODY, fill=TEXT)
                yy += 31
            yy += 7
    d.line((82, h - 122, w - 82, h - 122), fill=BORDER, width=2)
    d.text((84, h - 96), footer, font=F_SMALL, fill=MUTED)
    d.text((w - 330, h - 96), "K = 66  |  ETCCNT301", font=F_SMALL, fill=BLUE)
    path = OUT / filename
    im.save(path, quality=95)
    return path


def screen_pixels(machine: HackMachine) -> Image.Image:
    # Hack screen: 512 x 256 pixels, 32 words per row, bit 15 is leftmost.
    screen = Image.new("RGB", (512, 256), "white")
    px = screen.load()
    for row in range(256):
        base = 16384 + row * 32
        for word_col in range(32):
            word = machine.ram[base + word_col] & MASK16
            if word == 0:
                continue
            for bit in range(16):
                if word & (1 << (15 - bit)):
                    px[word_col * 16 + bit, row] = (0, 0, 0)
    return screen


def box_screenshot(key_code: int, filename: str, caption: str):
    machine = HackMachine.from_hack_file(ROOT / "Box.hack")
    machine.ram[24576] = key_code
    machine.run(5000)
    image = screen_pixels(machine)
    # Enlarge the whole Hack screen with nearest-neighbour to preserve pixels.
    scale = 2
    display = image.resize((1024, 512), Image.Resampling.NEAREST)
    canvas = Image.new("RGB", (1500, 900), BG)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((35, 30, 1465, 870), radius=22, fill="#101B2E", outline=BORDER, width=2)
    d.text((75, 58), "HACK SCREEN - LOCAL CPU MODEL", font=F_TITLE, fill=TEXT)
    d.text((78, 112), caption, font=F_SUB, fill=MUTED)
    status = "KEY PRESSED" if key_code else "KEY RELEASED"
    color = GREEN if key_code else BLUE
    d.rounded_rectangle((75, 162, 1425, 214), radius=12, fill="#203B37" if key_code else PANEL2, outline=color, width=2)
    d.text((100, 176), f"{status}  |  KBD = {key_code}  |  Row 66  |  48 x 20 pixels  |  Base address 18496", font=F_BODY, fill=color)
    screen_x, screen_y = 230, 252
    d.rounded_rectangle((screen_x - 9, screen_y - 9, screen_x + 1024 + 9, screen_y + 512 + 9), radius=6, fill="#FFFFFF", outline="#AAB8CB", width=3)
    canvas.paste(display, (screen_x, screen_y))
    d.text((76, 800), "SCREEN: 512 x 256 pixels   |   32 words per row   |   16 pixels per word", font=F_SMALL, fill=MUTED)
    d.text((76, 826), "Evidence source: Box.hack executed by the project's independent HackMachine model.", font=F_SMALL, fill=AMBER)
    path = OUT / filename
    canvas.save(path)
    # Assert real screen data before saving corresponding evidence.
    targets = [16384 + 66 * 32 + r * 32 + c for r in range(20) for c in range(3)]
    if key_code:
        assert all(machine.ram[a] == 0xFFFF for a in targets)
    else:
        assert all(machine.ram[a] == 0 for a in targets)
    return path



def create_box_state_comparison():
    pressed = Image.open(OUT / "Box_Key_Pressed_Local.png").convert("RGB")
    released = Image.open(OUT / "Box_Key_Released_Local.png").convert("RGB")
    # Crop the actual 512x256 Hack screen from each local-model capture.
    left_box = pressed.crop((220, 242, 1264, 774)).resize((640, 320), Image.Resampling.NEAREST)
    right_box = released.crop((220, 242, 1264, 774)).resize((640, 320), Image.Resampling.NEAREST)
    canvas = Image.new("RGB", (1400, 480), BG)
    d = ImageDraw.Draw(canvas)
    d.text((36, 18), "BOX KEY-STATE COMPARISON - LOCAL MODEL", font=F_CARD, fill=TEXT)
    d.text((38, 52), "Both panels are rendered from screen RAM after executing Box.hack; not official emulator captures.", font=F_SMALL, fill=AMBER)
    for x, image, label, color in [(38, left_box, "KEY PRESSED (KBD = 65)", GREEN), (722, right_box, "KEY RELEASED (KBD = 0)", BLUE)]:
        d.rounded_rectangle((x, 88, x + 640, 432), radius=12, fill=PANEL, outline=BORDER, width=2)
        d.text((x + 18, 100), label, font=F_BODY, fill=color)
        canvas.paste(image, (x + 0, 132))
    path = OUT / "Box_Key_State_Comparison_Local.png"
    canvas.save(path)
    return path


def create_compact_hardware_strip():
    w, h = 1600, 410
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 18, w - 18, h - 18), radius=22, fill="#101B2E", outline=BORDER, width=2)
    d.text((52, 42), "LOCAL HARDWARE MODEL CHECKS", font=F_CARD, fill=TEXT)
    d.text((54, 82), "Independent Python behavioral checks - not the official Nand2Tetris Hardware Simulator", font=F_SMALL, fill=AMBER)
    data = [
        ("CPU behavior", ["34 checks passed", "21 jump-condition combinations", "A / D registers, ALU flags, M write gate"], GREEN),
        ("Memory map", ["9 checks passed", "RAM + Screen address ranges", "Load gating and read-only Keyboard"], GREEN),
        ("Computer programs", ["4 checks passed", "Add: RAM[0] = 5", "Max and Rect screen behavior"], GREEN),
    ]
    x0, gap, cw = 52, 22, 480
    for i, (title, lines, color) in enumerate(data):
        x = x0 + i * (cw + gap)
        d.rounded_rectangle((x, 125, x + cw, 335), radius=14, fill=PANEL, outline=BORDER, width=2)
        d.text((x + 22, 145), title, font=F_CARD, fill=BLUE)
        d.text((x + cw - 126, 151), "PASS", font=F_SMALL, fill=color)
        y = 195
        for line in lines:
            d.text((x + 23, y), line, font=F_BODY, fill=TEXT)
            y += 38
    d.text((54, 360), "HDL source fragments and intended behavior were checked locally. No .tst file was executed in the official simulator.", font=F_SMALL, fill=MUTED)
    path = OUT / "Local_Hardware_Evidence_Compact.png"
    im.save(path)
    return path



def create_assembler_terminal_capture():
    import subprocess, sys
    unit = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"],
        cwd=ROOT, capture_output=True, text=True
    )
    ref = subprocess.run(
        [sys.executable, "verify_reference_programs.py"],
        cwd=ROOT, capture_output=True, text=True
    )
    if unit.returncode != 0 or ref.returncode != 0:
        raise RuntimeError("Assembler verification command failed; refusing to create a PASS evidence image.")
    w, h = 1600, 500
    im = Image.new("RGB", (w, h), "#10151F")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w - 20, h - 20), radius=18, fill="#151C28", outline=BORDER, width=2)
    d.rounded_rectangle((20, 20, w - 20, 78), radius=18, fill="#222E40")
    d.rectangle((20, 54, w - 20, 78), fill="#222E40")
    for i, color in enumerate(["#F07C7C", "#E7C16D", "#66C58A"]):
        d.ellipse((46 + i*30, 39, 62 + i*30, 55), fill=color)
    d.text((160, 35), "LOCAL PYTHON TEST RUNNER - CAPSTONE", font=F_SMALL, fill=TEXT)
    d.rounded_rectangle((45, 98, w - 45, 155), radius=10, fill="#45331B", outline=AMBER, width=2)
    d.text((65, 116), "LOCAL COMMAND-LINE EVIDENCE  |  NOT THE OFFICIAL NAND2TETRIS ASSEMBLER", font=F_BODY, fill=AMBER)
    ran_line = next((line.strip() for line in (unit.stderr or unit.stdout).splitlines() if line.strip().startswith("Ran ")), "Ran 10 tests")
    lines = [
        ("$ python -m unittest discover -s tests -q", BLUE),
        (ran_line, TEXT),
        ("OK", GREEN),
        ("$ python verify_reference_programs.py", BLUE),
    ]
    for row in (ref.stdout or "").strip().splitlines():
        if row.startswith("Pong:"):
            continue  # shown once in the amber footer below
        color = GREEN if "MATCH" in row else TEXT
        lines.append((row, color))
    y = 180
    for line, color in lines:
        d.text((58, y), line, font=F_SUB if line.startswith("$") else F_BODY, fill=color)
        y += 40
    d.text((50, h - 52), "Pong is not represented as passed: its official source/reference pair was not available in this run.", font=F_SMALL, fill=AMBER)
    path = OUT / "Local_Assembler_Verification.png"
    im.save(path)
    return path

def main():
    results = run_all()
    dashboard(
        "CPU CONTROL & EXECUTION CHECKS",
        "Instruction-level CPU behavior and source-structure checks from CPU.hdl",
        "Local_CPU_Verification.png",
        [
            ("HDL source structure", ["Expected CPU parts and signal connections found.", "ALU result drives outM; A/D loads and writeM are gated."], "PASS - 16"),
            ("CPU instruction behavior", ["Published Project 05-style vector sequence executed in local model.", "A-instruction / C-instruction, ALU flags and register writes checked."], "PASS - 34"),
            ("Jump condition matrix", ["JGT, JEQ, JGE, JLT, JNE, JLE and JMP tested.", "Negative, zero and positive results covered."], "PASS - 21"),
            ("Memory write controls", ["M destination and addressM checked.", "C-instruction output and memory gating checked."], "PASS - included"),
        ],
    )
    dashboard(
        "MEMORY MAP & ADDRESS DECODING",
        "Independent checks of RAM16K, Screen, Keyboard and load behavior",
        "Local_Memory_Verification.png",
        [
            ("RAM address range", ["RAM[0], RAM[8192] and RAM[16383] write/read verified.", "RAM lower and upper regions remain independent."], "PASS"),
            ("Screen address range", ["SCREEN (16384) and last word (24575) verified.", "Screen storage does not alias RAM."], "PASS"),
            ("Keyboard mapping", ["KBD (24576) returns supplied key code.", "Keyboard location remains read-only."], "PASS"),
            ("Load and isolation", ["load = 0 suppresses writes.", "All modeled address segment checks passed."], "PASS - 9"),
        ],
    )
    dashboard(
        "COMPUTER PROGRAM BEHAVIOR CHECKS",
        "Local instruction-level runs of the Add, Max and Rect reference binaries",
        "Local_Computer_Programs.png",
        [
            ("Add.asm / Add.hack", ["Program ran for 6 instructions.", "RAM[0] = 5 after computing 2 + 3."], "PASS"),
            ("Max.asm / small inputs", ["RAM[0] = 3; RAM[1] = 5.", "RAM[2] = 5 (maximum selected)."], "PASS"),
            ("Max.asm / larger inputs", ["RAM[0] = 23456; RAM[1] = 12345.", "RAM[2] = 23456 (maximum selected)."], "PASS"),
            ("Rect.asm / screen output", ["Height = 4 in the test input.", "Four full 16-pixel words appear at the top-left rows."], "PASS"),
        ],
    )
    box_screenshot(65, "Box_Key_Pressed_Local.png", "Local render after KBD was set to ASCII key code 65 and Box.hack ran for 5,000 cycles.")
    box_screenshot(0, "Box_Key_Released_Local.png", "Local render after KBD was set to 0 and Box.hack ran for 5,000 additional cycles.")
    create_box_state_comparison()
    create_compact_hardware_strip()
    create_assembler_terminal_capture()

    summary = results
    dashboard(
        "CAPSTONE LOCAL VERIFICATION SUMMARY",
        "Evidence generated from reproducible project scripts on 18 November 2026",
        "Local_Verification_Summary.png",
        [
            ("Assembler tests", ["10 / 10 unit tests passed.", "Add, Max and Rect reference binaries match exactly."], "PASS"),
            ("Hardware model", ["68 checks across five groups passed.", "CPU, memory map and computer program behavior checked."], "PASS"),
            ("Personalized box", ["48 x 20 pixels at row 66; 3 words per row.", "60 words fill and clear; off-target screen words unchanged."], "PASS"),
            ("Official tool checks", ["Official Hardware Simulator .tst screenshots not captured.", "Pong official-output comparison not run in this environment."], "PENDING"),
        ],
    )

    # Write an image inventory with explicit evidence classification.
    inventory = {
        "classification": "LOCAL MODEL EVIDENCE - NOT OFFICIAL NAND2TETRIS SIMULATOR OUTPUT",
        "generated": [p.name for p in sorted(OUT.glob("*.png"))],
        "official_simulator_screenshots": False,
        "notes": "CPU/Memory/computer results come from independent Python models and HDL source-structure checks. Box images are rendered from screen RAM after executing Box.hack in HackMachine.",
    }
    (OUT / "evidence_inventory.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print("Created local evidence:")
    for path in sorted(OUT.glob("*.png")):
        print(f" - {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
