from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    PageBreak,
    ListFlowable,
    ListItem
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas
from datetime import datetime
import os

# -------------------------------------------------
# Japanese Unicode Font
# -------------------------------------------------
pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))

# -------------------------------------------------
# Canvas: Review Fields (PAGE 1 ONLY)
# -------------------------------------------------
class ReviewCanvas(canvas.Canvas):
    def add_review_fields(self):
        self.setFont("HeiseiMin-W3", 10)

        left = 3 * cm
        field_width = 12 * cm

        # 🔼 moved UP to avoid any overlap
        y = 11.2 * cm

        # -------------------------------
        # Section Title
        # -------------------------------
        self.setFont("HeiseiMin-W3", 12)
        self.drawString(left, y, "人による最終レビュー（監査用）")
        self.setFont("HeiseiMin-W3", 10)
        y -= 1 * cm

        # -------------------------------
        # Reviewer Name
        # -------------------------------
        self.drawString(left, y, "レビュー担当者名")
        self.acroForm.textfield(
            name="reviewer_name",
            x=left,
            y=y - 0.6 * cm,
            width=field_width,
            height=14,
            borderStyle="inset",
            forceBorder=True
        )

        # -------------------------------
        # Reviewer Comment
        # -------------------------------
        y -= 1.8 * cm
        self.drawString(left, y, "レビューコメント（保存後は編集不可）")
        self.acroForm.textfield(
            name="reviewer_comment",
            x=left,
            y=y - 2.8 * cm,
            width=field_width,
            height=60,
            borderStyle="inset",
            forceBorder=True,
            fieldFlags=4096  # multiline
        )

        # -------------------------------
        # Final Decision (Radio)
        # -------------------------------
        y -= 3.8 * cm
        self.drawString(left, y, "最終判定（いずれか1つ）")

        options = [
            ("GOOD", "良い"),
            ("NOT_GOOD", "良くない"),
            ("NOT_RELEVANT", "該当なし")
        ]

        radio_y = y - 0.8 * cm
        for value, label in options:
            self.acroForm.radio(
                name="final_decision",
                value=value,
                x=left,
                y=radio_y,
                buttonStyle="circle",
                selected=False
            )
            self.drawString(left + 18, radio_y + 2, label)
            radio_y -= 0.7 * cm

        # -------------------------------
        # Compliance Note
        # -------------------------------
        self.setFont("HeiseiMin-W3", 8)
        self.drawString(
            left,
            2.2 * cm,
            "※ 入力後はPDFを保存し、署名またはフラット化してください（監査要件）"
        )


# -------------------------------------------------
# PDF EXPORT
# -------------------------------------------------
def export_pdf(report, output_path):
    styles = getSampleStyleSheet()
    for s in styles.byName.values():
        s.fontName = "HeiseiMin-W3"

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    content = []

    # =================================================
    # PAGE 1 — POSTER + REVIEW
    # =================================================
    content.append(Paragraph("パチンコ広告コンプライアンス審査レポート", styles["Title"]))
    content.append(Spacer(1, 10))

    if os.path.exists(report["filename"]):
        content.append(Image(report["filename"], width=16 * cm, height=9.5 * cm))
        content.append(Spacer(1, 8))

    content.append(Paragraph(f"<b>対象ファイル:</b> {report['filename']}", styles["Normal"]))
    content.append(Paragraph(f"<b>自動判定結果:</b> {report['classification']}", styles["Normal"]))
    content.append(Paragraph(f"<b>リスクスコア:</b> {report['score']} / 100", styles["Normal"]))
    content.append(
        Paragraph(
            f"<b>生成日時:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["Normal"]
        )
    )

    content.append(PageBreak())

    # =================================================
    # ENGLISH REPORT
    # =================================================
    en = report["analysis_en"]
    content.append(Paragraph("English Compliance Analysis", styles["Heading1"]))
    content.append(Spacer(1, 8))
    content.append(Paragraph(en["summary"], styles["Normal"]))
    content.append(Spacer(1, 8))

    content.append(ListFlowable([
        ListItem(
            Paragraph(f"{r['rule_id']} ({r['status']}): {r['explanation']}", styles["Normal"])
        )
        for r in en["rule_results"]
    ], bulletType="bullet"))

    content.append(PageBreak())

    # =================================================
    # JAPANESE REPORT
    # =================================================
    ja = report["analysis_ja"]

    content.append(Paragraph("日本語コンプライアンスレポート", styles["Heading1"]))
    content.append(Spacer(1, 8))
    content.append(Paragraph("概要", styles["Heading2"]))
    content.append(Paragraph(ja["summary"], styles["Normal"]))
    content.append(Spacer(1, 8))

    content.append(Paragraph("解析結果", styles["Heading2"]))
    content.append(Paragraph(ja["details"].replace("\n", "<br/>"), styles["Normal"]))
    content.append(Spacer(1, 8))

    content.append(Paragraph("ルール判定結果", styles["Heading2"]))
    content.append(ListFlowable([
        ListItem(
            Paragraph(f"{r['rule_id']}（{r['status']}）: {r['explanation']}", styles["Normal"])
        )
        for r in ja["rule_results"]
    ], bulletType="bullet"))

    content.append(Spacer(1, 8))
    content.append(Paragraph("最終評価", styles["Heading2"]))
    content.append(Paragraph(ja["final_comment"], styles["Normal"]))

    # =================================================
    # BUILD
    # =================================================
    doc.build(
        content,
        canvasmaker=ReviewCanvas,
        onFirstPage=lambda c, d: c.add_review_fields()
    )
