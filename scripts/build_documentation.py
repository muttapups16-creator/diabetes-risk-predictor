"""Create the four project DOCX guides with a shared professional design."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FIGURES = DOCS / "figures"
EVALUATION = json.loads((ROOT / "models" / "evaluation_metrics.json").read_text())
METADATA = json.loads((ROOT / "models" / "model_metadata.json").read_text())

BLACK = "000000"
WHITE = "FFFFFF"
DARK_TEAL = "0F4C5C"
LIGHT_TEAL = "E8F3F4"
PALE_BLUE = "F3F7F8"
LIGHT_GRAY = "D9D9D9"
MID_GRAY = "666666"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color: str = LIGHT_GRAY, size: str = "4") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    cant_split.set(qn("w:val"), "true")
    tr_pr.append(cant_split)


def remove_paragraph_borders(paragraph_or_style) -> None:
    """Remove inherited title borders that some Word styles add."""

    element = paragraph_or_style._element
    p_pr = element.get_or_add_pPr()
    borders = p_pr.find(qn("w:pBdr"))
    if borders is not None:
        p_pr.remove(borders)


def set_run_font(run, name: str = "Aptos", size: float | None = None, bold=None, color=None) -> None:
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.82)
    section.right_margin = Inches(0.82)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Aptos")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Aptos")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(BLACK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08

    title = styles["Title"]
    title.font.name = "Aptos Display"
    title._element.rPr.rFonts.set(qn("w:ascii"), "Aptos Display")
    title._element.rPr.rFonts.set(qn("w:hAnsi"), "Aptos Display")
    title.font.size = Pt(28)
    title.font.bold = True
    title.font.color.rgb = RGBColor.from_string(BLACK)
    title.paragraph_format.space_after = Pt(12)
    remove_paragraph_borders(title)

    heading_sizes = {"Heading 1": 18, "Heading 2": 14, "Heading 3": 11.5}
    for name, size in heading_sizes.items():
        style = styles[name]
        style.font.name = "Aptos Display"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Aptos Display")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Aptos Display")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(BLACK)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 8)
        style.paragraph_format.space_after = Pt(5)

    for section in doc.sections:
        section.header_distance = Inches(0.3)
        section.footer_distance = Inches(0.3)
        footer = section.footer
        paragraph = footer.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run("Diabetes Risk Prediction and Analytics   Version 1.0")
        set_run_font(run, size=8, color=MID_GRAY)


def add_cover(doc: Document, title: str, subtitle: str, audience: str) -> None:
    doc.add_paragraph("APNA AI PROJECT", style="Subtitle")
    for run in doc.paragraphs[-1].runs:
        set_run_font(run, size=11, bold=True, color=DARK_TEAL)
    title_paragraph = doc.add_paragraph(title, style="Title")
    remove_paragraph_borders(title_paragraph)
    subtitle_paragraph = doc.add_paragraph()
    subtitle_run = subtitle_paragraph.add_run(subtitle)
    set_run_font(subtitle_run, size=14, color=MID_GRAY)
    subtitle_paragraph.paragraph_format.space_after = Pt(24)

    details = [
        ("Project", "Diabetes Risk Prediction and Analytics"),
        ("Version", "1.0.0"),
        ("Audience", audience),
        ("Prepared", "21 September 2026"),
    ]
    add_table(doc, ["Document information", "Details"], details, widths=[1.8, 4.6])
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(22)
    run = paragraph.add_run(
        "Educational machine-learning project based on a synthetic 50,000-record dataset. "
        "Not for diagnosis, treatment, screening, or clinical decision-making."
    )
    set_run_font(run, size=10.5, bold=True)
    doc.add_page_break()


def add_opening(doc: Document, heading: str, text: str) -> None:
    doc.add_heading(heading, level=1)
    paragraph = doc.add_paragraph(text)
    paragraph.paragraph_format.space_after = Pt(10)


def add_bullets(doc: Document, items: list[str], level: int = 0) -> None:
    style = "List Bullet" if level == 0 else "List Bullet 2"
    for item in items:
        paragraph = doc.add_paragraph(style=style)
        paragraph.paragraph_format.space_after = Pt(3)
        paragraph.add_run(item)


def add_numbered(doc: Document, items: list[str]) -> None:
    for number, item in enumerate(items, 1):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.28)
        paragraph.paragraph_format.first_line_indent = Inches(-0.28)
        paragraph.paragraph_format.space_after = Pt(3)
        number_run = paragraph.add_run(f"{number}. ")
        set_run_font(number_run, bold=True)
        paragraph.add_run(item)


def add_code(doc: Document, lines: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.right_indent = Inches(0.25)
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(8)
    p_pr = paragraph._p.get_or_add_pPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), PALE_BLUE)
    p_pr.append(shading)
    run = paragraph.add_run(lines)
    set_run_font(run, name="Consolas", size=9)


def add_table(
    doc: Document,
    headers: list[str],
    rows,
    widths: list[float] | None = None,
    font_size: float = 9.2,
):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    header_cells = table.rows[0].cells
    set_repeat_table_header(table.rows[0])
    for index, header in enumerate(headers):
        cell = header_cells[index]
        cell.text = str(header)
        set_cell_shading(cell, DARK_TEAL)
        set_cell_border(cell)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                set_run_font(run, size=9.3, bold=True, color=WHITE)
        if widths:
            cell.width = Inches(widths[index])

    for row_index, row_values in enumerate(rows):
        new_row = table.add_row()
        prevent_row_split(new_row)
        cells = new_row.cells
        for column_index, value in enumerate(row_values):
            cell = cells[column_index]
            cell.text = str(value)
            set_cell_border(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index % 2:
                set_cell_shading(cell, PALE_BLUE)
            for paragraph in cell.paragraphs:
                paragraph.alignment = (
                    WD_ALIGN_PARAGRAPH.CENTER
                    if len(str(value)) < 22 and column_index > 0
                    else WD_ALIGN_PARAGRAPH.LEFT
                )
                for run in paragraph.runs:
                    set_run_font(run, size=font_size)
            if widths:
                cell.width = Inches(widths[column_index])
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_figure(doc: Document, path: Path, caption: str, width: float = 6.1) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Inches(width))
    caption_paragraph = doc.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_run = caption_paragraph.add_run(caption)
    set_run_font(caption_run, size=8.8, color=MID_GRAY)
    caption_paragraph.paragraph_format.space_after = Pt(8)


def add_source(doc: Document) -> None:
    doc.add_heading("Source and license", level=1)
    doc.add_paragraph(
        "Dataset: Diabetes Risk Prediction Dataset (50K patients), Mobeen Fatima, "
        "Kaggle, version 1. Dataset license: CC BY-SA 4.0."
    )
    doc.add_paragraph(
        "https://www.kaggle.com/datasets/mobeenfatimah/diabetes-risk-prediction-dataset-50k-patients"
    )


def save_document(doc: Document, filename: str) -> Path:
    path = DOCS / filename
    doc.save(path)
    return path


def create_figures() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    comparison = pd.read_csv(ROOT / "models" / "candidate_comparison.csv")
    fig, axis = plt.subplots(figsize=(7.2, 4.2))
    positions = range(len(comparison))
    width = 0.25
    axis.bar([p - width for p in positions], comparison["accuracy"], width, label="Accuracy")
    axis.bar(positions, comparison["balanced_accuracy"], width, label="Balanced accuracy")
    axis.bar([p + width for p in positions], comparison["macro_f1"], width, label="Macro F1")
    axis.set_xticks(list(positions), ["Gradient\nBoosting", "Logistic\nRegression", "Random\nForest"])
    axis.set_ylim(0, 1)
    axis.set_ylabel("Score")
    axis.set_title("Model comparison on the stratified holdout set")
    axis.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=3,
        frameon=False,
    )
    axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIGURES / "model_comparison.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    matrix = pd.read_csv(ROOT / "models" / "confusion_matrix.csv", index_col=0)
    fig, axis = plt.subplots(figsize=(6.4, 4.8))
    sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False, ax=axis)
    axis.set_title("Holdout confusion matrix")
    axis.set_xlabel("Predicted class")
    axis.set_ylabel("Actual class")
    fig.tight_layout()
    fig.savefig(FIGURES / "confusion_matrix.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8.6, 3.3))
    axis.axis("off")
    nodes = [
        (0.08, "Source CSV\n50,000 records"),
        (0.29, "Validation and\nfeature selection"),
        (0.50, "Preprocessing and\nmodel pipeline"),
        (0.71, "Saved model and\nmetrics"),
        (0.92, "Streamlit\napplication"),
    ]
    for x, label in nodes:
        axis.text(
            x,
            0.5,
            label,
            ha="center",
            va="center",
            fontsize=10,
            color="white",
            bbox=dict(boxstyle="round,pad=0.55", facecolor="#0F4C5C", edgecolor="#0F4C5C"),
        )
    for first, second in zip(nodes[:-1], nodes[1:]):
        axis.annotate(
            "",
            xy=(second[0] - 0.075, 0.5),
            xytext=(first[0] + 0.075, 0.5),
            arrowprops=dict(arrowstyle="->", color="#4F6D75", lw=1.8),
        )
    fig.tight_layout()
    fig.savefig(FIGURES / "architecture_flow.png", dpi=220, bbox_inches="tight", transparent=False)
    plt.close(fig)


def build_user_manual() -> Path:
    doc = Document()
    configure_document(doc)
    add_cover(
        doc,
        "Diabetes Risk Prediction User Manual",
        "Installation application use and result interpretation",
        "Learners, reviewers, instructors, and portfolio users",
    )
    add_opening(
        doc,
        "Purpose of this manual",
        "This manual explains how to install and use every application page, prepare a batch file, interpret model output, and troubleshoot common problems. The quickest route is to install the requirements, run the Streamlit command, review Model Performance, and then try Risk Assessment with an example record.",
    )
    doc.add_heading("What the application provides", level=2)
    add_bullets(
        doc,
        [
            "A dashboard for exploring 50,000 synthetic patient records.",
            "A single-record form that returns Low, Moderate, or High with class probabilities.",
            "A batch workflow that accepts a compatible CSV and returns downloadable predictions.",
            "A performance page with holdout metrics, cross-validation, confusion matrix, and feature importance.",
            "Clear warnings that the project is educational and not a clinical system.",
        ],
    )
    doc.add_heading("Before you begin", level=1)
    add_table(
        doc,
        ["Requirement", "Minimum"],
        [
            ("Python", "3.11 or later"),
            ("Operating system", "Windows, macOS, or Linux"),
            ("Memory", "4 GB recommended"),
            ("Browser", "Current Chrome, Edge, Firefox, or Safari"),
            ("Project files", "Keep the extracted directory structure unchanged"),
        ],
        widths=[2.1, 4.3],
    )
    doc.add_heading("Installation", level=1)
    add_numbered(
        doc,
        [
            "Extract the project ZIP into a normal working directory.",
            "Open a terminal in the diabetes-risk-predictor directory.",
            "Create and activate a virtual environment.",
            "Install the dependencies from requirements.txt.",
            "Start Streamlit and open the local address shown in the terminal.",
        ],
    )
    add_code(doc, "python -m venv .venv\nsource .venv/Scripts/activate\npython -m pip install -r requirements.txt\nstreamlit run app.py")
    doc.add_paragraph(
        "For PowerShell, activate with `.venv\\Scripts\\Activate.ps1`. For macOS or Linux, use `source .venv/bin/activate`."
    )

    doc.add_heading("Using the application", level=1)
    pages = [
        ("Home", "Read the purpose, dataset size, navigation summary, and medical-use warning."),
        ("Data Dashboard", "Filter records and review risk distribution, numeric comparisons, gender breakdown, missing values, and source rows."),
        ("Risk Assessment", "Enter all 33 model inputs, submit the form, and review the predicted class and probabilities."),
        ("Batch Prediction", "Download the template, upload a CSV, correct validation errors, run predictions, and download the result."),
        ("Model Performance", "Review the actual evaluation results before relying on a demonstration prediction."),
        ("About Project", "Review dataset attribution, design choices, privacy, limitations, and licenses."),
    ]
    add_table(doc, ["Page", "What to do"], pages, widths=[1.6, 4.8])

    doc.add_heading("Data Dashboard", level=2)
    doc.add_paragraph(
        "Use the sidebar to filter by gender, country, or risk category. All metrics and charts respond to the selected records. The page does not change the source CSV. Empty filter combinations display a clear message instead of a misleading zero summary."
    )
    add_bullets(
        doc,
        [
            "Filtered records shows the number of rows currently included.",
            "Average age and BMI ignore missing values.",
            "High-risk records shows the percentage within the filtered selection.",
            "The numeric comparison box plot can switch among BMI, blood glucose, HbA1c, fasting blood sugar, and age.",
        ],
    )

    doc.add_heading("Risk Assessment", level=2)
    add_numbered(
        doc,
        [
            "Expand each input section and review every default value.",
            "Replace defaults with the example values you want to test.",
            "Select Estimate risk category.",
            "Review the predicted category and the three probabilities.",
            "Read global feature importance only as model behavior, not as a personal explanation.",
        ],
    )
    doc.add_paragraph(
        "Defaults are medians or most-common categories learned from the synthetic dataset. They are provided for convenience and are not healthy targets or medical reference values."
    )

    doc.add_heading("Batch Prediction", level=2)
    doc.add_paragraph(
        "Use the bundled template because column names must match exactly. Extra columns are retained in the output. Missing required columns and non-numeric values stop prediction. Unseen categories and values outside the training range produce warnings so the user can review the data."
    )
    add_table(
        doc,
        ["Output column", "Meaning"],
        [
            ("Predicted_Diabetes_Risk", "Most likely model class"),
            ("Probability_Low", "Model confidence assigned to Low"),
            ("Probability_Moderate", "Model confidence assigned to Moderate"),
            ("Probability_High", "Model confidence assigned to High"),
        ],
        widths=[2.4, 4.0],
    )

    doc.add_heading("Interpreting model results", level=1)
    add_table(
        doc,
        ["Result", "Correct interpretation"],
        [
            ("Predicted class", "The synthetic class pattern selected by the model, not a diagnosis."),
            ("Probability", "Relative model confidence among three synthetic classes, not a clinical probability."),
            ("Feature importance", "Global performance sensitivity when a feature is shuffled, not causation."),
            ("Warning", "A technical data-quality condition that should be reviewed before using the output."),
        ],
        widths=[1.7, 4.7],
    )
    doc.add_paragraph(
        "The Low class has only 470 examples and 59.57% recall on the holdout set. A Low output is therefore not evidence that a real person is free from diabetes risk."
    )

    doc.add_heading("Troubleshooting", level=1)
    add_table(
        doc,
        ["Problem", "Resolution"],
        [
            ("streamlit command not found", "Activate the virtual environment and reinstall requirements.txt."),
            ("Model bundle not found", "Keep the models directory with the project or run python scripts/train_model.py."),
            ("Dataset not found", "Restore data/raw/diabetes_risk_prediction_dataset.csv."),
            ("Missing required columns", "Start with the bundled batch template and preserve the exact headers."),
            ("Non-numeric value error", "Remove text such as units or commas from numeric input cells."),
            ("Unseen category warning", "Check spelling and use a category from the training metadata when possible."),
            ("Port already in use", "Run streamlit run app.py --server.port 8502."),
        ],
        widths=[2.1, 4.3],
    )

    doc.add_heading("Privacy and responsible use", level=1)
    add_bullets(
        doc,
        [
            "The bundled dataset is synthetic and contains no real patient records.",
            "The application does not intentionally persist form values or uploaded files.",
            "Do not enter identifiable health information into a public or unreviewed deployment.",
            "A deployment owner must manage logs, access, retention, consent, security, and applicable law.",
            "Use the project for learning, demonstration, and portfolio discussion only.",
        ],
    )
    add_source(doc)
    return save_document(doc, "01_User_Manual.docx")


def build_architecture_guide() -> Path:
    doc = Document()
    configure_document(doc)
    add_cover(
        doc,
        "Diabetes Risk Prediction Project and Architecture Guide",
        "System design data flow model lifecycle and responsible AI controls",
        "Developers, technical reviewers, instructors, and interviewers",
    )
    add_opening(
        doc,
        "Architecture summary",
        "The project separates raw data, validation, preprocessing, training, saved artifacts, prediction services, and Streamlit presentation. The central design decision is to store preprocessing and classification in one fitted pipeline so training and inference use identical transformations. Target-derived fields are removed before model fitting.",
    )
    add_figure(doc, FIGURES / "architecture_flow.png", "Figure 1  End-to-end project flow", width=6.7)

    doc.add_heading("Design goals", level=1)
    add_bullets(
        doc,
        [
            "Reproducible training from one validated command.",
            "No target-derived leakage in model inputs.",
            "Consistent transformations during training, single prediction, and batch prediction.",
            "Transparent evaluation beyond overall accuracy.",
            "Clear separation between educational output and clinical use.",
            "Beginner-readable modules that remain testable and extensible.",
        ],
    )

    doc.add_heading("System components", level=1)
    components = [
        ("Source data", "Original 50,000-row CSV and attribution files."),
        ("Data layer", "Loads the CSV, calculates summaries, and applies dashboard filters."),
        ("Validation layer", "Checks schema, types, target classes, ranges, and batch inputs."),
        ("Preprocessing layer", "Fits imputation and category encoding inside Scikit-learn pipelines."),
        ("Training layer", "Compares candidates, evaluates holdout data, cross-validates, and refits."),
        ("Artifact layer", "Stores the fitted model, metadata, metrics, matrices, and importance."),
        ("Prediction layer", "Loads one bundle and produces consistent classes and probabilities."),
        ("Presentation layer", "Provides Streamlit pages without duplicating ML logic."),
        ("Test layer", "Verifies data, schema, preprocessing, saved artifacts, and prediction behavior."),
    ]
    add_table(doc, ["Component", "Responsibility"], components, widths=[1.7, 4.7])

    doc.add_heading("Source-code structure", level=1)
    structure = [
        ("src/config.py", "Paths, target, exclusions, random seed, and model version."),
        ("src/feature_schema.py", "The 33 model inputs, groups, units, and display labels."),
        ("src/data_loader.py", "CSV loading, profiling, and non-mutating dashboard filters."),
        ("src/data_validator.py", "Training and prediction validation reports."),
        ("src/preprocessing.py", "Linear and tree preprocessing definitions."),
        ("src/model_training.py", "Candidate fitting, selection, cross-validation, importance, and metadata."),
        ("src/model_evaluation.py", "Accuracy, balanced accuracy, F1, reports, and confusion matrices."),
        ("src/predictor.py", "Reusable single and batch prediction API."),
        ("src/batch_prediction.py", "Batch wrapper and CSV export."),
        ("src/visualization.py", "Reusable Matplotlib and Seaborn figures."),
        ("app.py and pages", "Streamlit user interface and navigation."),
    ]
    add_table(doc, ["Path", "Purpose"], structure, widths=[2.1, 4.3], font_size=8.8)

    doc.add_heading("Data model", level=1)
    doc.add_paragraph(
        "The CSV contains 41 columns: one identifier, 36 candidate predictors, three target-derived fields, and one target. The production model uses 33 inputs after removing the identifier, leakage fields, and three unnecessary proxy variables."
    )
    add_table(
        doc,
        ["Feature group", "Count", "Examples"],
        [
            ("Numeric model inputs", "20", "Age, BMI, HbA1c, fasting blood sugar, blood pressure"),
            ("Categorical model inputs", "13", "Diet quality, family history, hypertension, activity"),
            ("Leakage exclusions", "3", "Risk score, generated recommendation, consultation flag"),
            ("Responsible-use exclusions", "3", "Country, work type, residence type"),
            ("Identifier exclusion", "1", "Patient ID"),
            ("Target", "1", "Diabetes risk"),
        ],
        widths=[2.0, 0.8, 3.6],
    )

    doc.add_heading("Leakage analysis", level=1)
    doc.add_paragraph(
        "Diabetes_Risk_Score perfectly defines the class bands: 13 to 34 is Low, 35 to 64 is Moderate, and 65 to 100 is High. Each AI recommendation also maps to exactly one target class. Consultation status is closely tied to the target. Including these columns would create an unrealistically easy prediction task and invalidate the evaluation."
    )

    doc.add_heading("Preprocessing and inference", level=1)
    add_numbered(
        doc,
        [
            "Select the authoritative 33 model columns in a fixed order.",
            "Impute missing numeric values with training-data medians.",
            "Impute missing categorical values with the most frequent training category.",
            "Ordinal-encode categorical values and reserve minus one for unseen categories.",
            "Pass transformed values to the fitted histogram gradient boosting classifier.",
            "Return one class and three class probabilities.",
        ],
    )
    doc.add_paragraph(
        "All steps are saved in one Pipeline object. This prevents the application from accidentally using different imputation or encoding logic from training."
    )

    doc.add_heading("Model training lifecycle", level=1)
    add_numbered(
        doc,
        [
            "Validate source schema and all three target classes.",
            "Create a stratified 80/20 holdout split using random seed 42.",
            "Train logistic regression, random forest, and histogram gradient boosting.",
            "Select by macro F1, with balanced accuracy and class recall as supporting measures.",
            "Run five-fold stratified cross-validation on the selected design.",
            "Calculate permutation importance on the untouched holdout set.",
            "Refit the final pipeline on all 50,000 records and save it with metadata.",
        ],
    )
    add_figure(doc, FIGURES / "model_comparison.png", "Figure 2  Candidate model comparison", width=6.4)

    doc.add_heading("Evaluation results", level=1)
    rows = []
    for row in EVALUATION["candidate_comparison"]:
        rows.append(
            (
                row["model"],
                f"{row['accuracy']:.3f}",
                f"{row['balanced_accuracy']:.3f}",
                f"{row['macro_f1']:.3f}",
                f"{row['low_recall']:.3f}",
            )
        )
    add_table(
        doc,
        ["Model", "Accuracy", "Balanced accuracy", "Macro F1", "Low recall"],
        rows,
        widths=[2.1, 1.0, 1.3, 1.0, 1.0],
        font_size=8.7,
    )
    add_figure(doc, FIGURES / "confusion_matrix.png", "Figure 3  Selected-model holdout confusion matrix", width=5.7)
    doc.add_paragraph(
        "The selected model correctly classified 6,857 High, 2,458 Moderate, and 56 Low records. It did not classify any Low record as High, but 38 Low records were classified as Moderate. The rare Low class remains the principal performance limitation."
    )

    doc.add_heading("Saved artifacts", level=1)
    add_table(
        doc,
        ["Artifact", "Consumer"],
        [
            ("diabetes_risk_pipeline.joblib", "Risk assessment, batch prediction, automated tests"),
            ("model_metadata.json", "Input form, validation, audit, reproducibility"),
            ("evaluation_metrics.json", "Model performance page and documentation"),
            ("feature_importance.csv", "Performance page and global feature review"),
            ("candidate_comparison.csv", "Model comparison and documentation"),
            ("confusion_matrix.csv", "Performance visualization and reconciliation"),
        ],
        widths=[2.5, 3.9],
    )

    doc.add_heading("Security privacy and responsible AI", level=1)
    add_bullets(
        doc,
        [
            "The bundled dataset is synthetic, but the application should still avoid persisting uploaded data.",
            "Input validation protects model integrity; it is not a clinical safety check.",
            "Probability output must be described as model confidence, not calibrated clinical risk.",
            "Country, work type, and residence type are excluded to reduce unnecessary proxy variables.",
            "A real healthcare use case would require clinical validation, subgroup analysis, governance, monitoring, and legal review.",
        ],
    )

    doc.add_heading("Extension options", level=1)
    add_table(
        doc,
        ["Enhancement", "Architectural impact"],
        [
            ("Probability calibration", "Add calibration on training folds and evaluate Brier or log loss."),
            ("Local explanations", "Add a validated explanation method and state its limitations."),
            ("Authentication", "Place the application behind an identity provider and role checks."),
            ("Prediction monitoring", "Log non-identifying aggregate drift metrics with retention controls."),
            ("External validation", "Evaluate a separate, governed dataset before any real-world claim."),
            ("API deployment", "Wrap predictor functions in FastAPI and preserve the same model bundle."),
        ],
        widths=[2.1, 4.3],
    )
    add_source(doc)
    return save_document(doc, "02_Project_Architecture_Guide.docx")


def build_developer_report() -> Path:
    doc = Document()
    configure_document(doc)
    add_cover(
        doc,
        "Diabetes Risk Prediction Developer Testing and Project Report",
        "Codebase guide reproducible workflow verification and delivery record",
        "Developers, maintainers, evaluators, and technical learners",
    )
    add_opening(
        doc,
        "Delivery summary",
        "Version 1.0 delivers a complete Streamlit and Scikit-learn project using the supplied 50,000-row CSV. The final package contains the original attributed dataset, trained model, evaluation artifacts, five application pages, a guided notebook, 36 automated tests, and four Word guides. All core tests passed before packaging.",
    )
    doc.add_heading("Completed scope", level=1)
    phases = [
        ("1", "Data audit", "Validated 50,000 rows, 41 columns, no duplicates, and 20,810 missing cells."),
        ("2", "Leakage review", "Removed identifier, three target-derived fields, and three proxy variables."),
        ("3", "Preprocessing", "Implemented median and mode imputation plus categorical encoding."),
        ("4", "Model comparison", "Compared three leakage-safe pipelines on a stratified holdout set."),
        ("5", "Evaluation", "Added class metrics, confusion matrix, five-fold CV, and permutation importance."),
        ("6", "Application", "Built dashboard, assessment, batch, performance, and about pages."),
        ("7", "Testing", "Added and passed 36 automated tests plus compilation and artifact checks."),
        ("8", "Documentation", "Prepared user, architecture, developer, and interview guides."),
        ("9", "Packaging", "Prepared the versioned project ZIP with licenses and attribution."),
    ]
    add_table(doc, ["Phase", "Area", "Delivered result"], phases, widths=[0.6, 1.5, 4.3], font_size=8.8)

    doc.add_heading("Dataset audit", level=1)
    add_table(
        doc,
        ["Check", "Result"],
        [
            ("Rows", "50,000"),
            ("Columns", "41"),
            ("Duplicate rows", "0"),
            ("Duplicate patient identifiers", "0"),
            ("Missing cells", "20,810"),
            ("Low class", "470 records or 0.94%"),
            ("Moderate class", "12,937 records or 25.87%"),
            ("High class", "36,593 records or 73.19%"),
        ],
        widths=[2.6, 3.8],
    )
    doc.add_paragraph(
        "Missingness is intentional in the source description. The pipeline preserves raw data and learns imputation values inside each fitted training fold, which avoids using holdout information during preprocessing."
    )

    doc.add_heading("Development environment", level=1)
    add_table(
        doc,
        ["Item", "Project setting"],
        [
            ("Python", "3.11 or later"),
            ("Data", "Pandas 2.2 or later"),
            ("Machine learning", "Scikit-learn 1.6 to 1.8"),
            ("Application", "Streamlit 1.42 or later"),
            ("Charts", "Matplotlib and Seaborn"),
            ("Tests", "Python unittest"),
            ("Serialization", "Joblib"),
        ],
        widths=[2.0, 4.4],
    )

    doc.add_heading("Developer commands", level=1)
    doc.add_heading("Create the environment", level=2)
    add_code(doc, "python -m venv .venv\nsource .venv/Scripts/activate\npython -m pip install -r requirements.txt")
    doc.add_heading("Validate and retrain", level=2)
    add_code(doc, "python scripts/validate_dataset.py\npython scripts/train_model.py")
    doc.add_heading("Run the application", level=2)
    add_code(doc, "streamlit run app.py")
    doc.add_heading("Run verification", level=2)
    add_code(doc, "python -m unittest discover -s tests -v\npython scripts/run_quality_checks.py")

    doc.add_heading("Codebase guide", level=1)
    modules = [
        ("Configuration", "src/config.py", "Central paths, seeds, target, exclusions, and versions."),
        ("Schema", "src/feature_schema.py", "Authoritative input lists, groups, labels, and units."),
        ("Data", "src/data_loader.py", "Read and summarize source data without modifying it."),
        ("Validation", "src/data_validator.py", "Return explicit errors, warnings, and aligned frames."),
        ("Preprocessing", "src/preprocessing.py", "Construct reusable ColumnTransformer objects."),
        ("Training", "src/model_training.py", "Compare, validate, explain, refit, and package models."),
        ("Evaluation", "src/model_evaluation.py", "Calculate consistent multiclass metrics."),
        ("Prediction", "src/predictor.py", "Load the bundle and serve one or many records."),
        ("Batch", "src/batch_prediction.py", "CSV result workflow."),
        ("Visuals", "src/visualization.py", "Reusable charts with fixed risk ordering."),
        ("Application", "app.py and pages", "User interface with no duplicated model code."),
    ]
    add_table(doc, ["Area", "Path", "Responsibility"], modules, widths=[1.2, 2.0, 3.2], font_size=8.5)

    doc.add_heading("Training implementation", level=1)
    add_numbered(
        doc,
        [
            "Read the original CSV and validate the complete training schema.",
            "Select only the 33 approved input columns.",
            "Use stratification so all classes are represented proportionally in training and holdout data.",
            "Fit each candidate preprocessing pipeline only on training records.",
            "Evaluate the untouched holdout set and rank candidates by macro F1.",
            "Cross-validate the winning design and calculate model-agnostic feature importance.",
            "Refit on the full dataset and save the pipeline with reproducibility metadata.",
        ],
    )
    add_figure(doc, FIGURES / "model_comparison.png", "Figure 1  Candidate comparison used for model selection", width=6.2)

    doc.add_heading("Testing strategy", level=1)
    test_rows = [
        ("Data loading", "5", "Shape, missing file, empty file, summary, non-mutating filters"),
        ("Validation", "9", "Schema, classes, numeric types, warnings, ranges, empty input"),
        ("Feature schema", "4", "Count, overlap, grouped coverage, units"),
        ("Preprocessing", "4", "Output shape, imputation, encoding, categorical mask"),
        ("Prediction", "6", "Bundle, class, probability sum, row count, immutability, errors"),
        ("Batch workflow", "2", "Prediction columns and downloadable CSV"),
        ("Model artifacts", "6", "Leakage, proxies, performance, CV, comparison, reconciliation"),
        ("Total", "36", "All tests passed"),
    ]
    add_table(doc, ["Test area", "Tests", "Coverage"], test_rows, widths=[1.6, 0.7, 4.1], font_size=8.7)

    doc.add_heading("Quality evidence", level=1)
    add_table(
        doc,
        ["Verification", "Outcome"],
        [
            ("Dataset validator", "VALID"),
            ("Python compilation", "Passed for app, pages, scripts, source, and tests"),
            ("Automated tests", "36 passed"),
            ("Prediction probabilities", "Verified to sum to one"),
            ("Confusion-matrix reconciliation", "10,000 predictions match holdout size"),
            ("Leakage check", "No excluded target-derived field in model features"),
            ("Proxy check", "Country, work type, and residence type absent from model inputs"),
            ("Model artifact load", "Saved pipeline loads and predicts successfully"),
        ],
        widths=[2.3, 4.1],
    )

    doc.add_heading("Model results", level=1)
    holdout = EVALUATION["holdout_metrics"]
    add_table(
        doc,
        ["Metric", "Holdout result", "Why it matters"],
        [
            ("Accuracy", f"{holdout['accuracy']:.4f}", "Overall correctness; affected by class imbalance"),
            ("Balanced accuracy", f"{holdout['balanced_accuracy']:.4f}", "Average recall across classes"),
            ("Macro F1", f"{holdout['macro_f1']:.4f}", "Equal weight to each class"),
            ("Weighted F1", f"{holdout['weighted_f1']:.4f}", "F1 weighted by class frequency"),
            ("Low recall", f"{holdout['classification_report']['Low']['recall']:.4f}", "Minority-class sensitivity"),
            ("High recall", f"{holdout['classification_report']['High']['recall']:.4f}", "High-class sensitivity"),
        ],
        widths=[1.6, 1.3, 3.5],
    )
    add_figure(doc, FIGURES / "confusion_matrix.png", "Figure 2  Holdout prediction counts", width=5.4)

    doc.add_heading("Maintenance workflow", level=1)
    add_numbered(
        doc,
        [
            "Replace the raw CSV only with an intentionally approved dataset version.",
            "Run validate_dataset.py and resolve every error before training.",
            "Review schema, leakage, target definitions, and license changes.",
            "Run train_model.py and compare new metrics with the previous release.",
            "Run all tests and manually review each Streamlit page.",
            "Update the model card, changelog, version, and documentation.",
            "Package a new version without caches, virtual environments, or temporary output files.",
        ],
    )

    doc.add_heading("Known limitations and next work", level=1)
    add_bullets(
        doc,
        [
            "Streamlit is a learning-friendly interface, not a clinical production architecture.",
            "The synthetic target may reflect rule-based construction more than real clinical outcomes.",
            "The Low class is severely underrepresented and has lower recall.",
            "The model probabilities are not clinically calibrated.",
            "No authentication, persistent database, or production monitoring is included.",
            "A future version could add calibration, external validation, subgroup metrics, drift monitoring, and an API while retaining the same tested core modules.",
        ],
    )
    add_source(doc)
    return save_document(doc, "03_Developer_Testing_Project_Report.docx")


def build_interview_guide() -> Path:
    doc = Document()
    configure_document(doc)
    add_cover(
        doc,
        "Diabetes Risk Prediction Interview and Career Guide",
        "Project explanation technical questions demonstration and resume use",
        "Learners preparing for data science machine learning and Python interviews",
    )
    add_opening(
        doc,
        "How to present this project",
        "Present the project as an end-to-end multiclass ML system, not only as a model. Lead with the problem, then explain data audit, leakage prevention, class imbalance, reusable preprocessing, evaluation, Streamlit deployment, testing, and limitations. State clearly that the dataset is synthetic and the application is not a medical system.",
    )

    doc.add_heading("Thirty-second project pitch", level=1)
    doc.add_paragraph(
        "I built a Streamlit diabetes-risk analytics project using 50,000 synthetic records. I audited missing values and class imbalance, removed target-derived leakage fields, compared three Scikit-learn pipelines, and selected histogram gradient boosting using macro F1. The selected model achieved 93.71% holdout accuracy and 0.831 macro F1. I packaged preprocessing with the classifier, added single and batch prediction, five-fold cross-validation, feature importance, 36 automated tests, and responsible-use documentation."
    )

    doc.add_heading("Two-minute explanation", level=1)
    add_numbered(
        doc,
        [
            "Problem: demonstrate multiclass risk prediction and healthcare-data analytics using synthetic data.",
            "Data: 50,000 rows, 41 columns, 20,810 missing cells, and a strongly imbalanced three-class target.",
            "Leakage: risk score and generated recommendation mapped directly to the target, so I excluded them and the consultation flag.",
            "Pipeline: the model uses 20 numeric and 13 categorical inputs with learned imputation and encoding inside one Scikit-learn pipeline.",
            "Selection: I compared logistic regression, random forest, and histogram gradient boosting using a stratified holdout and macro F1.",
            "Result: gradient boosting reached 0.831 macro F1 and five-fold mean macro F1 of 0.830.",
            "Product: Streamlit provides EDA, single prediction, batch prediction, performance, and responsible-use pages.",
            "Quality: 36 tests verify loaders, validators, preprocessing, artifact integrity, probabilities, and batch output.",
            "Limitation: the data is synthetic and the rare Low class has only 470 records, so the system is educational only.",
        ],
    )

    doc.add_heading("Architecture story", level=1)
    add_figure(doc, FIGURES / "architecture_flow.png", "Figure 1  Architecture to explain during an interview", width=6.6)
    doc.add_paragraph(
        "Explain that the Streamlit layer never performs its own preprocessing. It calls a prediction module that loads one versioned bundle containing both transformations and the classifier. This reduces training-serving skew and makes single and batch predictions consistent."
    )

    doc.add_heading("Technical interview questions", level=1)
    questions = [
        ("Why is accuracy insufficient?", "High represents 73.19% of records and Low only 0.94%. A model can appear accurate while failing the minority class. I used macro F1, balanced accuracy, and per-class recall."),
        ("What was the main leakage risk?", "Diabetes_Risk_Score perfectly defines the target thresholds. AI recommendations also map one-to-one to risk classes. Including them would make evaluation meaningless."),
        ("Why use a Pipeline?", "It fits imputation and encoding only on training data and applies identical transformations during inference, reducing leakage and training-serving differences."),
        ("Why stratify the split?", "Stratification preserves the rare Low class in both training and holdout data. A random split without stratification could produce an unstable or unrepresentative evaluation."),
        ("Why macro F1 for selection?", "Macro F1 calculates F1 independently for each class and averages them equally, so the rare class affects model selection instead of being hidden by the majority."),
        ("Why compare logistic regression?", "It provides a simple, explainable baseline. Its high Low recall showed the impact of balanced weighting, but its precision and overall macro F1 were lower."),
        ("Why did random forest lose?", "It achieved strong High recall but only 9.57% Low recall. Its overall accuracy hid weak minority-class performance."),
        ("Why histogram gradient boosting?", "It captured nonlinear relationships, handled the compact encoded feature set efficiently, and produced the best holdout macro F1 with stable cross-validation."),
        ("How were missing values handled?", "Numeric fields use medians and categorical fields use the most frequent value, learned inside each training pipeline rather than from the full dataset before splitting."),
        ("How are unseen categories handled?", "The encoder maps unseen values to a reserved minus-one code. Validation also warns the user so the condition is visible."),
        ("What does permutation importance mean?", "It measures the drop in evaluation score after shuffling one raw input. It is global and model-specific; it does not prove causation or explain an individual."),
        ("Why refit on all data?", "After model selection and honest holdout evaluation, refitting uses every available synthetic record for the packaged demonstration model. The reported metrics still come from the untouched holdout and cross-validation."),
        ("What would you change for real healthcare data?", "I would require clinical ownership, external validation, calibrated probabilities, subgroup fairness analysis, privacy controls, monitoring, traceability, and regulatory review."),
        ("How did you test the project?", "I wrote 36 tests covering loading, validation, preprocessing, schema, predictions, batch export, leakage exclusions, artifact integrity, metrics, and matrix reconciliation."),
        ("How would you deploy it?", "For learning, Streamlit is enough. For production, I would separate a versioned prediction API from the UI, add authentication, secure logging, monitoring, and controlled model rollout."),
    ]
    for number, (question, answer) in enumerate(questions, 1):
        doc.add_heading(f"{number}  {question}", level=2)
        doc.add_paragraph(answer)

    doc.add_heading("Challenges and decisions", level=1)
    add_table(
        doc,
        ["Challenge", "Decision", "Reason"],
        [
            ("Target leakage", "Exclude three post-outcome fields", "Preserve honest evaluation"),
            ("Class imbalance", "Use stratification, explicit weights, and macro F1", "Make minority performance visible"),
            ("Missing values", "Impute inside the Pipeline", "Prevent preprocessing leakage"),
            ("UI with 33 inputs", "Group fields into five sections", "Keep the form understandable"),
            ("Healthcare context", "Use dataset ranges, not invented thresholds", "Avoid unsupported medical claims"),
            ("Sensitive proxies", "Exclude country, work, and residence", "Reduce unnecessary proxy use"),
        ],
        widths=[1.5, 2.2, 2.7],
        font_size=8.6,
    )

    doc.add_heading("Resume bullets", level=1)
    add_bullets(
        doc,
        [
            "Built an end-to-end Streamlit and Scikit-learn multiclass risk-prediction project using 50,000 synthetic healthcare records and 33 leakage-safe input features.",
            "Improved minority-class evaluation by using stratified validation, explicit class weighting, macro F1, balanced accuracy, and per-class recall instead of accuracy alone.",
            "Packaged imputation, categorical encoding, and histogram gradient boosting in one reproducible pipeline; achieved 93.71% holdout accuracy and 0.831 macro F1.",
            "Developed single and batch prediction workflows, model transparency pages, and 36 automated tests covering validation, preprocessing, predictions, and saved artifacts.",
            "Documented dataset licensing, target leakage, synthetic-data limitations, privacy, and responsible AI boundaries for a healthcare-themed educational application.",
        ],
    )

    doc.add_heading("Live demonstration checklist", level=1)
    add_numbered(
        doc,
        [
            "Open Home and state the educational and synthetic-data limitation.",
            "Use Data Dashboard to show class imbalance and missing values.",
            "Open Model Performance and explain why macro F1 drove selection.",
            "Show the confusion matrix and discuss the rare Low class honestly.",
            "Run one Risk Assessment and explain probabilities without calling them a diagnosis.",
            "Download the batch template, run a small file, and show result columns.",
            "Open source modules and explain separation between UI, validation, preprocessing, and prediction.",
            "Run the 36 automated tests from the terminal.",
        ],
    )

    doc.add_heading("Follow-up improvements to discuss", level=1)
    add_bullets(
        doc,
        [
            "Tune probability calibration and evaluate log loss or Brier score.",
            "Add an externally validated dataset and compare transportability.",
            "Add subgroup performance reporting and investigate disparity sources.",
            "Introduce experiment tracking and a model registry.",
            "Expose the tested predictor through FastAPI while retaining Streamlit as a client.",
            "Add drift monitoring, observability, authentication, and secure deployment controls.",
        ],
    )

    doc.add_heading("Final interview reminder", level=1)
    doc.add_paragraph(
        "Do not claim that 93.71% accuracy means the project is medically reliable. The strongest explanation is that you identified why the metric could mislead, prevented obvious leakage, evaluated every class, tested the implementation, and communicated the limitations clearly."
    )
    add_source(doc)
    return save_document(doc, "04_Interview_Career_Guide.docx")


def main() -> int:
    DOCS.mkdir(parents=True, exist_ok=True)
    create_figures()
    outputs = [
        build_user_manual(),
        build_architecture_guide(),
        build_developer_report(),
        build_interview_guide(),
    ]
    for output in outputs:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
