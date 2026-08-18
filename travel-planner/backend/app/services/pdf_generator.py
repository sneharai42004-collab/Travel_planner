import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

OUTPUT_DIR = "generated_pdfs"


def generate_itinerary_pdf(trip_plan: dict) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    req = trip_plan["request"]
    filename = f'itinerary_{req["origin"]}_{req["destination"]}_{req["start_date"]}.pdf'.replace(" ", "_")
    path = os.path.join(OUTPUT_DIR, filename)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleX", parent=styles["Title"], textColor=colors.HexColor("#1f3a5f"))
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], textColor=colors.HexColor("#1f3a5f"), spaceBefore=14)

    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    story = [
        Paragraph(f'Trip Itinerary: {req["origin"]} &rarr; {req["destination"]}', title_style),
        Paragraph(f'{req["start_date"]} to {req["end_date"]} &middot; {req["travelers"]} traveler(s)', styles["Normal"]),
        Spacer(1, 12),
    ]

    story.append(Paragraph("Budget Summary", h2))
    b = trip_plan["budget"]
    budget_table = Table(
        [
            ["Category", "Amount (USD)"],
            ["Flights", f'{b["flights"]:.2f}'],
            ["Hotel", f'{b["hotel"]:.2f}'],
            ["Food (est.)", f'{b["food_estimate"]:.2f}'],
            ["Activities (est.)", f'{b["activities_estimate"]:.2f}'],
            ["Buffer", f'{b["misc_buffer"]:.2f}'],
            ["Total Estimate", f'{b["total_estimate"]:.2f}'],
            ["Remaining Budget", f'{b["remaining"]:.2f}'],
        ]
    )
    budget_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(budget_table)

    story.append(Paragraph("Day-by-Day Itinerary", h2))
    for day in trip_plan["itinerary"]:
        story.append(Paragraph(f'Day {day["day_number"]} &mdash; {day["date"]}: {day["summary"]}', styles["Heading4"]))
        for act in day["activities"]:
            story.append(Paragraph(f"&bull; {act}", styles["Normal"]))
        story.append(Spacer(1, 6))

    story.append(Paragraph("Weather Forecast", h2))
    weather_rows = [["Date", "High", "Low", "Condition", "Rain %"]]
    for w in trip_plan["weather"]:
        weather_rows.append(
            [w["date"], f'{w["temp_high_c"]}C', f'{w["temp_low_c"]}C', w["condition"], f'{w["precipitation_chance"]}%']
        )
    weather_table = Table(weather_rows)
    weather_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(weather_table)

    doc.build(story)
    return path
