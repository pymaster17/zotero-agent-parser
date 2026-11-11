#!/usr/bin/env python3
"""
Extensible PDF Parsing Benchmark Harness for Zotero Agent Parser.

Backed by SQLite (`benchmark/benchmark.db`), supporting incremental expansion across:
  1. Layout Categories (`categories` table)
  2. Page Samples (`samples` table)
  3. Parsing Models (`models` table)

Existing parsed outputs (`parsed_outputs` table) and visual evaluation scores (`evaluations` table)
are cached and reused automatically so adding new pages, categories, or models only runs the delta.
"""
import argparse
import concurrent.futures
import datetime
import glob
import hashlib
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
import zipfile

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BENCH_DIR, "benchmark.db")
DATASET_DIR = os.path.join(BENCH_DIR, "dataset")
STORAGE_DIR = os.path.expanduser("~/Zotero/storage")

MINERU_BASE = "https://mineru.net/api/v4"
PADDLE_BASE = "https://paddleocr.aistudio-app.com/api/v2/ocr"

DB_LOCK = threading.Lock()

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    category_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    rubric_json TEXT DEFAULT '{}',
    enabled INTEGER DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS samples (
    sample_id TEXT PRIMARY KEY,
    category_id TEXT NOT NULL REFERENCES categories(category_id),
    zotero_key TEXT DEFAULT '',
    source_pdf_name TEXT NOT NULL,
    page_1based INTEGER NOT NULL,
    total_pages INTEGER DEFAULT 1,
    description TEXT DEFAULT '',
    tags_json TEXT DEFAULT '[]',
    pdf_sha256 TEXT NOT NULL,
    pdf_relpath TEXT NOT NULL,
    png_relpath TEXT NOT NULL,
    pymupdf_text_length INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS models (
    model_id TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    config_json TEXT NOT NULL,
    description TEXT DEFAULT '',
    enabled INTEGER DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS parsed_outputs (
    sample_id TEXT NOT NULL REFERENCES samples(sample_id),
    model_id TEXT NOT NULL REFERENCES models(model_id),
    pdf_sha256 TEXT NOT NULL,
    status TEXT NOT NULL, -- 'submitted', 'done', 'failed'
    remote_job_id TEXT DEFAULT '',
    markdown TEXT DEFAULT '',
    md_relpath TEXT DEFAULT '',
    images_json TEXT DEFAULT '[]',
    char_count INTEGER DEFAULT 0,
    error_msg TEXT DEFAULT '',
    updated_at TEXT NOT NULL,
    PRIMARY KEY (sample_id, model_id)
);

CREATE TABLE IF NOT EXISTS evaluations (
    sample_id TEXT NOT NULL REFERENCES samples(sample_id),
    model_id TEXT NOT NULL REFERENCES models(model_id),
    pdf_sha256 TEXT NOT NULL,
    evaluator TEXT NOT NULL,
    overall_score REAL NOT NULL,
    dimension_scores_json TEXT DEFAULT '{}',
    notes TEXT DEFAULT '',
    evaluated_at TEXT NOT NULL,
    PRIMARY KEY (sample_id, model_id)
);

CREATE TABLE IF NOT EXISTS category_reports (
    category_id TEXT PRIMARY KEY REFERENCES categories(category_id),
    evaluator TEXT NOT NULL,
    report_markdown TEXT NOT NULL,
    summary_json TEXT DEFAULT '{}',
    updated_at TEXT NOT NULL
);
"""

DEFAULT_CATEGORIES = [
    (
        "complex_tables",
        "复杂表格",
        "跨栏大表、多层表头、合并单元格 rowspan/colspan、密集数值与特殊符号对比表",
        {"header_hierarchy": 0.35, "cell_symbols": 0.45, "caption_integrity": 0.20},
        1,
    ),
    (
        "dense_formulas",
        "密集数学公式与定理推导",
        "多行对齐公式、分段函数 cases、矩阵与积分、定理证明推导、复杂上下标与算子",
        {"display_formula": 0.40, "inline_math": 0.35, "reading_order": 0.25},
        1,
    ),
    (
        "algorithms_code",
        "算法伪代码与代码块",
        "Algorithm 浮动体、带行号代码块、含特殊控制 token (<|im_start|>) 或 JSON 的 Prompt 模板框",
        {"block_formatting": 0.40, "token_syntax_fidelity": 0.40, "float_isolation": 0.20},
        1,
    ),
    (
        "multicolumn_figures",
        "双栏/多栏复杂图文混排",
        "多子图网格 (a)-(h)、跨栏架构图、非对称多图分布、图文与公式/窄表紧密交错",
        {"figure_subfigure_cropping": 0.40, "caption_association": 0.30, "reading_order_interleave": 0.30},
        1,
    ),
    (
        "font_encoding_corruption",
        "字体编码与下标粉碎（已退役：仅针对复用PDF文本层且未开OCR的管线）",
        "XCharter/Termes字体假下标<sub>碎裂、Unicode数学变量U+1D400乱码、Type1连字fi/ff控制字符损坏",
        {"word_integrity": 0.40, "math_variable_fidelity": 0.40, "layout_structure": 0.20},
        0,
    ),
    (
        "prompt_qualitative_tables",
        "带框Prompt表与定性对比表",
        "带底色/边框的System Prompt表格、多栏定性对比表、热力图表格（易被误判为图片丢弃文字）",
        {"text_extraction_completeness": 0.45, "table_structure_fidelity": 0.35, "context_caption_order": 0.20},
        1,
    ),
]

DEFAULT_MODELS = [
    (
        "mineru-vlm",
        "mineru-cloud",
        {"model_version": "vlm", "is_ocr": True, "enable_formula": True, "enable_table": True, "language": "ch"},
        "MinerU 云端 v4 API (vlm + 强制全文 OCR，默认)",
        1,
    ),
    (
        "mineru-pipeline",
        "mineru-cloud",
        {"model_version": "pipeline", "is_ocr": True, "enable_formula": True, "enable_table": True, "language": "ch"},
        "MinerU 云端 v4 API (pipeline 传统级联模型 + 强制全文 OCR)",
        1,
    ),
    (
        "paddle-vl-1.5",
        "paddleocr",
        {"model": "PaddleOCR-VL-1.5", "useChartRecognition": False},
        "百度飞桨星河 API (PaddleOCR-VL-1.5，默认)",
        1,
    ),
    (
        "paddle-vl-1.6",
        "paddleocr",
        {"model": "PaddleOCR-VL-1.6", "useChartRecognition": False},
        "百度飞桨星河 API (PaddleOCR-VL-1.6)",
        1,
    ),
    (
        "paddle-structure-v3",
        "paddleocr",
        {"model": "PP-StructureV3", "useChartRecognition": False},
        "百度飞桨星河 API (PP-StructureV3 传统级联产线)",
        1,
    ),
]


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_SQL)
    cols = [r["name"] for r in conn.execute("PRAGMA table_info(categories)").fetchall()]
    if "enabled" not in cols:
        conn.execute("ALTER TABLE categories ADD COLUMN enabled INTEGER DEFAULT 1")
        conn.commit()
    return conn


def init_defaults(conn):
    ts = now_iso()
    for cid, title, desc, rubric, enabled in DEFAULT_CATEGORIES:
        conn.execute(
            """INSERT INTO categories (category_id, title, description, rubric_json, enabled, created_at)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(category_id) DO NOTHING""",
            (cid, title, desc, json.dumps(rubric, ensure_ascii=False), enabled, ts),
        )
    for mid, prov, cfg, desc, enabled in DEFAULT_MODELS:
        conn.execute(
            """INSERT INTO models (model_id, provider, config_json, description, enabled, created_at)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(model_id) DO NOTHING""",
            (mid, prov, json.dumps(cfg, ensure_ascii=False), desc, enabled, ts),
        )
    conn.commit()


# ---------------------------------------------------------------------------
# Migration from existing dataset/ files into SQLite benchmark.db
# ---------------------------------------------------------------------------
def cmd_migrate(_args):
    conn = get_db()
    init_defaults(conn)
    ts = now_iso()

    samples_imported = 0
    outputs_imported = 0
    evals_imported = 0

    for meta_path in sorted(glob.glob(os.path.join(DATASET_DIR, "*", "*", "meta.json"))):
        sdir = os.path.dirname(meta_path)
        meta = json.load(open(meta_path))
        sid = meta["sample_id"]
        cid = meta["category"]
        pdf_path = os.path.join(sdir, "source.pdf")
        png_path = os.path.join(sdir, "source.png")
        pdf_hash = sha256_file(pdf_path)
        pdf_rel = os.path.relpath(pdf_path, BENCH_DIR)
        png_rel = os.path.relpath(png_path, BENCH_DIR)

        conn.execute(
            """INSERT INTO samples
               (sample_id, category_id, zotero_key, source_pdf_name, page_1based, total_pages,
                description, tags_json, pdf_sha256, pdf_relpath, png_relpath, pymupdf_text_length, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(sample_id) DO UPDATE SET
                 description=excluded.description,
                 pdf_sha256=excluded.pdf_sha256,
                 pdf_relpath=excluded.pdf_relpath,
                 png_relpath=excluded.png_relpath""",
            (
                sid,
                cid,
                meta.get("zotero_attachment_key", ""),
                meta.get("source_pdf_name", ""),
                int(meta.get("page_1based", 1)),
                int(meta.get("total_pages_in_source", 1)),
                meta.get("description", ""),
                json.dumps(meta.get("tags", []), ensure_ascii=False),
                pdf_hash,
                pdf_rel,
                png_rel,
                int(meta.get("pymupdf_text_length", 0)),
                ts,
            ),
        )
        samples_imported += 1

        out_dir = os.path.join(sdir, "outputs")
        if os.path.isdir(out_dir):
            for md_file in sorted(glob.glob(os.path.join(out_dir, "*.md"))):
                mid = os.path.splitext(os.path.basename(md_file))[0]
                md_text = open(md_file, encoding="utf-8", errors="replace").read()
                md_rel = os.path.relpath(md_file, BENCH_DIR)
                img_dir = os.path.join(out_dir, f"{mid}_images")
                imgs = []
                if os.path.isdir(img_dir):
                    imgs = [os.path.relpath(p, BENCH_DIR) for p in sorted(glob.glob(os.path.join(img_dir, "*")))]
                conn.execute(
                    """INSERT INTO parsed_outputs
                       (sample_id, model_id, pdf_sha256, status, remote_job_id, markdown, md_relpath,
                        images_json, char_count, error_msg, updated_at)
                       VALUES (?, ?, ?, 'done', '', ?, ?, ?, ?, '', ?)
                       ON CONFLICT(sample_id, model_id) DO UPDATE SET
                         pdf_sha256=excluded.pdf_sha256,
                         status='done',
                         markdown=excluded.markdown,
                         md_relpath=excluded.md_relpath,
                         images_json=excluded.images_json,
                         char_count=excluded.char_count,
                         updated_at=excluded.updated_at""",
                    (sid, mid, pdf_hash, md_text, md_rel, json.dumps(imgs), len(md_text), ts),
                )
                outputs_imported += 1

    # Import subagent evaluation reports (eval_report.json & eval_report.md)
    for cat_dir in sorted(glob.glob(os.path.join(DATASET_DIR, "*"))):
        if not os.path.isdir(cat_dir):
            continue
        cid = os.path.basename(cat_dir)
        json_path = os.path.join(cat_dir, "eval_report.json")
        md_path = os.path.join(cat_dir, "eval_report.md")
        if not os.path.exists(json_path):
            continue
        ej = json.load(open(json_path))
        emd = open(md_path).read() if os.path.exists(md_path) else ""

        conn.execute(
            """INSERT INTO category_reports (category_id, evaluator, report_markdown, summary_json, updated_at)
               VALUES (?, 'gemini-3.8-flash-subagent', ?, ?, ?)
               ON CONFLICT(category_id) DO UPDATE SET
                 report_markdown=excluded.report_markdown,
                 summary_json=excluded.summary_json,
                 updated_at=excluded.updated_at""",
            (cid, emd, json.dumps(ej, ensure_ascii=False), ts),
        )

        # Normalize the 4 subagent JSON schemas into (sample_id, model_id, overall_score, dims, notes)
        if "per_sample_scores" in ej:
            # complex_tables or dense_formulas format
            for sid, mdict in ej["per_sample_scores"].items():
                shash = _get_sample_hash(conn, sid)
                desc_note = mdict.get("description", "") if isinstance(mdict, dict) else ""
                score_map = mdict.get("scores", mdict) if isinstance(mdict, dict) else {}
                for mid, scores in score_map.items():
                    if not isinstance(scores, dict):
                        continue
                    overall = float(scores.get("overall", scores.get("total", 0)))
                    dims = {k: v for k, v in scores.items() if k not in ("overall", "total") and isinstance(v, (int, float))}
                    notes = scores.get("notes", "") or desc_note
                    _upsert_eval(conn, sid, mid, shash, overall, dims, notes, ts)
                    evals_imported += 1
        elif "samples" in ej and isinstance(ej["samples"], dict):
            # dense_formulas format
            for sid, sdata in ej["samples"].items():
                shash = _get_sample_hash(conn, sid)
                for mid, scores in sdata.get("scores", {}).items():
                    overall = float(scores.get("total", scores.get("overall", 0)))
                    dims = {k: v for k, v in scores.items() if k not in ("total", "overall") and isinstance(v, (int, float))}
                    _upsert_eval(conn, sid, mid, shash, overall, dims, sdata.get("description", ""), ts)
                    evals_imported += 1
        elif "sample_scores" in ej:
            # algorithms_code format
            for sid, sdata in ej["sample_scores"].items():
                shash = _get_sample_hash(conn, sid)
                notes = sdata.get("key_findings", "")
                for mid, score in sdata.get("scores", {}).items():
                    _upsert_eval(conn, sid, mid, shash, float(score), {}, notes, ts)
                    evals_imported += 1
        elif "scores" in ej:
            # multicolumn_figures format
            for mid, sdict in ej["scores"].items():
                for sid, score in sdict.items():
                    if sid == "average" or not isinstance(score, (int, float)):
                        continue
                    shash = _get_sample_hash(conn, sid)
                    _upsert_eval(conn, sid, mid, shash, float(score), {}, "", ts)
                    evals_imported += 1

    conn.commit()
    print(
        f"Migration complete -> {DB_PATH}\n"
        f"  Samples imported:     {samples_imported}\n"
        f"  Parsed outputs saved: {outputs_imported}\n"
        f"  Evaluations imported: {evals_imported}"
    )


def _get_sample_hash(conn, sample_id):
    row = conn.execute("SELECT pdf_sha256 FROM samples WHERE sample_id = ?", (sample_id,)).fetchone()
    return row["pdf_sha256"] if row else ""


def _upsert_eval(conn, sid, mid, shash, overall, dims, notes, ts, evaluator="gemini-3.8-flash-subagent"):
    conn.execute(
        """INSERT INTO evaluations
           (sample_id, model_id, pdf_sha256, evaluator, overall_score, dimension_scores_json, notes, evaluated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(sample_id, model_id) DO UPDATE SET
             pdf_sha256=excluded.pdf_sha256,
             evaluator=excluded.evaluator,
             overall_score=excluded.overall_score,
             dimension_scores_json=excluded.dimension_scores_json,
             notes=excluded.notes,
             evaluated_at=excluded.evaluated_at""",
        (sid, mid, shash, evaluator, overall, json.dumps(dims, ensure_ascii=False), notes, ts),
    )


# ---------------------------------------------------------------------------
# Extending dimensions: Categories, Samples, Models
# ---------------------------------------------------------------------------
def cmd_add_category(args):
    conn = get_db()
    init_defaults(conn)
    rubric = json.loads(args.rubric) if args.rubric else {}
    conn.execute(
        """INSERT INTO categories (category_id, title, description, rubric_json, enabled, created_at)
           VALUES (?, ?, ?, ?, ?, ?)
           ON CONFLICT(category_id) DO UPDATE SET
             title=excluded.title,
             description=excluded.description,
             rubric_json=excluded.rubric_json,
             enabled=excluded.enabled""",
        (args.category_id, args.title, args.desc or "", json.dumps(rubric, ensure_ascii=False), 0 if args.disabled else 1, now_iso()),
    )
    conn.commit()
    print(f"Registered category '{args.category_id}' ({args.title}, enabled={not args.disabled}).")


def cmd_add_model(args):
    conn = get_db()
    init_defaults(conn)
    cfg = json.loads(args.config)
    conn.execute(
        """INSERT INTO models (model_id, provider, config_json, description, enabled, created_at)
           VALUES (?, ?, ?, ?, ?, ?)
           ON CONFLICT(model_id) DO UPDATE SET
             provider=excluded.provider,
             config_json=excluded.config_json,
             description=excluded.description,
             enabled=excluded.enabled""",
        (args.model_id, args.provider, json.dumps(cfg, ensure_ascii=False), args.desc or "", 0 if args.disabled else 1, now_iso()),
    )
    conn.commit()
    print(f"Registered model '{args.model_id}' (provider={args.provider}, enabled={not args.disabled}).")


def cmd_add_sample(args):
    import pymupdf

    conn = get_db()
    init_defaults(conn)
    cat = conn.execute("SELECT * FROM categories WHERE category_id = ?", (args.category_id,)).fetchone()
    if not cat:
        sys.exit(f"Category '{args.category_id}' does not exist. Add it first with `add-category`.")

    if os.path.isfile(args.source):
        pdf_path = os.path.abspath(args.source)
        zotero_key = os.path.basename(os.path.dirname(pdf_path))
    else:
        zotero_key = args.source
        matches = glob.glob(os.path.join(STORAGE_DIR, zotero_key, "*.pdf"))
        if not matches:
            sys.exit(f"No PDF found in {STORAGE_DIR}/{zotero_key}")
        pdf_path = matches[0]

    doc = pymupdf.open(pdf_path)
    pidx = int(args.page) - 1
    if pidx < 0 or pidx >= len(doc):
        sys.exit(f"Page {args.page} out of range (1..{len(doc)})")
    page = doc[pidx]

    sample_dir = os.path.join(DATASET_DIR, args.category_id, args.sample_id)
    os.makedirs(sample_dir, exist_ok=True)
    single_pdf = os.path.join(sample_dir, "source.pdf")
    single_png = os.path.join(sample_dir, "source.png")

    dst = pymupdf.open()
    dst.insert_pdf(doc, from_page=pidx, to_page=pidx)
    dst.rewrite_images(dpi_threshold=200, dpi_target=150, quality=85)
    dst.save(single_pdf, garbage=4, deflate=True)
    dst.close()

    page.get_pixmap(dpi=150).save(single_png)
    text_len = len(page.get_text("text"))
    total_pages = len(doc)
    doc.close()

    pdf_hash = sha256_file(single_pdf)
    pdf_rel = os.path.relpath(single_pdf, BENCH_DIR)
    png_rel = os.path.relpath(single_png, BENCH_DIR)

    meta = {
        "sample_id": args.sample_id,
        "category": args.category_id,
        "zotero_attachment_key": zotero_key,
        "source_pdf_name": os.path.basename(pdf_path),
        "page_1based": int(args.page),
        "total_pages_in_source": total_pages,
        "description": args.desc or "",
        "tags": args.tags.split(",") if args.tags else [],
        "source_pdf": single_pdf,
        "source_png": single_png,
        "pymupdf_text_length": text_len,
    }
    with open(os.path.join(sample_dir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    conn.execute(
        """INSERT INTO samples
           (sample_id, category_id, zotero_key, source_pdf_name, page_1based, total_pages,
            description, tags_json, pdf_sha256, pdf_relpath, png_relpath, pymupdf_text_length, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(sample_id) DO UPDATE SET
             category_id=excluded.category_id,
             zotero_key=excluded.zotero_key,
             source_pdf_name=excluded.source_pdf_name,
             page_1based=excluded.page_1based,
             total_pages=excluded.total_pages,
             description=excluded.description,
             pdf_sha256=excluded.pdf_sha256,
             pdf_relpath=excluded.pdf_relpath,
             png_relpath=excluded.png_relpath,
             pymupdf_text_length=excluded.pymupdf_text_length""",
        (
            args.sample_id,
            args.category_id,
            zotero_key,
            os.path.basename(pdf_path),
            int(args.page),
            total_pages,
            args.desc or "",
            json.dumps(meta["tags"], ensure_ascii=False),
            pdf_hash,
            pdf_rel,
            png_rel,
            text_len,
            now_iso(),
        ),
    )
    conn.commit()
    print(f"Added sample '{args.sample_id}' ({zotero_key} p.{args.page}) -> {sample_dir}")


# ---------------------------------------------------------------------------
# Status & Coverage Dashboard
# ---------------------------------------------------------------------------
def cmd_status(_args):
    conn = get_db()
    init_defaults(conn)
    all_cats = conn.execute("SELECT * FROM categories ORDER BY created_at, category_id").fetchall()
    cats = [c for c in all_cats if c["enabled"]]
    models = conn.execute("SELECT * FROM models ORDER BY enabled DESC, created_at, model_id").fetchall()
    enabled_models = [m for m in models if m["enabled"]]
    enabled_cids = {c["category_id"] for c in cats}
    samples = [s for s in conn.execute("SELECT * FROM samples ORDER BY category_id, sample_id").fetchall() if s["category_id"] in enabled_cids]

    print(f"=== Benchmark Database Status ({DB_PATH}) ===")
    print(f"Categories: {len(cats)} enabled ({len(all_cats)} total) | Samples: {len(samples)} active | Models: {len(enabled_models)} enabled ({len(models)} total)\n")

    header = f"{'Category':<22} {'Samples':>7}  " + "  ".join(f"{m['model_id']:<19}" for m in enabled_models)
    print(header)
    print("-" * len(header))

    for c in cats:
        cid = c["category_id"]
        csamples = [s for s in samples if s["category_id"] == cid]
        cells = []
        for m in enabled_models:
            mid = m["model_id"]
            n_done = conn.execute(
                """SELECT COUNT(*) FROM parsed_outputs p
                   JOIN samples s ON s.sample_id = p.sample_id
                   WHERE s.category_id = ? AND p.model_id = ? AND p.status = 'done' AND p.pdf_sha256 = s.pdf_sha256""",
                (cid, mid),
            ).fetchone()[0]
            r_eval = conn.execute(
                """SELECT COUNT(*), AVG(e.overall_score) FROM evaluations e
                   JOIN samples s ON s.sample_id = e.sample_id
                   WHERE s.category_id = ? AND e.model_id = ? AND e.pdf_sha256 = s.pdf_sha256""",
                (cid, mid),
            ).fetchone()
            n_eval, avg_score = r_eval[0], r_eval[1]
            score_str = f"{avg_score:.2f}" if avg_score is not None else " -- "
            cells.append(f"{n_done}/{len(csamples)} parsed ({score_str})")
        print(f"{cid:<22} {len(csamples):>7}  " + "  ".join(f"{cell:<19}" for cell in cells))
    print()


# ---------------------------------------------------------------------------
# Incremental API Runner (only runs missing sample x model pairs)
# ---------------------------------------------------------------------------
def load_zotero_tokens():
    prefs_files = glob.glob(os.path.expanduser("~/Library/Application Support/Zotero/Profiles/*/prefs.js"))
    if not prefs_files:
        return "", ""
    prefs = open(prefs_files[0]).read()
    m_mineru = re.search(r'"extensions\.agentparser\.providers\.mineru-cloud\.token",\s*"([^"]+)"', prefs)
    m_paddle = re.search(r'"extensions\.agentparser\.providers\.paddleocr\.token",\s*"([^"]+)"', prefs)
    return (
        m_mineru.group(1).strip() if m_mineru else os.environ.get("MINERU_TOKEN", ""),
        m_paddle.group(1).strip() if m_paddle else os.environ.get("PADDLEOCR_TOKEN", ""),
    )


def clean_paddle_md(md, map_image=lambda s: s):
    md = re.sub(
        r'<div[^>]*>\s*<img\s[^>]*?src="([^"]+)"[^>]*>\s*</div>',
        lambda m: f"![]({map_image(m.group(1))})",
        md,
    )
    md = re.sub(
        r'(<img\s[^>]*?src=")([^"]+)(")',
        lambda m: m.group(1) + map_image(m.group(2)) + m.group(3),
    ) if False else re.sub(
        r'(<img\s[^>]*?src=")([^"]+)(")',
        lambda m: m.group(1) + map_image(m.group(2)) + m.group(3),
        md,
    )
    md = re.sub(r'<div style="text-align: center;">([\s\S]*?)</div>', r"\1", md)

    def clean_table_tag(m):
        tag, attrs = m.group(1), m.group(2)
        kept = "".join(re.findall(r'\s(?:colspan|rowspan)=(?:"[^"]*"|\'[^\']*\'|\S+)', attrs))
        return f"<{tag}{kept}>"

    md = re.sub(r"<(table|tr|td|th)\b([^>]*)>", clean_table_tag, md)
    md = re.sub(r"^[ \t]*\$\$ ?([\s\S]+?) ?\$\$[ \t]*$", lambda m: f"$$\n{m.group(1).strip()}\n$$", md, flags=re.M)
    md = re.sub(r"(^|[^$\\])\$ ([^$\n]+?) \$(?!\$)", lambda m: f"{m.group(1)}${m.group(2).strip()}$", md)
    return md.strip() + "\n"


def save_output_to_db(sample, model_id, status, remote_job_id="", markdown="", md_relpath="", images=None, error_msg=""):
    with DB_LOCK:
        conn = get_db()
        conn.execute(
            """INSERT INTO parsed_outputs
               (sample_id, model_id, pdf_sha256, status, remote_job_id, markdown, md_relpath,
                images_json, char_count, error_msg, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(sample_id, model_id) DO UPDATE SET
                 pdf_sha256=excluded.pdf_sha256,
                 status=excluded.status,
                 remote_job_id=excluded.remote_job_id,
                 markdown=excluded.markdown,
                 md_relpath=excluded.md_relpath,
                 images_json=excluded.images_json,
                 char_count=excluded.char_count,
                 error_msg=excluded.error_msg,
                 updated_at=excluded.updated_at""",
            (
                sample["sample_id"],
                model_id,
                sample["pdf_sha256"],
                status,
                remote_job_id,
                markdown,
                md_relpath,
                json.dumps(images or []),
                len(markdown),
                error_msg,
                now_iso(),
            ),
        )
        conn.commit()
        conn.close()


def run_mineru_incremental(todo_samples, model_row, token):
    model_id = model_row["model_id"]
    cfg = json.loads(model_row["config_json"])
    if not todo_samples:
        print(f"[{model_id}] Up to date (0 pending samples).")
        return

    print(f"[{model_id}] Submitting batch of {len(todo_samples)} delta samples to MinerU...", flush=True)
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    body = json.dumps({
        "files": [
            {
                "name": f"{s['sample_id']}.pdf",
                "data_id": s["sample_id"],
                "is_ocr": bool(cfg.get("is_ocr", False)),
            }
            for s in todo_samples
        ],
        "model_version": cfg.get("model_version", "vlm"),
        "enable_formula": bool(cfg.get("enable_formula", True)),
        "enable_table": bool(cfg.get("enable_table", True)),
        "language": cfg.get("language", "ch"),
    }).encode()

    req = urllib.request.Request(f"{MINERU_BASE}/file-urls/batch", data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read())
    if resp.get("code") != 0:
        raise RuntimeError(f"[{model_id}] MinerU batch error: {resp}")

    batch_id = resp["data"]["batch_id"]
    file_urls = resp["data"]["file_urls"]

    def upload_one(sample, url):
        pdf_path = os.path.join(BENCH_DIR, sample["pdf_relpath"])
        urls = [url]
        m = re.match(r"^(https://[a-z0-9-]+)\.oss-([a-z0-9-]+)\.aliyuncs\.com(/.*)$", url)
        if m and not m.group(2).startswith("accelerate") and "Signature=" in url and "x-oss-signature-version" not in url:
            urls.insert(0, f"{m.group(1)}.oss-accelerate.aliyuncs.com{m.group(3)}")
        for attempt in range(3):
            target = urls[0] if attempt == 0 else urls[-1]
            r = subprocess.run(
                ["curl", "-sS", "-f", "--max-time", "120", "-X", "PUT", "-H", "Content-Type:", "--data-binary", f"@{pdf_path}", target],
                capture_output=True,
                text=True,
            )
            if r.returncode == 0:
                save_output_to_db(sample, model_id, "submitted", remote_job_id=batch_id)
                return
            if attempt == 2:
                raise RuntimeError(f"curl PUT failed: {r.stderr}")
            time.sleep(2)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for f in concurrent.futures.as_completed([ex.submit(upload_one, s, u) for s, u in zip(todo_samples, file_urls)]):
            f.result()

    by_id = {s["sample_id"]: s for s in todo_samples}
    pending = set(by_id.keys())
    t0 = time.time()
    while pending and (time.time() - t0 < 1800):
        time.sleep(4)
        try:
            p_req = urllib.request.Request(f"{MINERU_BASE}/extract-results/batch/{batch_id}", headers=headers, method="GET")
            with urllib.request.urlopen(p_req, timeout=60) as pr:
                p_resp = json.loads(pr.read())
        except Exception:
            continue

        for res in p_resp.get("data", {}).get("extract_result", []):
            did = res.get("data_id")
            if did not in pending:
                continue
            state = res.get("state")
            s = by_id[did]
            sdir = os.path.dirname(os.path.join(BENCH_DIR, s["pdf_relpath"]))
            out_dir = os.path.join(sdir, "outputs")
            os.makedirs(out_dir, exist_ok=True)
            if state == "done":
                with urllib.request.urlopen(res["full_zip_url"], timeout=120) as zr:
                    zbytes = zr.read()
                saved_imgs = []
                with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
                    md_names = [n for n in zf.namelist() if n.endswith(".md")]
                    md_content = zf.read(md_names[0]).decode("utf-8", errors="replace") if md_names else ""
                    img_dir = os.path.join(out_dir, f"{model_id}_images")
                    for n in zf.namelist():
                        if "/images/" in n or n.startswith("images/"):
                            bname = os.path.basename(n)
                            if bname:
                                os.makedirs(img_dir, exist_ok=True)
                                ipath = os.path.join(img_dir, bname)
                                open(ipath, "wb").write(zf.read(n))
                                saved_imgs.append(os.path.relpath(ipath, BENCH_DIR))
                md_content = md_content.replace("![](images/", f"![]({model_id}_images/")
                out_md = os.path.join(out_dir, f"{model_id}.md")
                open(out_md, "w").write(md_content)
                save_output_to_db(
                    s, model_id, "done", remote_job_id=batch_id,
                    markdown=md_content, md_relpath=os.path.relpath(out_md, BENCH_DIR), images=saved_imgs,
                )
                pending.remove(did)
                print(f"[{model_id}] Done {did} ({len(todo_samples) - len(pending)}/{len(todo_samples)})", flush=True)
            elif state == "failed":
                err = res.get("err_msg", "unknown error")
                save_output_to_db(s, model_id, "failed", remote_job_id=batch_id, error_msg=err)
                pending.remove(did)
                print(f"[{model_id}] FAILED {did}: {err}", flush=True)


def run_paddle_incremental(todo_samples, model_row, token):
    model_id = model_row["model_id"]
    cfg = json.loads(model_row["config_json"])
    model_name = cfg.get("model", "PaddleOCR-VL-1.5")
    if not todo_samples:
        print(f"[{model_id}] Up to date (0 pending samples).")
        return

    print(f"[{model_id}] Processing {len(todo_samples)} delta samples on PaddleOCR ({model_name})...", flush=True)

    def submit_or_resume(sample):
        if sample.get("existing_status") == "submitted" and sample.get("existing_job_id"):
            jid = sample["existing_job_id"]
            print(f"[{model_id}] Resuming {sample['sample_id']} -> job {jid}", flush=True)
            return (sample, jid)
        pdf_bytes = open(os.path.join(BENCH_DIR, sample["pdf_relpath"]), "rb").read()
        boundary = uuid.uuid4().hex
        opts = json.dumps({
            "useDocOrientationClassify": False,
            "useDocUnwarping": False,
            "useChartRecognition": bool(cfg.get("useChartRecognition", False)),
        })
        parts = []
        for k, v in (("model", model_name), ("optionalPayload", opts)):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{sample["sample_id"]}.pdf"\r\nContent-Type: application/pdf\r\n\r\n'.encode()
            + pdf_bytes
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode())
        body = b"".join(parts)

        for attempt in range(4):
            try:
                req = urllib.request.Request(
                    f"{PADDLE_BASE}/jobs",
                    data=body,
                    method="POST",
                    headers={
                        "Authorization": f"bearer {token}",
                        "Content-Type": f"multipart/form-data; boundary={boundary}",
                    },
                )
                with urllib.request.urlopen(req, timeout=300) as r:
                    resp = json.loads(r.read())
                if resp.get("code") == 0:
                    jid = str(resp["data"]["jobId"])
                    save_output_to_db(sample, model_id, "submitted", remote_job_id=jid)
                    print(f"[{model_id}] Submitted {sample['sample_id']} -> job {jid}", flush=True)
                    return (sample, jid)
                time.sleep(5 * (attempt + 1))
            except Exception as e:
                print(f"[{model_id}] Submit retry {attempt+1} for {sample['sample_id']}: {e}", flush=True)
                time.sleep(5 * (attempt + 1))
        return None

    active_jobs = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for f in concurrent.futures.as_completed([ex.submit(submit_or_resume, s) for s in todo_samples]):
            res = f.result()
            if res:
                s, jid = res
                active_jobs[jid] = s

    total_submitted = len(active_jobs)
    t0 = time.time()
    while active_jobs and (time.time() - t0 < 2400):
        time.sleep(5)
        for jid, sample in list(active_jobs.items()):
            try:
                req = urllib.request.Request(
                    f"{PADDLE_BASE}/jobs/{jid}",
                    headers={"Authorization": f"bearer {token}"},
                    method="GET",
                )
                with urllib.request.urlopen(req, timeout=60) as r:
                    resp = json.loads(r.read())
            except Exception:
                continue
            d = resp.get("data") or {}
            state = d.get("state")
            sdir = os.path.dirname(os.path.join(BENCH_DIR, sample["pdf_relpath"]))
            out_dir = os.path.join(sdir, "outputs")
            os.makedirs(out_dir, exist_ok=True)
            if state == "done":
                json_url = (d.get("resultUrl") or {}).get("jsonUrl")
                with urllib.request.urlopen(json_url, timeout=120) as jr:
                    jsonl = jr.read().decode("utf-8", errors="replace")
                raw_pages = []
                img_map = {}
                saved_imgs = []
                img_dir = os.path.join(out_dir, f"{model_id}_images")
                for line in jsonl.splitlines():
                    if not line.strip():
                        continue
                    j = json.loads(line)
                    for res in (j.get("result") or {}).get("layoutParsingResults") or []:
                        raw_pages.append(res.get("markdown", {}).get("text", ""))
                        for ipath, iurl in (res.get("markdown", {}).get("images") or {}).items():
                            bname = os.path.basename(ipath)
                            rel = f"{model_id}_images/{bname}"
                            img_map[ipath] = rel
                            try:
                                os.makedirs(img_dir, exist_ok=True)
                                local_img = os.path.join(img_dir, bname)
                                with urllib.request.urlopen(iurl, timeout=60) as ir:
                                    open(local_img, "wb").write(ir.read())
                                saved_imgs.append(os.path.relpath(local_img, BENCH_DIR))
                            except Exception:
                                pass
                cleaned = "\n\n".join(clean_paddle_md(p, lambda s: img_map.get(s, s)) for p in raw_pages)
                out_md = os.path.join(out_dir, f"{model_id}.md")
                open(out_md, "w").write(cleaned)
                save_output_to_db(
                    sample, model_id, "done", remote_job_id=jid,
                    markdown=cleaned, md_relpath=os.path.relpath(out_md, BENCH_DIR), images=saved_imgs,
                )
                del active_jobs[jid]
                print(f"[{model_id}] Done {sample['sample_id']} ({total_submitted - len(active_jobs)}/{total_submitted})", flush=True)
            elif state == "failed":
                err = d.get("errorMsg", "unknown error")
                save_output_to_db(sample, model_id, "failed", remote_job_id=jid, error_msg=err)
                del active_jobs[jid]
                print(f"[{model_id}] FAILED {sample['sample_id']}: {err}", flush=True)


def cmd_run(args):
    conn = get_db()
    init_defaults(conn)
    mineru_token, paddle_token = load_zotero_tokens()

    models = conn.execute("SELECT * FROM models WHERE enabled = 1 ORDER BY created_at").fetchall()
    if args.models:
        wanted = set(args.models.split(","))
        models = conn.execute("SELECT * FROM models WHERE model_id IN ({})".format(",".join("?" * len(wanted))), tuple(wanted)).fetchall()

    samples_q = "SELECT s.* FROM samples s JOIN categories c ON c.category_id = s.category_id WHERE 1=1"
    q_params = []
    if args.categories:
        cset = args.categories.split(",")
        samples_q += f" AND s.category_id IN ({','.join('?' * len(cset))})"
        q_params.extend(cset)
    elif not args.samples:
        samples_q += " AND c.enabled = 1"
    if args.samples:
        sset = args.samples.split(",")
        samples_q += f" AND s.sample_id IN ({','.join('?' * len(sset))})"
        q_params.extend(sset)
    samples = [dict(r) for r in conn.execute(samples_q + " ORDER BY s.sample_id", tuple(q_params)).fetchall()]

    tasks = []
    for m in models:
        mid = m["model_id"]
        todo = []
        for s in samples:
            row = conn.execute(
                "SELECT status, remote_job_id, pdf_sha256 FROM parsed_outputs WHERE sample_id = ? AND model_id = ?",
                (s["sample_id"], mid),
            ).fetchone()
            if not args.force and row and row["status"] == "done" and row["pdf_sha256"] == s["pdf_sha256"]:
                continue
            s_copy = dict(s)
            if row and row["pdf_sha256"] == s["pdf_sha256"]:
                s_copy["existing_status"] = row["status"]
                s_copy["existing_job_id"] = row["remote_job_id"]
            todo.append(s_copy)

        if m["provider"] == "mineru-cloud":
            tasks.append((mid, lambda t=todo, mr=m: run_mineru_incremental(t, mr, mineru_token)))
        elif m["provider"] == "paddleocr":
            tasks.append((mid, lambda t=todo, mr=m: run_paddle_incremental(t, mr, paddle_token)))

    conn.close()
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in concurrent.futures.as_completed(futs):
            name = futs[f]
            try:
                f.result()
            except Exception as e:
                print(f"[{name}] Error: {e}", flush=True)


# ---------------------------------------------------------------------------
# Incremental Evaluation Management & Report Generation
# ---------------------------------------------------------------------------
def cmd_pending_evals(args):
    conn = get_db()
    init_defaults(conn)
    rows = conn.execute(
        """SELECT s.category_id, s.sample_id, p.model_id, s.png_relpath, p.md_relpath, c.enabled AS cat_enabled
           FROM parsed_outputs p
           JOIN samples s ON s.sample_id = p.sample_id
           JOIN categories c ON c.category_id = s.category_id
           LEFT JOIN evaluations e
             ON e.sample_id = p.sample_id AND e.model_id = p.model_id AND e.pdf_sha256 = s.pdf_sha256
           WHERE p.status = 'done' AND p.pdf_sha256 = s.pdf_sha256 AND e.overall_score IS NULL
           ORDER BY s.category_id, s.sample_id, p.model_id"""
    ).fetchall()

    if args.category:
        rows = [r for r in rows if r["category_id"] == args.category]
    else:
        rows = [r for r in rows if r["cat_enabled"]]

    if not rows:
        print("All parsed (sample, model) pairs have up-to-date evaluations!")
        return

    print(f"Found {len(rows)} un-evaluated (sample, model) pairs:\n")
    by_cat = {}
    for r in rows:
        by_cat.setdefault(r["category_id"], []).append(dict(r))

    for cid, items in by_cat.items():
        print(f"Category [{cid}]: {len(items)} pending evaluations")
        for it in items:
            print(f"  - {it['sample_id']} x {it['model_id']} (png: {it['png_relpath']}, md: {it['md_relpath']})")
    print("\nRecord evaluations via: `python benchmark/harness.py record-eval <sample_id> <model_id> <score> --dims '{...}' --notes '...'`")


def cmd_record_eval(args):
    conn = get_db()
    init_defaults(conn)
    shash = _get_sample_hash(conn, args.sample_id)
    if not shash:
        sys.exit(f"Unknown sample_id: {args.sample_id}")
    dims = json.loads(args.dims) if args.dims else {}
    _upsert_eval(conn, args.sample_id, args.model_id, shash, float(args.score), dims, args.notes or "", now_iso(), args.evaluator)
    conn.commit()
    print(f"Recorded evaluation: {args.sample_id} x {args.model_id} = {float(args.score):.2f}")


def cmd_report(args):
    conn = get_db()
    init_defaults(conn)
    cats = conn.execute("SELECT * FROM categories WHERE enabled = 1 ORDER BY created_at, category_id").fetchall()
    models = conn.execute("SELECT * FROM models WHERE enabled = 1 ORDER BY created_at, model_id").fetchall()

    # Compute overall & per-category averages
    model_cat_avg = {m["model_id"]: {} for m in models}
    for m in models:
        mid = m["model_id"]
        for c in cats:
            cid = c["category_id"]
            val = conn.execute(
                """SELECT AVG(e.overall_score) FROM evaluations e
                   JOIN samples s ON s.sample_id = e.sample_id
                   WHERE s.category_id = ? AND e.model_id = ? AND e.pdf_sha256 = s.pdf_sha256""",
                (cid, mid),
            ).fetchone()[0]
            model_cat_avg[mid][cid] = val

    def overall_avg(mid):
        vals = [v for v in model_cat_avg[mid].values() if v is not None]
        return sum(vals) / len(vals) if vals else 0.0

    ranked_models = sorted(models, key=lambda m: overall_avg(m["model_id"]), reverse=True)

    lines = [
        "# 学术论文复杂版面解析基准评测报告（Zotero Agent Parser Benchmark）",
        "",
        f"> 自动生成自 SQLite 数据库 [`benchmark.db`](benchmark.db)（更新时间：{now_iso()}）",
        "",
        "## 1. 全局模型总榜（0–10 分制）",
        "",
    ]

    cat_headers = " | ".join(f"{c['title']}<br>`{c['category_id']}`" for c in cats)
    lines.append(f"| 排名 | 模型 ID | 服务商与说明 | {cat_headers} | **总均分** |")
    lines.append("| :---: | :--- | :--- | " + " | ".join(":---:" for _ in cats) + " | :---: |")

    for idx, m in enumerate(ranked_models, 1):
        mid = m["model_id"]
        c_scores = " | ".join(
            f"{model_cat_avg[mid][c['category_id']]:.2f}" if model_cat_avg[mid][c["category_id"]] is not None else "—"
            for c in cats
        )
        lines.append(f"| **{idx}** | **`{mid}`** | {m['description']} | {c_scores} | **{overall_avg(mid):.2f}** |")

    lines.append("\n---\n")
    lines.append("## 2. 各类别样本得分明细\n")

    for c in cats:
        cid = c["category_id"]
        lines.append(f"### {c['title']}（`{cid}`）")
        lines.append(f"- **版面特征**：{c['description']}")
        if os.path.exists(os.path.join(DATASET_DIR, cid, "eval_report.md")):
            lines.append(f"- **详细视觉分析报告**：[dataset/{cid}/eval_report.md](dataset/{cid}/eval_report.md)\n")
        else:
            lines.append("")

        csamples = conn.execute("SELECT * FROM samples WHERE category_id = ? ORDER BY sample_id", (cid,)).fetchall()
        m_headers = " | ".join(f"`{m['model_id']}`" for m in ranked_models)
        lines.append(f"| 样本 ID | 来源 PDF (Key & Page) | 版面挑战简述 | {m_headers} |")
        lines.append("| :--- | :--- | :--- | " + " | ".join(":---:" for _ in ranked_models) + " |")

        for s in csamples:
            sid = s["sample_id"]
            s_scores = []
            for m in ranked_models:
                row = conn.execute(
                    "SELECT overall_score FROM evaluations WHERE sample_id = ? AND model_id = ? AND pdf_sha256 = ?",
                    (sid, m["model_id"], s["pdf_sha256"]),
                ).fetchone()
                s_scores.append(f"{row['overall_score']:.2f}" if row else "—")
            desc_short = (s["description"] or "")[:70] + ("…" if len(s["description"] or "") > 70 else "")
            lines.append(f"| [`{sid}`]({s['png_relpath']}) | `{s['zotero_key']}` p.{s['page_1based']} | {desc_short} | {' | '.join(s_scores)} |")
        lines.append("")

    out_path = args.out or os.path.join(BENCH_DIR, "REPORT.md")
    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Generated benchmark report -> {out_path}")


def cmd_preview(args):
    import pymupdf
    matches = glob.glob(os.path.join(STORAGE_DIR, args.zotero_key, "*.pdf"))
    if not matches:
        sys.exit(f"No PDF found in {STORAGE_DIR}/{args.zotero_key}")
    doc = pymupdf.open(matches[0])
    page = doc[int(args.page) - 1]
    out_dir = os.path.join(BENCH_DIR, "previews")
    os.makedirs(out_dir, exist_ok=True)
    out_png = args.out or os.path.join(out_dir, f"{args.zotero_key}_p{args.page}.png")
    page.get_pixmap(dpi=args.dpi).save(out_png)
    doc.close()
    print(out_png)


def main():
    p = argparse.ArgumentParser(description="Zotero Agent Parser Extensible Benchmark Harness")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("migrate", help="Import existing dataset/ files & eval_report.json into benchmark.db")
    sub.add_parser("status", help="Show coverage matrix of categories, samples, models, and evaluations")

    p_prev = sub.add_parser("preview", help="Render a preview PNG of a Zotero PDF page")
    p_prev.add_argument("zotero_key")
    p_prev.add_argument("page", type=int)
    p_prev.add_argument("--dpi", type=int, default=120)
    p_prev.add_argument("--out", default="")

    p_cat = sub.add_parser("add-category", help="Add or update a layout category")
    p_cat.add_argument("category_id")
    p_cat.add_argument("title")
    p_cat.add_argument("--desc", default="")
    p_cat.add_argument("--rubric", default="{}")
    p_cat.add_argument("--disabled", action="store_true", help="Mark category as retired/disabled by default")

    p_mod = sub.add_parser("add-model", help="Register or update a parsing model")
    p_mod.add_argument("model_id")
    p_mod.add_argument("provider", choices=["mineru-cloud", "paddleocr", "custom-http"])
    p_mod.add_argument("config", help="JSON configuration string")
    p_mod.add_argument("--desc", default="")
    p_mod.add_argument("--disabled", action="store_true")

    p_sam = sub.add_parser("add-sample", help="Extract & register a single-page PDF sample")
    p_sam.add_argument("category_id")
    p_sam.add_argument("sample_id")
    p_sam.add_argument("source", help="Zotero attachment key (e.g. RBJEF8W4) or path to a PDF file")
    p_sam.add_argument("page", type=int, help="1-based page number")
    p_sam.add_argument("--desc", default="")
    p_sam.add_argument("--tags", default="")

    p_run = sub.add_parser("run", help="Incrementally run APIs for missing (sample, model) pairs")
    p_run.add_argument("--models", help="Comma-separated model IDs")
    p_run.add_argument("--categories", help="Comma-separated category IDs")
    p_run.add_argument("--samples", help="Comma-separated sample IDs")
    p_run.add_argument("--force", action="store_true", help="Re-run even if already cached in DB")

    p_pe = sub.add_parser("pending-evals", help="List parsed outputs awaiting visual evaluation")
    p_pe.add_argument("--category", default="")

    p_re = sub.add_parser("record-eval", help="Record a visual evaluation score into benchmark.db")
    p_re.add_argument("sample_id")
    p_re.add_argument("model_id")
    p_re.add_argument("score", type=float)
    p_re.add_argument("--dims", default="{}")
    p_re.add_argument("--notes", default="")
    p_re.add_argument("--evaluator", default="gemini-3.8-flash-subagent")

    p_rep = sub.add_parser("report", help="Generate REPORT.md from benchmark.db")
    p_rep.add_argument("--out", default="")

    args = p.parse_args()
    dispatch = {
        "migrate": cmd_migrate,
        "status": cmd_status,
        "preview": cmd_preview,
        "add-category": cmd_add_category,
        "add-model": cmd_add_model,
        "add-sample": cmd_add_sample,
        "run": cmd_run,
        "pending-evals": cmd_pending_evals,
        "record-eval": cmd_record_eval,
        "report": cmd_report,
    }
    dispatch[args.cmd](args)


if __name__ == "__main__":
    main()
