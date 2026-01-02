#!/usr/bin/env python3
"""
Move misclassified files to correct folders.
Run this script after verification agents identify misclassifications.
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path("/home/sixigma/knowledge_map/knowledge_map")

# Define all moves: (source_folder, filename_pattern, target_folder, reason)
MOVES = [
    # ============================================================
    # FROM 01_programming TO 03_investment
    # ============================================================
    ("01_programming", "p1_002_", "03_investment", "Stock scam analysis"),
    ("01_programming", "p1_048_", "03_investment", "META ASIC market rumors"),
    ("01_programming", "p1_049_", "03_investment", "Broadcom ASIC orders"),
    ("01_programming", "p1_052_", "03_investment", "Earnings call Q&A"),
    ("01_programming", "p1_055_", "03_investment", "Profit margin analysis"),
    ("01_programming", "p1_056_", "03_investment", "MediaTek vs Marvell"),
    ("01_programming", "p1_057_", "03_investment", "TPU supply chain"),
    ("01_programming", "p1_058_", "03_investment", "MediaTek-NVIDIA partnership"),
    ("01_programming", "p1_059_", "03_investment", "ASIC business model"),
    ("01_programming", "p1_066_", "03_investment", "TPU rumor verification"),
    ("01_programming", "p1_078_", "03_investment", "MediaTek ASIC updates"),
    ("01_programming", "p1_080_", "03_investment", "Revenue breakdown"),
    ("01_programming", "p1_082_", "03_investment", "Earnings call analysis"),
    ("01_programming", "p1_083_", "03_investment", "Cloud ASIC tracking"),
    ("01_programming", "p1_090_", "03_investment", "Broadcom pricing"),
    ("01_programming", "p1_309_", "03_investment", "DJI business advantages"),
    ("01_programming", "p1_310_", "03_investment", "Drone market competition"),
    ("01_programming", "p1_347_", "03_investment", "Delta Electronics AI"),
    ("01_programming", "p2_022_", "03_investment", "US address for credit cards"),
    ("01_programming", "p2_023_", "03_investment", "Interactive Brokers"),
    ("01_programming", "p2_026_", "03_investment", "US credit card benefits"),
    ("01_programming", "p2_033_", "03_investment", "MediaTek automotive chips"),
    ("01_programming", "p2_047_", "03_investment", "Credit card bill parsing"),
    ("01_programming", "p2_048_", "03_investment", "Credit card data extraction"),
    ("01_programming", "p2_049_", "03_investment", "Credit card PDF parsing"),
    ("01_programming", "p2_050_", "03_investment", "NVIDIA-Intel cooperation"),
    ("01_programming", "p2_350_", "03_investment", "M&A strategy"),
    ("01_programming", "p2_351_", "03_investment", "Financial holding merger"),
    ("01_programming", "p2_352_", "03_investment", "M&A terminology"),
    ("01_programming", "p2_367_", "03_investment", "Bank bill passwords"),
    ("01_programming", "p2_369_", "03_investment", "Bank notifications"),

    # ============================================================
    # FROM 01_programming TO 02_economics_politics
    # ============================================================
    ("01_programming", "p1_140_", "02_economics_politics", "Central bank policy"),
    ("01_programming", "p1_220_", "02_economics_politics", "Housing market forecast"),
    ("01_programming", "p1_224_", "02_economics_politics", "Real estate data"),
    ("01_programming", "p1_329_", "02_economics_politics", "Rare earth controls"),
    ("01_programming", "p2_363_", "02_economics_politics", "GDP distribution"),
    ("01_programming", "p2_366_", "02_economics_politics", "Economic policy"),

    # ============================================================
    # FROM 01_programming TO 05_science
    # ============================================================
    ("01_programming", "p1_226_", "05_science", "Car engine NA vs Turbo"),
    ("01_programming", "p1_236_", "05_science", "Engine layouts"),
    ("01_programming", "p1_237_", "05_science", "Chassis tuning"),
    ("01_programming", "p1_239_", "05_science", "Statistical accuracy"),
    ("01_programming", "p2_088_", "05_science", "Battery technology progress"),
    ("01_programming", "p2_089_", "05_science", "Battery bottlenecks"),
    ("01_programming", "p2_153_", "05_science", "Semi-solid batteries"),
    ("01_programming", "p2_274_", "05_science", "Radio wave physics"),
    ("01_programming", "p2_275_", "05_science", "Resonance physics"),
    ("01_programming", "p2_279_", "05_science", "Wave physics"),
    ("01_programming", "p2_280_", "05_science", "Natural frequency"),
    ("01_programming", "p2_288_", "05_science", "RF signals"),
    ("01_programming", "p2_289_", "05_science", "2.4GHz signals"),
    ("01_programming", "p2_291_", "05_science", "RF receiver"),

    # ============================================================
    # FROM 01_programming TO 07_military
    # ============================================================
    ("01_programming", "p1_203_", "07_military", "Taiwan Strait evacuation"),
    ("01_programming", "p2_101_", "07_military", "WWIII survival"),

    # ============================================================
    # FROM 01_programming TO 08_general
    # ============================================================
    ("01_programming", "p1_124_", "08_general", "AI self-improvement news"),
    ("01_programming", "p1_125_", "08_general", "Gemini 3 capabilities"),
    ("01_programming", "p1_127_", "08_general", "OPPO AI features"),
    ("01_programming", "p1_161_", "08_general", "iPhone PDF troubleshooting"),
    ("01_programming", "p1_179_", "08_general", "ChatGPT 5 vs 5.1"),
    ("01_programming", "p1_295_", "08_general", "Harry Potter theme park"),
    ("01_programming", "p2_006_", "08_general", "AI subscription comparison"),
    ("01_programming", "p2_045_", "08_general", "Interior decoration"),
    ("01_programming", "p2_201_", "08_general", "Dream of Red Chamber"),
    ("01_programming", "p2_205_", "08_general", "Bazi personality"),
    ("01_programming", "p2_207_", "08_general", "Bazi career fortune"),
    ("01_programming", "p2_233_", "08_general", "Bazi for engineer"),
    ("01_programming", "p2_298_", "08_general", "GPT model comparison"),

    # ============================================================
    # FROM 02_economics_politics TO 03_investment
    # ============================================================
    ("02_economics_politics", "p1_035_", "03_investment", "MediaTek earnings"),
    ("02_economics_politics", "p1_037_", "03_investment", "ARM computing"),
    ("02_economics_politics", "p1_043_", "03_investment", "2026 outlook"),
    ("02_economics_politics", "p1_046_", "03_investment", "TPU orders"),
    ("02_economics_politics", "p1_047_", "03_investment", "TPU market rumors"),
    ("02_economics_politics", "p1_051_", "03_investment", "ASIC market share"),
    ("02_economics_politics", "p1_063_", "03_investment", "Vehicle chip market"),
    ("02_economics_politics", "p1_074_", "03_investment", "DRAM pricing"),
    ("02_economics_politics", "p1_079_", "03_investment", "MediaTek news"),
    ("02_economics_politics", "p1_145_", "03_investment", "MediaTek stock"),
    ("02_economics_politics", "p1_146_", "03_investment", "Stock selection"),
    ("02_economics_politics", "p1_163_", "03_investment", "Airline miles"),
    ("02_economics_politics", "p1_164_", "03_investment", "Miles optimization"),
    ("02_economics_politics", "p1_166_", "03_investment", "Credit card comparison"),
    ("02_economics_politics", "p1_167_", "03_investment", "Credit card rewards"),
    ("02_economics_politics", "p1_171_", "03_investment", "Premium card services"),
    ("02_economics_politics", "p1_174_", "03_investment", "Miles redemption"),
    ("02_economics_politics", "p1_348_", "03_investment", "MediaTek PMIC"),
    ("02_economics_politics", "p2_070_", "03_investment", "Mortgage calculation"),
    ("02_economics_politics", "p3_039_", "03_investment", "Credit card spending"),
    ("02_economics_politics", "p3_147_", "03_investment", "Airport lounge"),

    # ============================================================
    # FROM 02_economics_politics TO 07_military
    # ============================================================
    ("02_economics_politics", "p1_340_", "07_military", "Planetary defense"),
    ("02_economics_politics", "p1_343_", "07_military", "Submarine costs"),
    ("02_economics_politics", "p3_002_", "07_military", "Gun calibers"),

    # ============================================================
    # FROM 02_economics_politics TO 08_general
    # ============================================================
    ("02_economics_politics", "p1_129_", "08_general", "Rakuten shopping"),
    ("02_economics_politics", "p1_213_", "08_general", "Adult website"),
    ("02_economics_politics", "p1_241_", "08_general", "Buffet value"),
    ("02_economics_politics", "p1_249_", "08_general", "Restaurant search"),
    ("02_economics_politics", "p2_197_", "08_general", "Red Chamber studies"),
    ("02_economics_politics", "p2_268_", "08_general", "Bazi compatibility"),
    ("02_economics_politics", "p3_051_", "08_general", "Refrigerator shopping"),
    ("02_economics_politics", "p3_142_", "08_general", "Restaurant search"),
    ("02_economics_politics", "p3_150_", "08_general", "Book review"),
    ("02_economics_politics", "p3_152_", "08_general", "Book comparison"),
    ("02_economics_politics", "p3_154_", "08_general", "Literary analysis"),
    ("02_economics_politics", "p3_221_", "08_general", "Home gardening"),

    # ============================================================
    # FROM 03_investment TO 01_programming
    # ============================================================
    ("03_investment", "p3_199_", "01_programming", "Linux kernel patches"),
    ("03_investment", "p3_200_", "01_programming", "Latency-nice patch"),
    ("03_investment", "p3_423_", "01_programming", "Android Flash Tool"),
    ("03_investment", "p5_415_", "01_programming", "Streaming implementation"),

    # ============================================================
    # FROM 03_investment TO 04_health
    # ============================================================
    ("03_investment", "p5_046_", "04_health", "Berries health benefits"),
    ("03_investment", "p5_177_", "04_health", "Berries health"),
    ("03_investment", "p5_362_", "04_health", "Cellular repair"),

    # ============================================================
    # FROM 03_investment TO 08_general
    # ============================================================
    ("03_investment", "p2_211_", "08_general", "Bazi terminology"),
    ("03_investment", "p2_219_", "08_general", "Bazi romance"),
    ("03_investment", "p2_221_", "08_general", "Bazi advice"),
    ("03_investment", "p3_222_", "08_general", "Seed practices"),

    # ============================================================
    # FROM 04_health TO 07_military
    # ============================================================
    ("04_health", "p2_098_", "07_military", "WWIII survival"),
    ("04_health", "p2_100_", "07_military", "Post-apocalypse survival"),
    ("04_health", "p2_102_", "07_military", "Survival tactics"),
    ("04_health", "p3_001_", "07_military", "Bullet calibers"),
    ("04_health", "p3_003_", "07_military", "Firearms calibers"),

    # ============================================================
    # FROM 04_health TO 08_general
    # ============================================================
    ("04_health", "p2_210_", "08_general", "Bazi fortune 2026-2030"),
    ("04_health", "p2_213_", "08_general", "Bazi romance"),
    ("04_health", "p2_216_", "08_general", "Bazi yearly fortune"),
    ("04_health", "p2_217_", "08_general", "Bazi body weakness"),
    ("04_health", "p2_218_", "08_general", "Bazi relationship"),
    ("04_health", "p2_220_", "08_general", "Bazi romance advice"),
    ("04_health", "p2_223_", "08_general", "Bazi lifespan"),
    ("04_health", "p2_224_", "08_general", "Bazi disasters"),
    ("04_health", "p2_232_", "08_general", "Bazi metaphysics"),
    ("04_health", "p2_238_", "08_general", "Bazi analysis"),
    ("04_health", "p3_005_", "08_general", "Buddhist mantras"),
    ("04_health", "p3_011_", "08_general", "Taoist practices"),
    ("04_health", "p3_131_", "08_general", "Feng shui compass"),
    ("04_health", "p3_132_", "08_general", "Feng shui wealth"),
    ("04_health", "p3_191_", "08_general", "Gift shopping"),
    ("04_health", "p3_043_", "08_general", "Expense tracking"),
    ("04_health", "p5_682_", "08_general", "Dating advice"),

    # ============================================================
    # FROM 04_health TO 01_programming
    # ============================================================
    ("04_health", "p4_012_", "01_programming", "Linux CV skills"),
    ("04_health", "p4_022_", "01_programming", "LLM tokenization"),
    ("04_health", "p5_004_", "01_programming", "iOS Swift Watch"),

    # ============================================================
    # FROM 05_science TO 01_programming (cache modeling)
    # ============================================================
    ("05_science", "p2_310_", "01_programming", "Cache Poisson model"),
    ("05_science", "p2_311_", "01_programming", "Balls-into-bins"),
    ("05_science", "p2_312_", "01_programming", "Cache eviction"),
    ("05_science", "p2_313_", "01_programming", "Set-associative cache"),
    ("05_science", "p2_314_", "01_programming", "Cache verification"),
    ("05_science", "p2_315_", "01_programming", "1-way cache"),
    ("05_science", "p2_316_", "01_programming", "4-way cache"),
    ("05_science", "p2_317_", "01_programming", "7-way cache"),
    ("05_science", "p2_322_", "01_programming", "Cache assumptions"),
    ("05_science", "p2_323_", "01_programming", "Cache write formula"),
    ("05_science", "p2_324_", "01_programming", "Erlang loss cache"),
    ("05_science", "p2_325_", "01_programming", "Cache parameters"),
    ("05_science", "p2_326_", "01_programming", "Cache read allocation"),
    ("05_science", "p2_329_", "01_programming", "Cache formulas"),
    ("05_science", "p2_331_", "01_programming", "Cache strategy"),
    ("05_science", "p2_332_", "01_programming", "Cache formula format"),
    ("05_science", "p2_333_", "01_programming", "Cache survival function"),
    ("05_science", "p2_334_", "01_programming", "Cache formula fix"),
    ("05_science", "p2_335_", "01_programming", "SLC cache delay"),
    ("05_science", "p2_338_", "01_programming", "Cache hit rate"),
    ("05_science", "p2_342_", "01_programming", "Cache occupancy"),
    ("05_science", "p2_344_", "01_programming", "Cache retention"),
    ("05_science", "p2_345_", "01_programming", "Cache derivation"),
    ("05_science", "p2_347_", "01_programming", "Cache formula simplify"),
    ("05_science", "p2_348_", "01_programming", "Cache accuracy"),
    ("05_science", "p2_391_", "01_programming", "Balls-into-bins model"),
    ("05_science", "p2_392_", "01_programming", "Cache examples"),
    ("05_science", "p2_395_", "01_programming", "Cache variance"),
    ("05_science", "p2_398_", "01_programming", "Cache formula clarify"),

    # ============================================================
    # FROM 05_science TO 06_philosophy
    # ============================================================
    ("05_science", "p3_026_", "06_philosophy", "Diamond Sutra"),
    ("05_science", "p3_143_", "06_philosophy", "Philosophy of observation"),
    ("05_science", "p3_144_", "06_philosophy", "Existential thought"),

    # ============================================================
    # FROM 05_science TO 08_general
    # ============================================================
    ("05_science", "p2_214_", "08_general", "Bazi astrology"),
    ("05_science", "p2_034_", "08_general", "Kitchen sink filter"),
    ("05_science", "p2_035_", "08_general", "Sink coating"),
    ("05_science", "p2_121_", "08_general", "Cookware comparison"),
    ("05_science", "p2_414_", "08_general", "Email scam analysis"),

    # ============================================================
    # FROM 06_philosophy TO 01_programming
    # ============================================================
    ("06_philosophy", "p1_033_", "01_programming", "C++ generic to_string"),
    ("06_philosophy", "p4_053_", "01_programming", "RISC-V CPU design"),
    ("06_philosophy", "p2_337_", "01_programming", "Cache timing"),
    ("06_philosophy", "p2_341_", "01_programming", "Cache methodology"),
    ("06_philosophy", "p3_319_", "01_programming", "Buffer design"),

    # ============================================================
    # FROM 06_philosophy TO 03_investment
    # ============================================================
    ("06_philosophy", "p1_038_", "03_investment", "Revenue EPS estimation"),
    ("06_philosophy", "p1_349_", "03_investment", "MediaTek hardware IP"),
    ("06_philosophy", "p3_042_", "03_investment", "Credit card comparison"),

    # ============================================================
    # FROM 06_philosophy TO 07_military
    # ============================================================
    ("06_philosophy", "p3_244_", "07_military", "Xiongsan missile"),

    # ============================================================
    # FROM 06_philosophy TO 08_general
    # ============================================================
    ("06_philosophy", "p2_247_", "08_general", "Bazi analysis"),
    ("06_philosophy", "p3_263_", "08_general", "Image generation"),
    ("06_philosophy", "p3_266_", "08_general", "Image style"),

    # ============================================================
    # FROM 07_military TO 03_investment
    # ============================================================
    ("07_military", "p1_091_", "03_investment", "MediaTek ASIC tracking"),
    ("07_military", "p1_131_", "03_investment", "Foreign investment"),

    # ============================================================
    # FROM 07_military TO 08_general
    # ============================================================
    ("07_military", "p2_030_", "08_general", "Meta VR headset"),

    # ============================================================
    # FROM 08_general TO 04_health
    # ============================================================
    ("08_general", "p1_025_", "04_health", "Melatonin supplement"),
    ("08_general", "p1_026_", "04_health", "Ashwagandha"),
    ("08_general", "p1_008_", "04_health", "Dizziness symptoms"),
    ("08_general", "p1_160_", "04_health", "Finasteride medication"),
    ("08_general", "p1_318_", "04_health", "Physical therapy"),
    ("08_general", "p1_319_", "04_health", "Glute activation"),
    ("08_general", "p1_320_", "04_health", "Shoulder mobility"),
    ("08_general", "p2_090_", "04_health", "SMILE eye surgery"),
    ("08_general", "p2_148_", "04_health", "Digestive issues"),
    ("08_general", "p2_161_", "04_health", "Boxing gloves"),
    ("08_general", "p2_163_", "04_health", "Boxing combos"),
    ("08_general", "p2_262_", "04_health", "Medical career"),

    # ============================================================
    # FROM 08_general TO 02_economics_politics
    # ============================================================
    ("08_general", "p2_115_", "02_economics_politics", "TPP party analysis"),
    ("08_general", "p2_117_", "02_economics_politics", "Bribery allegations"),
    ("08_general", "p2_059_", "02_economics_politics", "Income tax"),
    ("08_general", "p2_257_", "02_economics_politics", "Tax evasion"),
    ("08_general", "p2_305_", "02_economics_politics", "US car tariffs"),

    # ============================================================
    # FROM 08_general TO 03_investment
    # ============================================================
    ("08_general", "p1_015_", "03_investment", "Dividend NHI tax"),
    ("08_general", "p1_016_", "03_investment", "Bonus withholding"),
    ("08_general", "p1_036_", "03_investment", "MediaTek automotive"),
    ("08_general", "p1_040_", "03_investment", "2027 guidance"),
    ("08_general", "p1_041_", "03_investment", "Product revenue mix"),
    ("08_general", "p1_053_", "03_investment", "Flagship margin"),
    ("08_general", "p1_060_", "03_investment", "Qualcomm financials"),
    ("08_general", "p1_068_", "03_investment", "MediaTek META news"),
    ("08_general", "p1_072_", "03_investment", "Intel ASIC analysis"),
    ("08_general", "p1_073_", "03_investment", "MediaTek ASIC news"),
    ("08_general", "p1_075_", "03_investment", "MediaTek updates"),
    ("08_general", "p1_076_", "03_investment", "MediaTek cloud ASIC"),
    ("08_general", "p1_081_", "03_investment", "MediaTek revenue"),
    ("08_general", "p1_085_", "03_investment", "MediaTek datacenter"),
    ("08_general", "p1_130_", "03_investment", "MediaTek DRAM"),

    # ============================================================
    # FROM 08_general TO 01_programming
    # ============================================================
    ("08_general", "p1_187_", "01_programming", "OS process priority"),
    ("08_general", "p1_188_", "01_programming", "Wakeup preempt"),

    # ============================================================
    # FROM 08_general TO 05_science
    # ============================================================
    ("08_general", "p1_027_", "05_science", "Scientific mysteries"),
]


def find_file(folder: Path, pattern: str) -> Path | None:
    """Find file matching pattern in folder."""
    for f in folder.glob(f"{pattern}*.md"):
        return f
    return None


def move_file(source_folder: str, pattern: str, target_folder: str, reason: str, dry_run: bool = False) -> bool:
    """Move a file from source to target folder."""
    source_path = BASE_DIR / source_folder
    target_path = BASE_DIR / target_folder

    file_path = find_file(source_path, pattern)
    if not file_path:
        return False

    target_file = target_path / file_path.name

    if dry_run:
        print(f"  [DRY-RUN] {source_folder}/{file_path.name}")
        print(f"         → {target_folder}/")
        print(f"         Reason: {reason}")
        return True

    try:
        shutil.move(str(file_path), str(target_file))
        print(f"  [MOVED] {file_path.name}")
        print(f"       → {target_folder}/")
        return True
    except Exception as e:
        print(f"  [ERROR] {file_path.name}: {e}")
        return False


def main(dry_run: bool = False):
    """Execute all moves."""
    print("=" * 60)
    print("KNOWLEDGE MAP RECLASSIFICATION SCRIPT")
    print("=" * 60)

    if dry_run:
        print("\n*** DRY RUN MODE - No files will be moved ***\n")

    # Group moves by source folder for better output
    moves_by_source = {}
    for source, pattern, target, reason in MOVES:
        if source not in moves_by_source:
            moves_by_source[source] = []
        moves_by_source[source].append((pattern, target, reason))

    total_moved = 0
    total_not_found = 0

    for source_folder, moves in sorted(moves_by_source.items()):
        print(f"\n--- FROM {source_folder} ---")
        for pattern, target, reason in moves:
            if move_file(source_folder, pattern, target, reason, dry_run):
                total_moved += 1
            else:
                total_not_found += 1

    print("\n" + "=" * 60)
    print(f"SUMMARY: {total_moved} files {'would be ' if dry_run else ''}moved, {total_not_found} not found")
    print("=" * 60)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--dry-run":
        main(dry_run=True)
    else:
        print("Running in EXECUTE mode. Files will be moved.")
        print("Use --dry-run to preview without moving.\n")
        confirm = input("Continue? [y/N]: ")
        if confirm.lower() == 'y':
            main(dry_run=False)
        else:
            print("Aborted.")
