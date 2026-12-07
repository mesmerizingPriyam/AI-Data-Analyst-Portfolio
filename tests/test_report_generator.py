
from modules.report_generator import create_business_report


def test_pdf_report_generation(sample_df):

    pdf = create_business_report(
        df=sample_df,
        business_goal="Analyze retail sales performance.",
        ai_summary=(
            "Revenue shows an increasing pattern. "
            "The business should monitor regional performance."
        )
    )

    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 1000
