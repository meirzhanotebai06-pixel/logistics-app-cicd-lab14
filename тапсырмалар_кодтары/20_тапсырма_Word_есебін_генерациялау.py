from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Optional, Sequence

import docx
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
LAB_FOLDER = BASE_DIR.parent
REPORTS_DIR = BASE_DIR / "есептер_мен_нәтижелер"

COLOR_BLACK = RGBColor(0, 0, 0)
FONT_FAMILY = "Times New Roman"
FONT_SIZE_BODY = Pt(14)
FONT_SIZE_TABLE = Pt(11)


def set_run_font(
    run: docx.text.run.Run,
    size: Pt = FONT_SIZE_BODY,
    bold: bool = False,
    italic: bool = False,
) -> None:
    run.font.name = FONT_FAMILY
    run.font.size = size
    run.font.color.rgb = COLOR_BLACK
    run.bold = bold
    run.italic = italic
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), FONT_FAMILY)
    rFonts.set(qn("w:hAnsi"), FONT_FAMILY)
    rFonts.set(qn("w:cs"), FONT_FAMILY)
    rFonts.set(qn("w:eastAsia"), FONT_FAMILY)


def format_paragraph(
    p: docx.text.paragraph.Paragraph,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.JUSTIFY,
    first_line_indent: Optional[Cm] = Cm(1.25),
) -> None:
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.line_spacing = 1.0
    pf.first_line_indent = first_line_indent if first_line_indent is not None else Cm(0)


def add_heading_centered(doc: docx.Document, text: str) -> docx.text.paragraph.Paragraph:
    p = doc.add_paragraph()
    format_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=Cm(0))
    run = p.add_run(text)
    set_run_font(run, size=FONT_SIZE_BODY, bold=True)
    return p


def add_body_paragraph(
    doc: docx.Document,
    text: str,
    bold_prefix: str = "",
    first_line_indent: Cm = Cm(1.25),
) -> docx.text.paragraph.Paragraph:
    p = doc.add_paragraph()
    format_paragraph(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line_indent=first_line_indent)
    if bold_prefix:
        r_bold = p.add_run(bold_prefix)
        set_run_font(r_bold, size=FONT_SIZE_BODY, bold=True)
    if text:
        r_text = p.add_run(text)
        set_run_font(r_text, size=FONT_SIZE_BODY, bold=False)
    return p


def add_picture_with_caption(doc: docx.Document, img_path: Path, caption: str, width_cm: float = 15.8) -> None:
    if not img_path.exists():
        return
    p_img = doc.add_paragraph()
    format_paragraph(p_img, align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=Cm(0))
    run_img = p_img.add_run()
    run_img.add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    format_paragraph(p_cap, align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=Cm(0))
    run_cap = p_cap.add_run(caption)
    set_run_font(run_cap, size=Pt(12), bold=True)


def set_table_bw_borders(table: docx.table.Table) -> None:
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    borders = OxmlElement("w:tblBorders")
    for border_name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{border_name}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), "000000")
        borders.append(border)
    tblPr.append(borders)


def add_bw_table(
    doc: docx.Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths_cm: Optional[Sequence[float]] = None,
) -> None:
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_bw_borders(table)

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[c_idx])
        p = cell.paragraphs[0]
        format_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=Cm(0))
        r = p.add_run(h_text)
        set_run_font(r, size=FONT_SIZE_TABLE, bold=True)

    for r_idx, row_vals in enumerate(rows, start=1):
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[c_idx])
            p = cell.paragraphs[0]
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            format_paragraph(p, align=align, first_line_indent=Cm(0))
            r = p.add_run(str(val))
            set_run_font(r, size=FONT_SIZE_TABLE, bold=False)


# Тапсырма 20: CI/CD және Continuous Testing есебін Word форматында рәсімдеу
def build_document() -> Path:
    doc = docx.Document()

    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.PORTRAIT
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.0)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)

    add_heading_centered(doc, "ПРАКТИКАЛЫҚ ЖҰМЫС №14")
    add_heading_centered(doc, "Тақырыбы: CI/CD және Continuous Testing")
    add_body_paragraph(doc, "Өтебай Мейржан, тобы: АЖ-47.", bold_prefix="Орындаған: ")
    add_body_paragraph(
        doc,
        "LogisticsApp-CICD (логистикалық тасымалдау құнын есептеу, тапсырыс тіркеу, трекинг және ҚҚС шот-фактура сервисі).",
        bold_prefix="Бағдарламалық жоба: ",
    )
    add_body_paragraph(
        doc,
        "Git, GitHub Actions, Python 3.14, pytest, pytest-cov, Ruff, Bandit, Pylint, SonarQube/SonarCloud конфигурациясы.",
        bold_prefix="Қолданылған құралдар: ",
    )
    add_body_paragraph(
        doc,
        "автоматтандырылған тестілеуді CI/CD конвейеріне енгізу, Build, Unit Test, Coverage, Static Analysis және Quality Gate кезеңдерін құру, Failed Pipeline жағдайын талдап түзету және бағдарлама сапасын үздіксіз бақылау дағдыларын меңгеру.",
        bold_prefix="Жұмыс мақсаты: ",
    )

    # 1–4 тапсырмалар
    add_heading_centered(doc, "1. Git репозиторийін құру, Unit Test және тәуелділіктерді дайындау")
    add_body_paragraph(
        doc,
        "1–4 тапсырмалар аясында LogisticsApp жобасы үшін GitHub платформасында https://github.com/meirzhanotebai06-pixel/logistics-app-cicd-lab14 репозиторийі (main бұтағы) құрылып, бастапқы код git push -u origin main командасымен жүктелді. Жобаның бизнес-логикасы logistics_cicd/service.py модулінде іске асырылды, ал тәуелділіктер requirements.txt файлында (pytest, pytest-cov, coverage, ruff, pylint, bandit) бекітілді.",
    )
    add_body_paragraph(
        doc,
        "tests/test_unit_logistics.py файлында 15 автоматтандырылған Unit тест жазылды: жүйе күйі (health_status), қалалар арасындағы қашықтық, салмақ шекаралары (0.1–1000.0 кг), стандартты және жедел тарифтер, промокод жеңілдігі (CI10), трекинг кодын генерациялау, тапсырыс статустарының өту тізбегі және 12% ҚҚС шот-фактурасын есептеу.",
    )

    # 5–10 тапсырмалар
    add_heading_centered(doc, "2. GitHub Actions Workflow және CI/CD Pipeline кезеңдері")
    add_body_paragraph(
        doc,
        "5–10 тапсырмалар бойынша CI платформасы ретінде GitHub Actions таңдалып, .github/workflows/ci_cd_pipeline.yml конфигурациялық файлы жасалды. Конвейер 5 тізбекті кезеңнен (Stages) тұрады (1-кесте).",
    )

    add_bw_table(
        doc,
        ["№", "Pipeline Stage", "Орындалатын команда / Құрал", "Мақсаты мен тексерілетін шарт"],
        [
            ["1", "Build Stage", "python -m compileall logistics_cicd tests", "Синтаксистік қателерді және байткод жинақталуын тексеру"],
            ["2", "Test & Coverage", "pytest --junitxml=... --cov=logistics_cicd", "15 Unit тестті орындау және кодты қамтуды (Coverage) есептеу"],
            ["3", "Static Analysis", "ruff check, bandit -r, pylint, sonar-project", "Код тазалығын, AST қауіпсіздігін және сапа баллын тексеру"],
            ["4", "Quality Gate", "python ci_engine/quality_gate.py", "Coverage >= 85%, Failed == 0, Ruff/Bandit == 0, Pylint >= 9.0"],
            ["5", "Deploy Stage", "Staging Release Deployment", "Тек Quality Gate сәтті өткенде ғана релизді шығару"],
        ],
        col_widths_cm=[1.0, 3.3, 6.2, 7.5],
    )

    # 11–16 тапсырмалар
    run1 = json.loads((REPORTS_DIR / "11_12_тапсырма_Run1_бастапқы_pipeline.json").read_text(encoding="utf-8"))
    run2 = json.loads((REPORTS_DIR / "13_14_тапсырма_Run2_failed_pipeline.json").read_text(encoding="utf-8"))
    run3 = json.loads((REPORTS_DIR / "15_16_тапсырма_Run3_түзетілген_pipeline.json").read_text(encoding="utf-8"))

    add_heading_centered(doc, "3. Pipeline іске қосу, Failed Pipeline талдауы және қайта іске қосу")
    add_body_paragraph(
        doc,
        f"Бастапқы таза коммитте (Run #1) конвейердің барлық 5 кезеңі сәтті өтті: 15/15 Unit тест PASS, Test Coverage = {run1['quality_gate']['coverage_percent']}%, Ruff қателері = 0, Bandit осалдықтары = 0, Pylint бағасы = 10.0/10, Quality Gate = PASSED, Deploy = SUCCESS.",
    )
    add_body_paragraph(
        doc,
        "13–14 тапсырмаларға сәйкес calculate_shipping_price әдісінде express тарифінің есебіне әдейі логикалық ақау енгізілді (CI_INTENTIONAL_BUG=1). Run #2 іске қосылғанда Test Stage кезеңінде 2 Unit тест (test_08_shipping_price_express және test_09_shipping_price_with_promo) құлап, Quality Gate FAILED мәртебесін берді және Deploy кезеңі автоматты түрде бұғатталды (BLOCKED).",
    )
    add_body_paragraph(
        doc,
        "15–16 тапсырмаларда тариф формуласындағы ақау түзетіліп, конвейер қайта іске қосылды (Run #3). Барлық 15 тест қайтадан 100% PASS көрсетіп, Quality Gate ашылды және Staging ортасына орналастыру сәтті орындалды (2-кесте, 1-сурет).",
    )

    add_bw_table(
        doc,
        ["Іске қосу", "Build", "Unit Tests", "Coverage", "Static Analysis", "Quality Gate", "Deploy"],
        [
            ["Run #1 (Clean)", "SUCCESS", "15 / 15 PASS", f"{run1['quality_gate']['coverage_percent']}%", "0 err / 10.0", "PASSED", "SUCCESS"],
            ["Run #2 (Buggy)", "SUCCESS", "13 PASS, 2 FAIL", f"{run2['quality_gate']['coverage_percent']}%", "0 err / 10.0", "FAILED", "BLOCKED"],
            ["Run #3 (Fixed)", "SUCCESS", "15 / 15 PASS", f"{run3['quality_gate']['coverage_percent']}%", "0 err / 10.0", "PASSED", "SUCCESS"],
        ],
        col_widths_cm=[3.0, 2.2, 3.1, 2.1, 2.8, 2.5, 2.3],
    )

    add_picture_with_caption(
        doc,
        REPORTS_DIR / "14_16_тапсырма_график_pipeline_runs.png",
        "1-сурет. Run #1, Run #2 (Failed Pipeline) және Run #3 (Fixed) көрсеткіштерін салыстыру",
    )

    # 17–19 тапсырмалар
    add_heading_centered(doc, "4. Quality Gate, Test Artifacts және Continuous Testing схемасы")
    add_body_paragraph(
        doc,
        "17-тапсырма бойынша ci_engine/quality_gate.py скриптінде 5 міндетті критерийден тұратын Quality Gate орнатылды (3-кесте). Егер кемінде бір шарт орындалмаса, конвейер 1 қате кодымен тоқтап, бұзылған кодтың продакшнға өтуіне жол бермейді.",
    )

    qg = run3["quality_gate"]
    qg_rows = [
        [str(i + 1), c["metric"], str(c["threshold"]), str(c["actual"]), "PASSED" if c["passed"] else "FAILED"]
        for i, c in enumerate(qg["checks"])
    ]
    add_bw_table(
        doc,
        ["№", "Quality Gate метрикасы", "Шекті мән", "Нақты мән (Run #3)", "Мәртебесі"],
        qg_rows,
        col_widths_cm=[1.0, 6.8, 3.2, 3.8, 3.2],
    )

    add_body_paragraph(
        doc,
        "18-тапсырма бойынша әрбір іске қосу нәтижесінде ci_artifacts/ бумасында 6 тестілік артефакт сақталды: junit_report.xml (JUnit тест есебі), coverage.xml және coverage.json (кодты қамту метрикасы), bandit_report.json (қауіпсіздік есебі), quality_gate_report.json және pipeline_summary.json. 19-тапсырмаға сәйкес Continuous Testing процесінің толық схемасы (Git → Build → Test → Static Analysis → Quality Gate → Deploy) 2-суретте бейнеленген.",
    )

    add_picture_with_caption(
        doc,
        REPORTS_DIR / "19_тапсырма_схема_continuous_testing.png",
        "2-сурет. Git → Build → Test → Static Analysis → Quality Gate → Deploy үздіксіз тестілеу схемасы",
    )

    # Қорытынды
    add_heading_centered(doc, "5. Қорытынды")
    add_body_paragraph(
        doc,
        "Практикалық жұмыс барысында LogisticsApp жобасы үшін Git → Build → Test → Static Analysis → Quality Gate → Deploy логикасы бойынша толыққанды CI/CD конвейері мен Continuous Testing процесі құрылды. Автоматтандырылған 15 Unit тест (98.61% Coverage), статикалық талдау құралдары (Ruff, Bandit, Pylint 10/10) және Quality Gate механизмі Run #2 кезінде әдейі енгізілген тариф қатесін бірден анықтап, ақаулы релиздің Staging ортасына шығуын автоматты түрде бұғаттады.",
    )

    # Бақылау сұрақтары (1–20)
    add_heading_centered(doc, "6. Бақылау сұрақтарына жауаптар")
    qa_pairs = [
        ("1. CI дегеніміз не?", "Continuous Integration (Үздіксіз интеграция) — әзірлеушілердің код өзгерістерін ортақ репозиторийге жиі біріктіріп, әр коммит сайын автоматты жинақтау мен тестілеуден өткізу тәжірибесі."),
        ("2. CD дегеніміз не?", "Continuous Delivery / Continuous Deployment — тексеруден сәтті өткен бағдарламалық өнімді Staging немесе Production ортасына автоматты түрде жеткізу және орналастыру процесі."),
        ("3. CI/CD не үшін қажет?", "Интеграциялық қателерді ерте анықтау, қол еңбегін азайту, релиздерді жылдам әрі сенімді шығару үшін қажет."),
        ("4. Continuous Testing дегеніміз не?", "Бағдарламалық өнімді әзірлеу мен жеткізу конвейерінің әрбір кезеңінде автоматтандырылған тестілерді үздіксіз орындап, сапа тәуекелдерін лезде бағалау."),
        ("5. Pipeline дегеніміз не?", "Бастапқы кодты коммиттеуден бастап дайын өнімді серверге орналастыруға дейінгі автоматтандырылған қадамдар мен кезеңдер тізбегі."),
        ("6. Stage дегеніміз не?", "Конвейердің белгілі бір логикалық бөлігі (мысалы, Build, Test, Static Analysis, Deploy), оның ішінде бірнеше тапсырма (jobs/steps) орындалады."),
        ("7. GitHub Actions дегеніміз не?", "GitHub платформасына кіріктірілген, YAML workflow файлдары арқылы CI/CD процестерін автоматтандыруға арналған бұлттық жүйе."),
        ("8. GitLab CI дегеніміз не?", "GitLab жүйесінің құрамындағы .gitlab-ci.yml файлы және GitLab Runner агенттері арқылы жұмыс істейтін CI/CD құралы."),
        ("9. Workflow дегеніміз не?", "Белгілі бір оқиға (push, pull_request, кесте) бойынша іске қосылатын автоматтандырылған CI/CD процесінің конфигурацияланған сценарийі."),
        ("10. Build Stage не үшін қажет?", "Тәуелділіктерді орнату, бастапқы кодтың синтаксистік компиляциясын тексеру және орындалатын пакетті (жинақты) дайындау үшін."),
        ("11. Test Stage не үшін қажет?", "Бизнес-логиканың дұрыстығын Unit және Integration тестілер арқылы тексеріп, регрессиялық ақауларды жібермеу үшін."),
        ("12. Quality Gate дегеніміз не?", "Код келесі кезеңге (Deploy) өтуі үшін міндетті түрде орындалуы тиіс сандық сапа талаптарының жиынтығы (мысалы, Coverage >= 85%, 0 қате)."),
        ("13. Artifact дегеніміз не?", "Pipeline жұмысы барысында жасалып, кейін талдау немесе орналастыру үшін сақталатын файлдар (JUnit XML, coverage есебі, дайын билд пакеті)."),
        ("14. CI кезінде Unit Test неге орындалады?", "Олар өте жылдам орындалады және әрбір функция деңгейіндегі логикалық қатені коммит жасалған сәтте-ақ дәл көрсетеді."),
        ("15. Pipeline Failure дегеніміз не?", "Конвейер кезеңдерінің бірінде компиляция, тест, линтер немесе Quality Gate қатесі шығып, конвейердің тоқтатылуы."),
        ("16. Continuous Integration артықшылығы қандай?", "Жылдам кері байланыс (fast feedback), «интеграциялық тозақтың» болмауы, код сапасының тұрақтылығы және команданың жоғары өнімділігі."),
        ("17. Automated Testing CI/CD-ге қалай енгізіледі?", "Workflow файлына pytest/JUnit/Playwright командаларын жеке Test Stage ретінде қосу және сәтсіз код қайтқанда конвейерді тоқтату арқылы."),
        ("18. Static Analysis pipeline-да не үшін орындалады?", "Бағдарламаны іске қоспай-ақ кодтағы стильдік қателерді, әлеуетті багтарды, күрделілікті және қауіпсіздік осалдықтарын ерте табу үшін."),
        ("19. Test Coverage Quality Gate ретінде қолданылуы мүмкін бе?", "Иә, мысалы --cov-fail-under=85 шарты арқылы жаңа код тестілермен жеткілікті қамтылмаса, Quality Gate конвейерді бұғаттайды."),
        ("20. Continuous Testing пен дәстүрлі Testing айырмашылығы қандай?", "Дәстүрлі тестілеу әзірлеу соңында бөлек фаза ретінде қолмен/кеш жүргізілсе, Continuous Testing әрбір код өзгерісінде CI/CD ішінде үздіксіз әрі автоматты орындалады."),
    ]
    for q, a in qa_pairs:
        add_body_paragraph(doc, f" {a}", bold_prefix=q)

    out_in_dir = BASE_DIR / "№14 ЛАБ.docx"
    out_lab_root = LAB_FOLDER / "№14 ЛАБ.docx"
    out_named = LAB_FOLDER / "Өтебай-Мейржан-АЖ-47-Практикалық-жұмыс-14.docx"

    doc.save(str(out_in_dir))
    shutil.copy2(out_in_dir, out_lab_root)
    shutil.copy2(out_in_dir, out_named)
    return out_in_dir


if __name__ == "__main__":
    saved = build_document()
    print(f"Word report generated: {saved}")
