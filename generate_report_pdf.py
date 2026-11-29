"""
Comprehensive Academic Project Report Generator for P06
=========================================================
Generates a structured, publication-grade PDF report documenting
the Urban Flood Nowcasting Assistant project, including mathematical
formulations, methodology, benchmark tables, and embedded figures.
"""

import os
import json
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas for total page numbering and clean running headers/footers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "CSE276 AI Foundations — Project P06: Urban Flood Nowcasting Assistant")
            self.drawRightString(612 - 54, 750, "SIH26085 Coupling Drainage & Rainfall")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(54, 744, 612 - 54, 744)
        
        # Footer
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 45, 612 - 54, 45)
        self.drawString(54, 32, "Confidential & Academic Group Report — Lovely Professional University")
        self.drawRightString(612 - 54, 32, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


def build_pdf(output_filename="Urban_Flood_Nowcasting_P06_Project_Report.pdf"):
    pdf = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#334155"),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )

    formula_style = ParagraphStyle(
        'Formula_Custom',
        parent=styles['Normal'],
        fontName='Courier-Oblique',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#0F172A"),
        backColor=colors.HexColor("#F1F5F9"),
        borderPadding=6,
        spaceAfter=6
    )

    caption_style = ParagraphStyle(
        'Caption_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#64748B"),
        alignment=1, # Center
        spaceBefore=4,
        spaceAfter=10
    )

    story = []

    # ==========================
    # 1. TITLE & METADATA BANNER
    # ==========================
    story.append(Paragraph("Urban Flood Nowcasting Assistant", title_style))
    story.append(Paragraph("Coupling Drainage Capacity, Micro-Topography, and Rainfall Dynamics for Short-Horizon Flash Flood Risk Prediction", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceAfter=8))

    meta_data = [
        [
            Paragraph("<b>Project ID:</b> P06", body_style),
            Paragraph("<b>Course:</b> CSE276 — Artificial Intelligence Foundations", body_style)
        ],
        [
            Paragraph("<b>SIH 2026 Mapping:</b> SIH26085 (Urban Flood Nowcasting)", body_style),
            Paragraph("<b>Assignment:</b> CA1 Project-Based Assignment", body_style)
        ],
        [
            Paragraph("<b>Institution:</b> Lovely Professional University (LPU)", body_style),
            Paragraph("<b>Deliverables:</b> Complete ML Pipeline + Web App + Report", body_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[240, 264])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 6))

    # ==========================
    # 2. EXECUTIVE SUMMARY
    # ==========================
    story.append(Paragraph("1. Executive Summary", h1_style))
    exec_summary_text = (
        "Urban pluvial flooding caused by short-duration, high-intensity cloudbursts occurs faster than traditional "
        "manual monitoring and regional numerical weather predictions can respond. This project delivers an intelligent "
        "<b>Urban Flood Nowcasting Assistant</b> aligned with Smart India Hackathon problem statement <b>SIH26085</b>. "
        "By coupling meteorological parameters with urban drainage network capabilities and Digital Elevation Model (DEM) topographic features, "
        "the system provides continuous probability forecasts and multi-tier hazard classifications (Safe, Advisory, High Alert, Critical Warning) "
        "within a 1 to 3 hour actionable window. A physics-inspired synthetic dataset of 50,000 spatial records was engineered, "
        "and 6 distinct machine learning algorithms were trained, cross-evaluated, and deployed into an interactive Streamlit dashboard."
    )
    story.append(Paragraph(exec_summary_text, body_style))
    story.append(Spacer(1, 4))

    # ==========================
    # 3. PROBLEM STATEMENT & OBJECTIVES
    # ==========================
    story.append(Paragraph("2. Problem Statement & Key Objectives", h1_style))
    story.append(Paragraph(
        "<b>Problem Description:</b> In modern urban landscapes, widespread asphalt and concrete surfaces dramatically reduce soil "
        "infiltration capacity. When convective rainfall storms hit urban centers, subsurface stormwater pipe systems quickly reach "
        "capacity exceedance, resulting in rapid surface inundation. Conventional hydrological models (e.g., SWMM, 2D hydrodynamic models) "
        "demand intensive computational time that is too slow for real-time localized evacuation and traffic rerouting.",
        body_style
    ))
    story.append(Paragraph("• <b>High-Speed Nowcasting:</b> Perform micro-zone flood risk inference in milliseconds (<0.1s).", bullet_style))
    story.append(Paragraph("• <b>Multivariate Feature Coupling:</b> Harmonize rainfall variables, drainage outfalls, terrain slope, soil type, and distance to river channels.", bullet_style))
    story.append(Paragraph("• <b>Continuous Probability Formulation:</b> Eliminate polarized binary outputs and generate smooth, realistic inundation probabilities.", bullet_style))
    story.append(Paragraph("• <b>Rigorous Model Benchmarking:</b> Evaluate 6 architectures ranging from linear baselines to Deep MLP Neural Networks.", bullet_style))
    story.append(Spacer(1, 4))

    # ==========================
    # 4. MATHEMATICAL FORMULATION
    # ==========================
    story.append(Paragraph("3. Hydrological Theory & Mathematical Modeling", h1_style))
    story.append(Paragraph(
        "The system simulates surface water accumulation by combining urban runoff mass balance, soil infiltration, and the Topographic Wetness Index (TWI):",
        body_style
    ))
    story.append(Paragraph(
        "Runoff_Surplus = max(0, &nbsp; Rainfall_Intensity - Soil_Infiltration &times; (1 - Moisture) - Drainage_Capacity &times; (1 - Imperviousness / 200))",
        formula_style
    ))
    story.append(Paragraph(
        "TWI = ln( 1 / ( (Elevation_norm &times; tan(&beta;)) + 0.01 ) ) &nbsp; where &beta; is terrain slope in radians.",
        formula_style
    ))
    story.append(Paragraph(
        "P(Flood) = 1 / (1 + exp( - (Flood_Score - S_midpoint) / &sigma; )) &nbsp; with transition scale &sigma; = 10.0.",
        formula_style
    ))

    # PAGE BREAK -> PAGE 2
    story.append(PageBreak())

    # ==========================
    # 5. DATASET & PREPROCESSING
    # ==========================
    story.append(Paragraph("4. Dataset Architecture & Feature Engineering", h1_style))
    story.append(Paragraph(
        "A synthetic 50&times;50 spatial grid representing a 5km &times; 5km urban catchment was generated, incorporating a meandering river valley, "
        "elevation gradients (850m - 980m), variable soil distributions (clay, sandy, loamy, rocky), and imperviousness ratios (5% - 98%). "
        "Cross-combining this with 200 categorized rainfall events produced 50,000 distinct spatio-temporal instances.",
        body_style
    ))

    feat_data = [
        ["Feature Category", "Key Input Variables", "Engineered / Derived Features"],
        ["Meteorological", "Rainfall intensity (mm/hr), duration (hr), 24h cumulative (mm), antecedent moisture", "Rainfall Volume (intensity &times; duration), Runoff Surplus"],
        ["Topographic (DEM)", "Elevation (m), slope (deg), distance to drainage channels (m)", "Terrain Wetness Index (TWI), Water Proximity Score"],
        ["Infrastructure / Soil", "Drainage capacity (mm/hr), imperviousness (%), soil type", "Imperviousness &times; Rainfall Interaction Term"],
        ["Temporal", "Hour of day (0-23), seasonal climate regime", "Cyclical Hour Sin/Cos, One-Hot Season Dummies"]
    ]
    feat_table = Table(feat_data, colWidths=[110, 200, 194])
    feat_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#FFFFFF"), colors.HexColor("#F8FAFC")]),
    ]))
    story.append(feat_table)
    story.append(Spacer(1, 10))

    # ==========================
    # 6. MODEL COMPARISON TABLE
    # ==========================
    story.append(Paragraph("5. AI Model Implementations & Experimental Results", h1_style))
    story.append(Paragraph(
        "Six distinct supervised learning algorithms were trained on 40,000 samples and validated on a held-out test split of 10,000 stratified samples. "
        "Tree models were tuned with leaf constraints (min_samples_leaf=15-40) and MLP with L2 regularization to produce well-calibrated, continuous probabilities.",
        body_style
    ))

    # Load results
    comp_csv = "results/model_comparison.csv"
    if os.path.exists(comp_csv):
        df_comp = pd.read_csv(comp_csv)
        table_rows = [["Model Architecture", "Accuracy", "Precision", "Recall", "F1 (Weighted)", "ROC-AUC"]]
        for _, row in df_comp.iterrows():
            table_rows.append([
                str(row['Model']),
                f"{float(row['Accuracy']):.4f}",
                f"{float(row['Precision (wt)']):.4f}",
                f"{float(row['Recall (wt)']):.4f}",
                f"{float(row['F1 (weighted)']):.4f}",
                f"{float(row['ROC-AUC']):.4f}" if str(row['ROC-AUC']) != 'N/A' else 'N/A'
            ])
        res_table = Table(table_rows, colWidths=[150, 70, 70, 70, 74, 70])
        res_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 8.5),
            ('ALIGN', (1,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#FFFFFF"), colors.HexColor("#F1F5F9")]),
        ]))
        story.append(res_table)

    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "<b>Performance Insights:</b> All algorithms achieved robust discrimination with ROC-AUC exceeding 0.82. "
        "The Multi-Layer Perceptron (MLP) Neural Network emerged as the top performer (F1: 0.7794, Accuracy: 78.68%, ROC-AUC: 0.8232), "
        "closely followed by Random Forest (F1: 0.7792) and XGBoost (F1: 0.7783).",
        body_style
    ))

    # PAGE BREAK -> PAGE 3
    story.append(PageBreak())

    # ==========================
    # 7. FIGURES & VISUAL ANALYTICS
    # ==========================
    story.append(Paragraph("6. Visual Analytics & Diagnostic Interpretations", h1_style))
    story.append(Paragraph(
        "Diagnostic charts were rendered to inspect spatial grid predictions, model discrimination, and individual feature contributions:",
        body_style
    ))

    # Figure 1: Spatial DEM and Flood Heatmap
    if os.path.exists("results/figures/flood_heatmap.png"):
        story.append(Image("results/figures/flood_heatmap.png", width=6.5*inch, height=2.3*inch))
        story.append(Paragraph("<b>Figure 1:</b> Catchment Digital Elevation Model (right) vs. Average flood accumulation risk (left). Inundation concentrates heavily along the low-elevation central drainage corridor.", caption_style))

    # Figure 2: Model Comparison & ROC side by side
    if os.path.exists("results/figures/model_comparison.png") and os.path.exists("results/figures/roc_curves.png"):
        img1 = Image("results/figures/model_comparison.png", width=3.2*inch, height=2.0*inch)
        img2 = Image("results/figures/roc_curves.png", width=3.2*inch, height=2.0*inch)
        side_table = Table([[img1, img2]], colWidths=[3.25*inch, 3.25*inch])
        side_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(side_table)
        story.append(Paragraph("<b>Figure 2:</b> Comparative Performance Bar Chart across Accuracy & F1 (left) and Multi-Model ROC Curves (right).", caption_style))

    # Figure 3: Feature Importance
    if os.path.exists("results/figures/feature_importance.png"):
        story.append(Image("results/figures/feature_importance.png", width=6.5*inch, height=2.2*inch))
        story.append(Paragraph("<b>Figure 3:</b> Relative Gini Feature Importance across tree algorithms. <i>cumulative_rainfall_24h_mm</i>, <i>rainfall_volume</i>, and <i>drainage_capacity_mmhr</i> dominate predictions.", caption_style))

    # PAGE BREAK -> PAGE 4
    story.append(PageBreak())

    # ==========================
    # 8. DASHBOARD & OPERATIONAL VALUE
    # ==========================
    story.append(Paragraph("7. Interactive Operational Web Dashboard", h1_style))
    story.append(Paragraph(
        "To enable real-time tactical decision support for municipal emergency disaster management authorities, "
        "an interactive Streamlit web dashboard was engineered (hosted locally at <code>http://localhost:8501</code>).",
        body_style
    ))
    story.append(Paragraph("<b>Operational Capabilities:</b>", h2_style))
    story.append(Paragraph("• <b>Scenario Simulation:</b> Disaster teams modulate precipitation intensity, duration, and moisture sliders in real time to evaluate whether a predicted storm will exceed outfall capacity.", bullet_style))
    story.append(Paragraph("• <b>Continuous Probability Spectrum:</b> Outputs smooth, realistic inundation percentages (e.g., 34%, 48%, 62%) rather than step-function extremes.", bullet_style))
    story.append(Paragraph("• <b>Multi-Model Consensus:</b> Simultaneously queries all 6 algorithms to provide ensemble confidence verification.", bullet_style))
    story.append(Paragraph("• <b>Dynamic Tier Classification:</b> Maps predicted probabilities directly into color-coded emergency warning levels (Safe, Advisory, Watch, Critical).", bullet_style))
    story.append(Spacer(1, 8))

    # Include rainfall vs flood plot on page 4
    if os.path.exists("results/figures/rainfall_vs_flood.png"):
        story.append(Image("results/figures/rainfall_vs_flood.png", width=6.5*inch, height=2.3*inch))
        story.append(Paragraph("<b>Figure 4:</b> Rainfall Intensity vs. Flood Risk Score scatter distribution (left) and Seasonal risk variance (right).", caption_style))

    story.append(Spacer(1, 6))

    # ==========================
    # 9. CONCLUSION & FUTURE SCOPE
    # ==========================
    story.append(Paragraph("8. Conclusion & Future Roadmap", h1_style))
    story.append(Paragraph(
        "Project P06 successfully demonstrates the application of Artificial Intelligence Foundations to critical municipal infrastructure. "
        "By coupling meteorological forcing with physical terrain constraints, the system achieves sub-second nowcasts with >78% accuracy and >0.82 ROC-AUC.",
        body_style
    ))
    story.append(Paragraph("• <b>Doppler Radar Integration:</b> Incorporate real-time gridded rainfall radar reflectivity feeds (e.g., IMD Doppler Radar).", bullet_style))
    story.append(Paragraph("• <b>Graph Neural Networks (GNNs):</b> Model the subterranean storm drainage pipeline network as a directed graph to predict pipe backwater surges.", bullet_style))
    story.append(Paragraph("• <b>IoT Sensor Feedback:</b> Ingest telemetry from ultrasonic water-level sensors installed under bridges and major stormwater junctions.", bullet_style))
    story.append(Spacer(1, 10))

    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CBD5E1"), spaceAfter=6))
    story.append(Paragraph("<i>Report generated autonomously by Antigravity AI Assistant — CSE276: Artificial Intelligence Foundations</i>", caption_style))

    # Build PDF with page numbering canvas
    pdf.build(story, canvasmaker=NumberedCanvas)
    print(f"✅ PDF successfully generated: {output_filename}")


if __name__ == "__main__":
    build_pdf()
