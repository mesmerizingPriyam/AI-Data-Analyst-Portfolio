
from io import BytesIO
from datetime import datetime
from html import escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart


def create_business_report(df, business_goal, ai_summary):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=20,
        spaceAfter=18
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1F4E79"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = styles["BodyText"]

    story = []

    # Title
    story.append(
        Paragraph("AI BUSINESS ANALYSIS REPORT", title_style)
    )

    story.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            body_style
        )
    )

    story.append(Spacer(1, 15))

    # Business objective
    story.append(
        Paragraph("Business Objective", section_style)
    )

    story.append(
        Paragraph(escape(str(business_goal)), body_style)
    )

    # Dataset overview
    story.append(
        Paragraph("Dataset Overview", section_style)
    )

    overview = [
        ["Metric", "Value"],
        ["Total Records", f"{len(df):,}"],
        ["Total Columns", f"{len(df.columns):,}"],
        ["Duplicate Rows", f"{df.duplicated().sum():,}"],
        ["Missing Cells", f"{df.isna().sum().sum():,}"],
        [
            "Missing Data Percentage",
            f"{(df.isna().sum().sum() / max(df.size, 1)) * 100:.2f}%"
        ]
    ]

    overview_table = Table(
        overview,
        colWidths=[220, 220]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke)
    ]))

    story.append(overview_table)

    # AI executive summary
    story.append(
        Paragraph("AI Executive Summary", section_style)
    )

    for paragraph in str(ai_summary).splitlines():
        if paragraph.strip():
            story.append(
                Paragraph(escape(paragraph.strip()), body_style)
            )
            story.append(Spacer(1, 5))

    # Statistical summary
    numeric_df = df.select_dtypes(include="number")

    if not numeric_df.empty:

        story.append(
            Paragraph("Statistical Summary", section_style)
        )

        summary = numeric_df.describe().round(2).T

        summary = summary.head(8)

        table_data = [
            ["Column"] + list(summary.columns)
        ]

        for column, row in summary.iterrows():
            table_data.append(
                [str(column)] + [
                    f"{value:,.2f}" for value in row.values
                ]
            )

        stats_table = Table(
            table_data,
            repeatRows=1
        )

        stats_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke)
        ]))

        story.append(stats_table)

    # Category performance chart
    categorical_columns = [
        col for col in df.select_dtypes(
            include=["object", "str"]
        ).columns
        if 1 < df[col].nunique(dropna=True) <= 20
    ]

    if categorical_columns and not numeric_df.empty:

        category_column = categorical_columns[0]
        metric_column = numeric_df.columns[0]

        grouped = (
            df.groupby(category_column)[metric_column]
            .sum()
            .sort_values(ascending=False)
            .head(8)
        )

        if not grouped.empty:

            story.append(
                Paragraph("Category Performance", section_style)
            )

            drawing = Drawing(450, 230)

            chart = VerticalBarChart()
            chart.x = 45
            chart.y = 40
            chart.height = 160
            chart.width = 370

            chart.data = [
                [float(value) for value in grouped.values]
            ]

            chart.categoryAxis.categoryNames = [
                str(value)[:15] for value in grouped.index
            ]

            chart.valueAxis.valueMin = 0
            chart.categoryAxis.labels.angle = 25
            chart.categoryAxis.labels.fontSize = 7
            chart.valueAxis.labels.fontSize = 7

            drawing.add(chart)
            story.append(drawing)

            story.append(
                Paragraph(
                    f"Metric: {escape(str(metric_column))} "
                    f"grouped by {escape(str(category_column))}.",
                    body_style
                )
            )

    # Footer
    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Report generated by AI Data Analyst. "
            "AI-generated interpretations should be reviewed "
            "before making business decisions.",
            styles["Italic"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()
