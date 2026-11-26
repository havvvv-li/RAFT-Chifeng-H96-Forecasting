"""Transfer only the PDFs and pages authorized by the WP15-B V1.2 task."""
import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

TASK = Path("06_workpackages/wp15b_v12/WP15B_V12_REAL_FIGURE_TRANSFER_V1.0")
FIGURES = Path("12_figures/wp15b_v12/REAL_RESULTS_20261126")
TRANSFER = FIGURES / "CHATGPT_VISUAL_REVIEW"
REGISTER = Path(
    "10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL"
    "/RESTRICTED_ASSET_ACCESS_REGISTER.csv"
)
PERMISSION = "allowed_private_github_chatgpt_visual_review_2026-11-26"
DIRECTORY = "RAFT_WP15B_V12_REAL_FIGURES_LOCAL_20261126"
ROLES = {1: "daily_h96", 2: "consecutive_5day_trend", 4: "within_day_ramp"}
DPI = 180
PNG_RESOLUTION_STEP_DPI = 0.0254  # PNG pHYs stores an integer number of pixels per metre.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def unique(rows, key):
    index = {row[key]: row for row in rows}
    require(len(index) == len(rows), f"Duplicate CSV identities for {key}")
    return index


def unique_json(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs), "Duplicate LOCAL_ACCESS.json keys")
    return value


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def preflight(root, locator):
    locator = locator.resolve(strict=True)
    source = Path(json.loads(locator.read_text(encoding="utf-8-sig"),
                             object_pairs_hook=unique_json)["real_figures"])
    require(source.is_absolute() and source.resolve(strict=True) == locator.parent
            and locator.name == "LOCAL_ACCESS.json" and source.name == DIRECTORY,
            "LOCAL_ACCESS.json does not uniquely identify its figure directory")
    require(not (root / TRANSFER).exists(), "Transfer destination already exists")

    pdfs = unique(read_csv(root / TASK / "PDF_SOURCE_MANIFEST.csv"), "figure_id")
    selections = read_csv(root / TASK / "PNG_PAGE_SELECTION.csv")
    historical = unique(read_csv(root / FIGURES / "FIGURE_SHA256_AUDIT.csv"), "figure_id")
    figure_manifest = unique(read_csv(root / FIGURES / "FIGURE_MANIFEST.csv"), "figure_id")
    register = {(row["role"], row["relative_path"]): row for row in read_csv(root / REGISTER)}
    identities = {
        f"WP15B-V12-E{arm}-S{seed}__C__Cold-Val__all__raw__forecast_dynamics"
        for arm in range(5) for seed in (42, 3407)
    }
    require(pdfs.keys() == identities and len(selections) == 30, "Unexpected transfer matrix")
    selected = {(r["figure_id"], int(r["page_number"])) for r in selections}
    require(selected == {(i, p) for i in identities for p in ROLES}, "Unexpected page selection")
    pdf_data, geometry, pdf_audit = {}, {}, []
    for figure_id, row in pdfs.items():
        name = f"{figure_id}.pdf"
        expect_size, expect_hash = int(row["expected_bytes"]), row["expected_sha256"]
        require(row["pdf_filename"] == name
                and figure_id.startswith(f'WP15B-V12-{row["arm"]}-S{row["seed"]}__')
                and [row[key] for key in ("checkpoint", "domain", "projection", "target", "date_range", "expected_pages")]
                == ["C", "Cold-Val", "raw", "all", "2022-12-13..2022-12-17", "9"],
                f"PDF manifest identity mismatch: {name}")
        audit = historical[figure_id]
        base = figure_manifest[figure_id]
        require(audit["output_paths"] == base["output_paths"] == name
                and audit["sha256"] == expect_hash and int(audit["bytes"]) == expect_size
                and audit["pages"] == "9" and base["seed"] == row["seed"]
                and base["checkpoint"] == row["checkpoint"] and base["domain"] == row["domain"]
                and base["target"] == row["target"] and base["date_range"] == row["date_range"],
                f"Historical figure identity mismatch: {name}")
        registered = register["real_figures", name]
        require(registered["sha256"] == expect_hash and int(registered["bytes"]) == expect_size
                and registered["transfer_permission"] == PERMISSION,
                f"Access-register identity mismatch: {name}")
        path = source / name
        require(path.resolve(strict=True) == path and path.is_file(), f"Invalid PDF path: {name}")
        data = path.read_bytes()
        require(data.startswith(b"%PDF-") and len(data) == expect_size
                and sha256(data) == expect_hash, f"Source PDF identity mismatch: {name}")
        info = subprocess.run(["pdfinfo", "-f", "1", "-l", "9", str(path)],
                              capture_output=True, text=True, check=True)
        require(not info.stderr.strip() and re.search(r"(?m)^Pages:\s+9\s*$", info.stdout),
                f"PDF page count or validity mismatch: {name}")
        sizes = re.findall(r"(?m)^Page\s+(\d+)\s+size:\s+([\d.]+) x ([\d.]+) pts", info.stdout)
        rotations = re.findall(r"(?m)^Page\s+(\d+)\s+rot:\s+(\d+)", info.stdout)
        require(len(sizes) == len(rotations) == 9
                and {int(p) for p, _, _ in sizes} == set(range(1, 10))
                and all(rotation == "0" for _, rotation in rotations), f"Unexpected page geometry: {name}")
        geometry[figure_id] = {int(p): (float(w), float(h)) for p, w, h in sizes}
        pdf_data[figure_id] = data
        pdf_audit.append(dict(figure_id=figure_id, source_pdf=name, pages=9,
                              source_bytes=len(data), source_sha256=expect_hash,
                              repo_path=(TRANSFER / "pdf" / name).as_posix(),
                              bytes=len(data), sha256=expect_hash, status="SOURCE_VERIFIED_COPY"))
    require(sum(len(data) for data in pdf_data.values()) == 2290563, "PDF total byte mismatch")
    for row in selections:
        figure_id, page = row["figure_id"], int(row["page_number"])
        pdf = pdfs[figure_id]
        expected = (TRANSFER / "png" / f"{figure_id}__P{page:02d}__{ROLES[page]}.png").as_posix()
        require(row["source_pdf"] == pdf["pdf_filename"]
                and row["source_pdf_sha256"] == pdf["expected_sha256"]
                and row["page_role"] == ROLES[page] and row["output_path"] == expected,
                f"PNG authorization mismatch: {figure_id} page {page}")
    return pdf_data, geometry, pdf_audit, selections


def export(root, prepared):
    pdf_data, geometry, pdf_audit, selections = prepared
    with TemporaryDirectory(prefix="wp15b_transfer_", dir=root.parent) as directory:
        staging = Path(directory) / TRANSFER.name
        (staging / "pdf").mkdir(parents=True)
        (staging / "png").mkdir()
        for row in pdf_audit:
            target = staging / "pdf" / row["source_pdf"]
            target.write_bytes(pdf_data[row["figure_id"]])
            require(sha256(target.read_bytes()) == row["sha256"], f"PDF copy mismatch: {target.name}")

        png_audit = []
        for row in selections:
            page, figure_id = int(row["page_number"]), row["figure_id"]
            output = staging / "png" / Path(row["output_path"]).name
            source = staging / "pdf" / row["source_pdf"]
            result = subprocess.run(
                ["pdftoppm", "-f", str(page), "-l", str(page), "-r", str(DPI),
                 "-png", "-singlefile", str(source), str(output.with_suffix(""))],
                capture_output=True, text=True, check=True,
            )
            require(not result.stderr.strip(), f"Rasterizer reported an issue: {output.name}")
            with Image.open(output) as image:
                image.load()
                expected_size = tuple(math.ceil(pt * DPI / 72) for pt in geometry[figure_id][page])
                require(image.format == "PNG" and image.mode == "RGB" and image.size == expected_size
                        and all(abs(value - DPI) <= PNG_RESOLUTION_STEP_DPI
                                for value in image.info.get("dpi", (0, 0))),
                        f"PNG format, dimensions or resolution mismatch: {output.name}")
            data = output.read_bytes()
            require(len(data) <= 10 * 1024**2, f"PNG exceeds size limit: {output.name}")
            png_audit.append(dict(
                figure_id=figure_id, source_pdf=row["source_pdf"],
                source_pdf_sha256=row["source_pdf_sha256"], page_number=page,
                page_role=row["page_role"], repo_path=row["output_path"], bytes=len(data),
                sha256=sha256(data), dpi=DPI, status="RASTERIZED_AND_DECODED",
            ))
        write_csv(staging / "PDF_TRANSFER_AUDIT.csv", pdf_audit)
        write_csv(staging / "CHATGPT_VISUAL_REVIEW_MANIFEST.csv", png_audit)
        (staging / "SHA256_MANIFEST.txt").write_text(
            "".join(f'{row["sha256"]}  {row["repo_path"]}\n' for row in pdf_audit + png_audit),
            encoding="utf-8", newline="\n",
        )
        staging.rename(root / TRANSFER)
    print(f"10 PDFs / {sum(row['bytes'] for row in pdf_audit)} bytes; "
          f"30 PNGs / {sum(row['bytes'] for row in png_audit)} bytes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-access", required=True, type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    require(shutil.which("pdfinfo"), "pdfinfo not available")
    verified = preflight(repo, args.local_access)
    print("10/10 source PDFs verified against the authorization and historical records (9 pages each).")
    if not args.verify_only:
        require(shutil.which("pdftoppm"), "pdftoppm not available")
        export(repo, verified)
