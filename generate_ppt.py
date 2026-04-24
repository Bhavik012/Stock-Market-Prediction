"""
generate_ppt.py
===============
Generates a professional PowerPoint presentation for the
StockZen AI Stock Prediction project.

Slides:
  1. Title
  2. Process Model (Agile)
  3. Mathematical Model (XGBoost)
  4. Architectural Model (3-Tier)
  5. Component Diagram
  6. Deployment Diagram
  7. NP-Completeness

Usage:
  python generate_ppt.py
"""

import math
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ─── Colour Palette (WHITE THEME) ───────────────────────────────────────────
BG_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)   # slide background
TITLE_COLOR = RGBColor(0x1A, 0x1A, 0x2E)   # deep navy for titles
SUBTITLE_CLR= RGBColor(0x55, 0x55, 0x77)   # muted grey-purple subtitles
TEXT_DARK   = RGBColor(0x2D, 0x2D, 0x3F)   # body text
TEXT_MEDIUM = RGBColor(0x55, 0x55, 0x66)   # secondary text

ACCENT_BLUE = RGBColor(0x2E, 0x86, 0xDE)   # primary blue
ACCENT_TEAL = RGBColor(0x00, 0xB4, 0x9B)   # teal
GREEN       = RGBColor(0x27, 0xAE, 0x60)   # green
ORANGE      = RGBColor(0xE6, 0x7E, 0x22)   # orange
RED         = RGBColor(0xE7, 0x4C, 0x3C)   # red
PURPLE      = RGBColor(0x8E, 0x44, 0xAD)   # purple
ACCENT_GOLD = RGBColor(0xD4, 0x9B, 0x0A)   # gold accent

BOX_FILL    = RGBColor(0xF5, 0xF7, 0xFA)   # light grey box fill
BOX_BORDER  = RGBColor(0xDD, 0xDD, 0xE8)   # soft border
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)

# Soft fills for diagram boxes (pastel versions)
FILL_BLUE   = RGBColor(0xE8, 0xF4, 0xFD)
FILL_TEAL   = RGBColor(0xE0, 0xF7, 0xF3)
FILL_GREEN  = RGBColor(0xE8, 0xF8, 0xEF)
FILL_ORANGE = RGBColor(0xFD, 0xF2, 0xE9)
FILL_RED    = RGBColor(0xFD, 0xED, 0xED)
FILL_PURPLE = RGBColor(0xF4, 0xEC, 0xF7)
FILL_GOLD   = RGBColor(0xFE, 0xF9, 0xE7)

SLIDE_W = Inches(13.333)   # 16:9
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H


# ─── Helpers ─────────────────────────────────────────────────────────────────
def _set_bg(slide, color=BG_WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_title(slide, text, left=Inches(0.6), top=Inches(0.35),
               width=Inches(12), height=Inches(0.8),
               font_size=Pt(36), color=TITLE_COLOR, bold=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.bold = bold
    p.font.color.rgb = color
    return txBox


def _add_subtitle(slide, text, left=Inches(0.6), top=Inches(1.15),
                  width=Inches(12), height=Inches(0.45),
                  font_size=Pt(18), color=SUBTITLE_CLR):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.color.rgb = color
    return txBox


def _add_textbox(slide, text_lines, left, top, width, height,
                 font_size=Pt(14), color=TEXT_DARK, line_space=Pt(22),
                 bold_first=False, bullet=False):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = font_size
        p.font.color.rgb = color
        p.space_after = Pt(4)
        if line_space:
            p.line_spacing = line_space
        if bold_first and i == 0:
            p.font.bold = True
            p.font.color.rgb = TITLE_COLOR
    return txBox


def _add_box(slide, left, top, width, height, text, fill=BOX_FILL,
             border=BOX_BORDER, font_size=Pt(12), font_color=TEXT_DARK,
             bold=False, align=PP_ALIGN.CENTER):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = border
    shape.line.width = Pt(1.5)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].alignment = align
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = font_size
    p.font.color.rgb = font_color
    p.font.bold = bold
    return shape


def _add_arrow(slide, x1, y1, x2, y2, color=ACCENT_BLUE, width=Pt(2)):
    connector = slide.shapes.add_connector(
        1, x1, y1, x2, y2)  # type 1 = straight
    connector.line.color.rgb = color
    connector.line.width = width
    return connector


def _add_multiline_box(slide, left, top, width, height, lines,
                       fill=BOX_FILL, border=BOX_BORDER, title_color=TITLE_COLOR,
                       body_color=TEXT_DARK, title_size=Pt(13), body_size=Pt(11)):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = border
    shape.line.width = Pt(1.5)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        if i == 0:
            p.font.size = title_size
            p.font.bold = True
            p.font.color.rgb = title_color
            p.alignment = PP_ALIGN.CENTER
        else:
            p.font.size = body_size
            p.font.color.rgb = body_color
            p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(2)
    return shape


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 1 – TITLE
# ═════════════════════════════════════════════════════════════════════════════
def slide_title():
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    _set_bg(slide)

    # Accent bar at top
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    # Big title
    _add_title(slide, "StockZen", left=Inches(1), top=Inches(2.2),
               width=Inches(11), font_size=Pt(60), color=TITLE_COLOR)

    _add_subtitle(slide, "AI-Powered Stock Price Prediction Platform",
                  left=Inches(1), top=Inches(3.3), width=Inches(11),
                  font_size=Pt(28), color=ACCENT_BLUE)

    # Decorative line
    line = slide.shapes.add_connector(1, Inches(1), Inches(4.1),
                                       Inches(12.3), Inches(4.1))
    line.line.color.rgb = RGBColor(0xDD, 0xDD, 0xEE)
    line.line.width = Pt(1.5)

    _add_textbox(slide, [
        "Software Engineering Models & Diagrams",
        "",
        "React · Node.js · Python Flask · XGBoost · MongoDB",
        "Indian BSE/NSE Stock Market Analysis"
    ], left=Inches(1), top=Inches(4.4), width=Inches(11), height=Inches(2.5),
       font_size=Pt(18), color=TEXT_MEDIUM, line_space=Pt(30))


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 2 – PROCESS MODEL (FIXED CIRCULAR DIAGRAM)
# ═════════════════════════════════════════════════════════════════════════════
def slide_process_model():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    # Accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    _add_title(slide, "Process Model — Agile Iterative Development")
    _add_subtitle(slide, "Continuous cycles of planning, building, testing, and feedback")

    # ── Process diagram: 6 phases in a proper circular layout ──
    # Center of the circle (shifted right to leave room for text on left)
    CX = 8.2   # center X in inches
    CY = 4.2   # center Y in inches
    R  = 2.0   # radius in inches

    BW = Inches(2.0)   # box width
    BH = Inches(0.85)  # box height

    phases = [
        ("Requirements\nGathering",     ACCENT_BLUE, FILL_BLUE),
        ("System\nDesign",              ACCENT_TEAL, FILL_TEAL),
        ("Implementation\n& Coding",    GREEN,       FILL_GREEN),
        ("Testing &\nValidation",       ORANGE,      FILL_ORANGE),
        ("Deployment",                  RED,         FILL_RED),
        ("Feedback &\nIteration",       PURPLE,      FILL_PURPLE),
    ]

    n = len(phases)
    # Place boxes at equal angles, starting from top (−90°)
    box_centers = []
    for i in range(n):
        angle = -math.pi / 2 + (2 * math.pi * i / n)
        cx = CX + R * math.cos(angle)
        cy = CY + R * math.sin(angle)
        box_centers.append((cx, cy))

    # Draw boxes
    for i, (txt, border_color, fill_color) in enumerate(phases):
        cx, cy = box_centers[i]
        left = Inches(cx) - BW // 2
        top  = Inches(cy) - BH // 2
        _add_box(slide, left, top, BW, BH, txt,
                 fill=fill_color, border=border_color,
                 font_size=Pt(11), font_color=TEXT_DARK, bold=True)

    # Draw curved arrows (as straight connectors between box edges)
    for i in range(n):
        cx1, cy1 = box_centers[i]
        cx2, cy2 = box_centers[(i + 1) % n]

        # Calculate direction from box1 center to box2 center
        dx = cx2 - cx1
        dy = cy2 - cy1
        dist = math.sqrt(dx * dx + dy * dy)
        if dist == 0:
            continue
        ux, uy = dx / dist, dy / dist  # unit vector

        # Start from edge of box1, end at edge of box2
        half_w = 1.0  # half box width in inches
        half_h = 0.425   # half box height in inches

        # Use a simpler approach: offset from center along direction
        x1 = cx1 + ux * 1.1
        y1 = cy1 + uy * 0.55
        x2 = cx2 - ux * 1.1
        y2 = cy2 - uy * 0.55

        _, border_color, _ = phases[i]
        _add_arrow(slide, Inches(x1), Inches(y1),
                   Inches(x2), Inches(y2),
                   color=border_color, width=Pt(2))

    # "Agile Cycle" label in center
    _add_box(slide, Inches(CX) - Inches(0.8), Inches(CY) - Inches(0.35),
             Inches(1.6), Inches(0.7), "Agile\nCycle",
             fill=WHITE, border=ACCENT_BLUE,
             font_size=Pt(14), font_color=ACCENT_BLUE, bold=True)

    # Left-side description box
    _add_multiline_box(slide, Inches(0.4), Inches(1.8), Inches(4.0), Inches(5.2), [
        "Key Practices",
        "",
        "▸ Sprint-based iterations (2-week sprints)",
        "▸ Continuous integration & testing",
        "▸ Incremental feature delivery",
        "▸ Feedback-driven improvements",
        "▸ Parallel ML model training & backend dev",
        "▸ Live data pipelines refreshed daily",
        "",
        "Sprint cycle flows clockwise through",
        "all six phases, then repeats. Each",
        "iteration improves upon the last.",
    ], fill=BOX_FILL, border=BOX_BORDER, title_color=TITLE_COLOR,
       body_color=TEXT_DARK, body_size=Pt(12))


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 3 – MATHEMATICAL MODEL
# ═════════════════════════════════════════════════════════════════════════════
def slide_mathematical_model():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    _add_title(slide, "Mathematical Model — XGBoost Regression")
    _add_subtitle(slide, "Per-company gradient-boosted tree models trained on 10 years of BSE data")

    # Feature set box
    _add_multiline_box(slide, Inches(0.4), Inches(1.8), Inches(4.2), Inches(3.2), [
        "24-Feature Vector",
        "• Close, High, Low, Open, Volume",
        "• Sector Index Close, Nifty-50 Close",
        "• News Sentiment Score (live)",
        "• RSI (14-day), EMA (12-day), MACD",
        "• Lag₁ … Lag₁₀ (10-day price memory)",
        "• Day-of-Week, Month",
    ], fill=FILL_BLUE, border=ACCENT_BLUE, title_color=ACCENT_BLUE)

    # Formulas box
    _add_multiline_box(slide, Inches(4.9), Inches(1.8), Inches(4.2), Inches(3.2), [
        "Key Formulas",
        "RSI = 100 − 100 / (1 + RS)",
        "   RS = Avg Gain / Avg Loss (14-day)",
        "EMA = α·Pₜ + (1−α)·EMAₜ₋₁",
        "   α = 2 / (span + 1)",
        "MACD = EMA₁₂ − EMA₂₆",
        "Target = Closeₜ₊₁  (next-day price)",
    ], fill=FILL_TEAL, border=ACCENT_TEAL, title_color=ACCENT_TEAL)

    # XGBoost box
    _add_multiline_box(slide, Inches(9.4), Inches(1.8), Inches(3.6), Inches(3.2), [
        "XGBoost Objective",
        "ŷ = Σ fₖ(x)  (K trees)",
        "Loss = Σ l(yᵢ, ŷᵢ) + Σ Ω(fₖ)",
        "Ω(f) = γT + ½λ‖w‖²",
        "",
        "Greedy split finding",
        "Early stopping on val set",
    ], fill=FILL_ORANGE, border=ORANGE, title_color=ORANGE)

    # Training pipeline
    _add_multiline_box(slide, Inches(0.4), Inches(5.3), Inches(6.0), Inches(1.8), [
        "Training Pipeline",
        "• 11 companies × individual XGBoost model + StandardScaler",
        "• 80/20 time-series split (no shuffle — chronological)",
        "• Hyperparams: 500 estimators, lr=0.05, max_depth=6",
        "• Special tuning for BHARTIARTL: 1000 est, lr=0.015, depth=8",
    ], fill=FILL_PURPLE, border=PURPLE, title_color=PURPLE)

    # Evaluation metrics
    _add_multiline_box(slide, Inches(6.7), Inches(5.3), Inches(6.0), Inches(1.8), [
        "Evaluation Metrics",
        "• MAE  (Mean Absolute Error) — avg ₹ deviation",
        "• RMSE (Root Mean Squared Error) — penalises large errors",
        "• R² Score — explained variance (target > 0.90)",
        "• Direction Accuracy — % days up/down predicted correctly",
    ], fill=FILL_GREEN, border=GREEN, title_color=GREEN)


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 4 – ARCHITECTURAL MODEL
# ═════════════════════════════════════════════════════════════════════════════
def slide_architectural_model():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    _add_title(slide, "Architectural Model — 3-Tier Architecture")
    _add_subtitle(slide, "Presentation  ▸  Application  ▸  Data")

    # ── Tier 1: Presentation ──
    _add_box(slide, Inches(0.4), Inches(1.9), Inches(3.8), Inches(0.6),
             "PRESENTATION TIER", fill=FILL_BLUE,
             border=ACCENT_BLUE, font_size=Pt(14), font_color=ACCENT_BLUE, bold=True)

    _add_textbox(slide, [
        "React.js SPA (port 3000)",
        "Dashboard — live stock cards",
        "CompanyPage — charts, news, stats",
        "PredictionPage — AI prediction UI",
        "Auth (Login / Register / Google OAuth)",
        "Payment & Subscription pages",
    ], left=Inches(0.5), top=Inches(2.6), width=Inches(3.6), height=Inches(3.0),
       font_size=Pt(12), color=TEXT_DARK, line_space=Pt(22))

    # ── Tier 2: Application ──
    _add_box(slide, Inches(4.6), Inches(1.9), Inches(4.2), Inches(0.6),
             "APPLICATION TIER", fill=FILL_TEAL,
             border=ACCENT_TEAL, font_size=Pt(14), font_color=ACCENT_TEAL, bold=True)

    _add_textbox(slide, [
        "Node.js / Express (port 5000)",
        "  REST API: /stocks, /predictions,",
        "  /news, /auth, /payments, /subscription",
        "  Auth middleware (JWT + Google OAuth)",
        "",
        "Python Flask API (port 5001)",
        "  /predict/<symbol> — ML inference",
        "  /quote/<symbol> — live price",
    ], left=Inches(4.7), top=Inches(2.6), width=Inches(4.0), height=Inches(3.0),
       font_size=Pt(12), color=TEXT_DARK, line_space=Pt(22))

    # ── Tier 3: Data ──
    _add_box(slide, Inches(9.2), Inches(1.9), Inches(3.8), Inches(0.6),
             "DATA TIER", fill=FILL_ORANGE,
             border=ORANGE, font_size=Pt(14), font_color=ORANGE, bold=True)

    _add_textbox(slide, [
        "MongoDB Atlas (cloud)",
        "  Users, Subscriptions, Payments",
        "",
        "Yahoo Finance API",
        "  Live OHLCV + historical data",
        "",
        "Tradient API — news sentiment",
        "Finnhub API — fallback quotes",
    ], left=Inches(9.3), top=Inches(2.6), width=Inches(3.6), height=Inches(3.0),
       font_size=Pt(12), color=TEXT_DARK, line_space=Pt(22))

    # Arrows between tiers
    _add_arrow(slide, Inches(4.2), Inches(2.2), Inches(4.6), Inches(2.2),
               color=ACCENT_BLUE, width=Pt(2.5))
    _add_arrow(slide, Inches(8.8), Inches(2.2), Inches(9.2), Inches(2.2),
               color=ACCENT_TEAL, width=Pt(2.5))

    # Data flow description
    _add_multiline_box(slide, Inches(0.4), Inches(5.8), Inches(12.5), Inches(1.3), [
        "Data Flow",
        "Browser → REST API (JWT auth) → Node routes → Python ML API → Yahoo Finance / DB → Response → React UI update",
        "In-memory cache (60s TTL) + in-flight dedup prevents duplicate external API calls. Unified cache ensures consistent prices across all views.",
    ], fill=FILL_GOLD, border=ACCENT_GOLD, title_color=ACCENT_GOLD, body_size=Pt(12))


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 5 – COMPONENT DIAGRAM
# ═════════════════════════════════════════════════════════════════════════════
def slide_component_diagram():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    _add_title(slide, "Component Diagram")
    _add_subtitle(slide, "Major software components and their dependencies")

    # ── Frontend Components ──
    _add_multiline_box(slide, Inches(0.3), Inches(1.8), Inches(3.2), Inches(2.8), [
        "«Frontend» React SPA",
        "• Dashboard.js",
        "• CompanyPage.js",
        "• PredictionPage.js",
        "• Login / Register",
        "• PaymentPage.js",
        "• SubscriptionPage.js",
        "Services: api.js, stockData.js",
    ], fill=FILL_BLUE, border=ACCENT_BLUE, title_color=ACCENT_BLUE)

    # ── Backend Routes ──
    _add_multiline_box(slide, Inches(3.8), Inches(1.8), Inches(3.0), Inches(2.8), [
        "«Backend» Express Routes",
        "• /api/stocks",
        "• /api/predictions",
        "• /api/news",
        "• /api/auth",
        "• /api/payments",
        "• /api/subscription",
        "Middleware: auth.js (JWT)",
    ], fill=FILL_TEAL, border=ACCENT_TEAL, title_color=ACCENT_TEAL)

    # ── Backend Services ──
    _add_multiline_box(slide, Inches(7.1), Inches(1.8), Inches(2.8), Inches(2.8), [
        "«Services»",
        "• stockDataService.js",
        "• finnhubService.js",
        "• yahooFinanceService.js",
        "",
        "Unified Cache (Map)",
        "In-flight Dedup (Map)",
        "BSE → Yahoo ticker map",
    ], fill=FILL_GREEN, border=GREEN, title_color=GREEN)

    # ── ML Components ──
    _add_multiline_box(slide, Inches(10.2), Inches(1.8), Inches(2.8), Inches(2.8), [
        "«ML Engine» Python",
        "• app.py (Flask API)",
        "• predict.py (inference)",
        "• train_all_models.py",
        "",
        "XGBoost models (.pkl)",
        "StandardScaler (.pkl)",
        "Sentiment analyser",
    ], fill=FILL_ORANGE, border=ORANGE, title_color=ORANGE)

    # ── Data / External ──
    _add_multiline_box(slide, Inches(3.6), Inches(5.2), Inches(3.0), Inches(1.8), [
        "«Database» MongoDB",
        "• Users collection",
        "• Subscriptions collection",
        "• Payments collection",
    ], fill=FILL_PURPLE, border=PURPLE, title_color=PURPLE)

    _add_multiline_box(slide, Inches(7.0), Inches(5.2), Inches(3.0), Inches(1.8), [
        "«External APIs»",
        "• Yahoo Finance (v8 chart)",
        "• Tradient (news sentiment)",
        "• Finnhub (fallback quotes)",
    ], fill=FILL_RED, border=RED, title_color=RED)

    # Dependency arrows
    _add_arrow(slide, Inches(3.5), Inches(3.2), Inches(3.8), Inches(3.2),
               color=ACCENT_BLUE)
    _add_arrow(slide, Inches(6.8), Inches(3.2), Inches(7.1), Inches(3.2),
               color=ACCENT_TEAL)
    _add_arrow(slide, Inches(9.9), Inches(3.2), Inches(10.2), Inches(3.2),
               color=GREEN)
    _add_arrow(slide, Inches(5.1), Inches(4.6), Inches(5.1), Inches(5.2),
               color=PURPLE)
    _add_arrow(slide, Inches(8.5), Inches(4.6), Inches(8.5), Inches(5.2),
               color=RED)


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 6 – DEPLOYMENT DIAGRAM
# ═════════════════════════════════════════════════════════════════════════════
def slide_deployment_diagram():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    _add_title(slide, "Deployment Diagram")
    _add_subtitle(slide, "Physical / logical nodes and communication links")

    # ── Client Node ──
    _add_multiline_box(slide, Inches(0.4), Inches(2.0), Inches(2.8), Inches(2.2), [
        "«device» Client Browser",
        "",
        "React SPA",
        "Port 3000 (dev)",
        "Axios HTTP client",
        "LocalStorage (JWT)",
    ], fill=FILL_BLUE, border=ACCENT_BLUE, title_color=ACCENT_BLUE)

    # ── Node.js Server ──
    _add_multiline_box(slide, Inches(4.0), Inches(2.0), Inches(2.8), Inches(2.2), [
        "«server» Node.js",
        "",
        "Express.js",
        "Port 5000",
        "Passport (OAuth)",
        "Session + JWT auth",
    ], fill=FILL_TEAL, border=ACCENT_TEAL, title_color=ACCENT_TEAL)

    # ── Python ML Server ──
    _add_multiline_box(slide, Inches(7.6), Inches(2.0), Inches(2.6), Inches(2.2), [
        "«server» Python Flask",
        "",
        "ML Inference API",
        "Port 5001",
        "Model Cache",
        "yfinance + requests",
    ], fill=FILL_ORANGE, border=ORANGE, title_color=ORANGE)

    # ── MongoDB ──
    _add_multiline_box(slide, Inches(10.6), Inches(2.0), Inches(2.4), Inches(2.2), [
        "«cloud» MongoDB Atlas",
        "",
        "Users",
        "Subscriptions",
        "Payments",
    ], fill=FILL_PURPLE, border=PURPLE, title_color=PURPLE)

    # ── External APIs ──
    _add_multiline_box(slide, Inches(4.0), Inches(5.2), Inches(2.8), Inches(1.8), [
        "«external» Yahoo Finance",
        "v8 chart API",
        "OHLCV + quote data",
        ".BO / .NS tickers",
    ], fill=FILL_GREEN, border=GREEN, title_color=GREEN)

    _add_multiline_box(slide, Inches(7.2), Inches(5.2), Inches(2.6), Inches(1.8), [
        "«external» Tradient API",
        "Market news feed",
        "Sentiment labels",
        "Company-level scoring",
    ], fill=FILL_RED, border=RED, title_color=RED)

    _add_multiline_box(slide, Inches(10.2), Inches(5.2), Inches(2.6), Inches(1.8), [
        "«external» Google OAuth",
        "OAuth 2.0",
        "User authentication",
        "Profile data",
    ], fill=FILL_GOLD, border=ACCENT_GOLD, title_color=ACCENT_GOLD)

    # Communication arrows (horizontal between top-row boxes)
    _add_arrow(slide, Inches(3.2), Inches(3.1), Inches(4.0), Inches(3.1),
               color=ACCENT_BLUE)   # browser → node
    _add_arrow(slide, Inches(6.8), Inches(3.1), Inches(7.6), Inches(3.1),
               color=ACCENT_TEAL)   # node → python
    _add_arrow(slide, Inches(10.2), Inches(3.1), Inches(10.6), Inches(3.1),
               color=PURPLE)        # node → mongo

    # Vertical arrows (top row → bottom row)
    _add_arrow(slide, Inches(5.4), Inches(4.2), Inches(5.4), Inches(5.2),
               color=GREEN)         # node → yahoo
    _add_arrow(slide, Inches(8.5), Inches(4.2), Inches(8.5), Inches(5.2),
               color=RED)           # python → tradient
    _add_arrow(slide, Inches(11.5), Inches(4.2), Inches(11.5), Inches(5.2),
               color=ACCENT_GOLD)   # node → google

    # Labels on horizontal arrows (positioned ABOVE the arrow line, between boxes)
    _add_textbox(slide, ["HTTP/REST"], Inches(3.15), Inches(2.7),
                 Inches(0.9), Inches(0.35), font_size=Pt(9), color=ACCENT_BLUE)
    _add_textbox(slide, ["HTTP/REST"], Inches(6.85), Inches(2.7),
                 Inches(0.9), Inches(0.35), font_size=Pt(9), color=ACCENT_TEAL)
    _add_textbox(slide, ["Mongoose"], Inches(10.15), Inches(2.7),
                 Inches(0.9), Inches(0.35), font_size=Pt(9), color=PURPLE)

    # Labels on vertical arrows (positioned to the RIGHT of the arrow line)
    _add_textbox(slide, ["HTTPS"], Inches(5.55), Inches(4.6),
                 Inches(0.7), Inches(0.3), font_size=Pt(9), color=GREEN)
    _add_textbox(slide, ["HTTPS"], Inches(8.65), Inches(4.6),
                 Inches(0.7), Inches(0.3), font_size=Pt(9), color=RED)
    _add_textbox(slide, ["OAuth"], Inches(11.65), Inches(4.6),
                 Inches(0.7), Inches(0.3), font_size=Pt(9), color=ACCENT_GOLD)


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDE 7 – NP-COMPLETENESS
# ═════════════════════════════════════════════════════════════════════════════
def slide_np_completeness():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()

    _add_title(slide, "NP-Completeness & Computational Complexity")
    _add_subtitle(slide, "How StockZen's sub-problems relate to NP-hard problems and tractable approximations")

    # Box 1: Stock Prediction Complexity
    _add_multiline_box(slide, Inches(0.3), Inches(1.8), Inches(4.0), Inches(2.5), [
        "Stock Prediction ≈ Intractable",
        "",
        "Exact future price prediction is",
        "computationally infeasible (EMH).",
        "The search space of all possible",
        "market states grows exponentially.",
        "→ We use ML approximation instead.",
    ], fill=FILL_BLUE, border=ACCENT_BLUE, title_color=ACCENT_BLUE)

    # Box 2: Portfolio Optimization ↔ Knapsack
    _add_multiline_box(slide, Inches(4.6), Inches(1.8), Inches(4.0), Inches(2.5), [
        "Portfolio Optimisation ≈ Knapsack",
        "",
        "Selecting k stocks from n options to",
        "maximise return under risk constraints",
        "reduces to 0/1 Knapsack (NP-hard).",
        "StockZen ranks 11 stocks by predicted",
        "return — a greedy approximation.",
    ], fill=FILL_ORANGE, border=ORANGE, title_color=ORANGE)

    # Box 3: Hyperparameter Tuning
    _add_multiline_box(slide, Inches(8.9), Inches(1.8), Inches(4.0), Inches(2.5), [
        "Hyperparameter Tuning ≈ NP-hard",
        "",
        "Finding optimal (n_est, depth, lr, …)",
        "is a combinatorial search over a",
        "continuous/discrete parameter space.",
        "StockZen uses grid search with early",
        "stopping — a heuristic approximation.",
    ], fill=FILL_GREEN, border=GREEN, title_color=GREEN)

    # Box 4: Feature Selection
    _add_multiline_box(slide, Inches(0.3), Inches(4.7), Inches(4.0), Inches(2.5), [
        "Feature Selection ≈ NP-hard",
        "",
        "Choosing the best k features from 24",
        "potential features = 2²⁴ subsets.",
        "XGBoost's greedy split finding and",
        "built-in feature importance handle",
        "this via efficient approximation.",
    ], fill=FILL_PURPLE, border=PURPLE, title_color=PURPLE)

    # Box 5: Tractability Summary
    _add_multiline_box(slide, Inches(4.6), Inches(4.7), Inches(8.3), Inches(2.5), [
        "Why StockZen Remains Tractable",
        "",
        "✦ XGBoost uses greedy tree splitting (O(n·d·K) per iteration) instead of exhaustive search",
        "✦ 24-feature fixed vector avoids combinatorial feature search at inference time",
        "✦ In-memory caching (60s TTL) + in-flight deduplication avoids redundant API calls",
        "✦ Per-company models (11 independent) allow embarrassingly parallel training",
        "✦ Heuristic sentiment scoring replaces full NLP pipeline — constant-time per article",
    ], fill=FILL_GOLD, border=ACCENT_GOLD, title_color=ACCENT_GOLD, body_size=Pt(12))


# ═════════════════════════════════════════════════════════════════════════════
#  BUILD
# ═════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Generating StockZen PPT (white theme) …")
    slide_title()
    slide_process_model()
    slide_mathematical_model()
    slide_architectural_model()
    slide_component_diagram()
    slide_deployment_diagram()
    slide_np_completeness()

    out = "StockZen_Project_PPT_v3.pptx"
    prs.save(out)
    print(f"✅  Saved → {out}")
