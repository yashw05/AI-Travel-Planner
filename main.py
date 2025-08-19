import streamlit as st
import datetime
import dotenv
import base64
from crewai import Agent, Task, Crew, Process, LLM
from datetime import datetime, timedelta
from fpdf import FPDF
import re

dotenv.load_dotenv()

st.set_page_config(page_title="AI Travel Planner", page_icon="🌍", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(to bottom, rgba(10, 10, 20, 0.9), rgba(5, 25, 35, 0.85)), 
                    url('https://source.unsplash.com/1600x900/?luxury,travel');
        background-size: cover;
        background-attachment: fixed;
        font-family: 'DejaVu', sans-serif;
    }
    
    /* Elegant header with 3D depth effect */
    .main-header {
        text-align: center;
        padding: 60px 0 40px 0;
        position: relative;
    }
    .main-title {
        font-size: 70px;
        font-weight: 900;
        background: linear-gradient(135deg, #F5F7FA, #c3cfe2, #B2FEFA, #f5f7fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 15px;
        letter-spacing: 2px;
        transform: perspective(500px) translateZ(0);
        animation: floatTitle 6s ease-in-out infinite;
        text-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
    
    @keyframes floatTitle {
        0%, 100% { transform: perspective(500px) translateZ(0) translateY(0); }
        50% { transform: perspective(500px) translateZ(30px) translateY(-10px); }
    }
    
    .subtitle {
        font-size: 24px;
        color: #e0e6ed;
        font-weight: 300;
        margin-bottom: 40px;
        letter-spacing: 1.5px;
        max-width: 800px;
        margin-left: auto;
        margin-right: auto;
        animation: fadeIn 1.5s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Premium glass cards with subtle hover effects */
    .card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.1), rgba(255, 255, 255, 0.05));
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 28px;
        padding: 40px;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3), 0 0 0 1px rgba(255, 255, 255, 0.1) inset;
        border: 1px solid rgba(255, 255, 255, 0.12);
        margin-bottom: 35px;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        overflow: hidden;
        position: relative;
    }
    
    .card:before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.1), rgba(255, 255, 255, 0.05));
        pointer-events: none;
        z-index: -1;
    }
    
    .card:hover {
        transform: translateY(-15px) scale(1.02);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(255, 255, 255, 0.15) inset;
    }
    
    .card-title {
        color: white;
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 25px;
        border-bottom: 2px solid rgba(255, 255, 255, 0.15);
        padding-bottom: 15px;
        position: relative;
        display: inline-block;
    }
    
    .card-title:after {
        content: '';
        position: absolute;
        bottom: -2px;
        left: 0;
        width: 40%;
        height: 2px;
        background: linear-gradient(90deg, #B2FEFA, rgba(255,255,255,0));
        animation: shineEffect 3s infinite;
    }
    
    @keyframes shineEffect {
        0% { left: 0; width: 0%; }
        50% { width: 40%; }
        100% { left: 100%; width: 0%; }
    }
    
    /* Luxury button styling */
    .stButton>button {
        background: linear-gradient(135deg, #0F2027, #203A43, #2C5364);
        color: white;
        border-radius: 50px;
        padding: 16px 45px;
        font-size: 20px;
        font-weight: 600;
        width: 100%;
        cursor: pointer;
        transition: all 0.4s ease;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
        border: none;
        position: relative;
        overflow: hidden;
        letter-spacing: 1px;
    }
    
    .stButton>button:after {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        bottom: -50%;
        left: -50%;
        background: linear-gradient(to bottom, rgba(255, 255, 255, 0), rgba(255, 255, 255, 0.15), rgba(255, 255, 255, 0));
        transform: rotate(30deg) translate(-100%, 0);
        transform-origin: top left;
        transition: transform 0.6s ease;
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #1C262B, #2F4853, #3B6978);
        transform: translateY(-5px);
        box-shadow: 0 15px 30px rgba(0, 0, 0, 0.4);
    }
    
    .stButton>button:hover:after {
        transform: rotate(30deg) translate(300%, 0);
        transition: transform 1s ease;
    }
    
    /* Form input styling */
    .stTextInput>div>div>input, .stSelectbox>div>div>select, .stNumberInput>div>div>input, .stMultiselect div[data-baseweb="select"] {
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.15);
        padding: 16px;
        font-size: 16px;
        background-color: rgba(15, 23, 42, 0.5);
        color: white;
        box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    
    .stTextInput>div>div>input:focus, .stSelectbox>div>div>select:focus, .stNumberInput>div>div>input:focus {
        border-color: #B2FEFA;
        box-shadow: 0 0 0 3px rgba(178, 254, 250, 0.3), inset 0 2px 10px rgba(0, 0, 0, 0.2);
    }
    
    .stTextInput>div>label, .stSelectbox>div>label, .stNumberInput>div>label, .stMultiselect>div>label {
        color: #e0e6ed;
        font-size: 18px;
        font-weight: 500;
        letter-spacing: 0.5px;
    }
    
    /* Date input styling */
    .stDateInput>div>div>input {
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.15);
        padding: 16px;
        font-size: 16px;
        background-color: rgba(15, 23, 42, 0.5);
        color: white;
        box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    
    .stDateInput>div>div>input:focus {
        border-color: #B2FEFA;
        box-shadow: 0 0 0 3px rgba(178, 254, 250, 0.3), inset 0 2px 10px rgba(0, 0, 0, 0.2);
    }
    
    .stDateInput>div>label {
        color: #e0e6ed;
        font-size: 18px;
        font-weight: 500;
        letter-spacing: 0.5px;
    }
    
    /* Custom loader animation */
    .loader {
        display: flex;
        justify-content: center;
        align-items: center;
        flex-direction: column;
        margin: 40px auto;
    }
    
    .loader-animation {
        width: 80px;
        height: 80px;
        border: 3px solid rgba(255, 255, 255, 0.1);
        border-radius: 50%;
        border-top-color: #B2FEFA;
        animation: spin 1.5s cubic-bezier(0.68, -0.55, 0.27, 1.55) infinite;
        position: relative;
    }
    
    .loader-animation:before, .loader-animation:after {
        content: '';
        position: absolute;
        top: -3px;
        left: -3px;
        right: -3px;
        bottom: -3px;
        border: 3px solid transparent;
        border-radius: 50%;
        animation: spin 2s cubic-bezier(0.68, -0.55, 0.27, 1.55) infinite;
    }
    
    .loader-animation:before {
        border-top-color: rgba(178, 254, 250, 0.5);
        animation-delay: 0.5s;
    }
    
    .loader-animation:after {
        border-top-color: rgba(178, 254, 250, 0.3);
        animation-delay: 1s;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    .loader-text {
        margin-top: 20px;
        color: white;
        font-size: 18px;
        font-weight: 400;
        letter-spacing: 1px;
        animation: pulse 1.5s ease-in-out infinite alternate;
    }
    
    @keyframes pulse {
        from { opacity: 0.6; }
        to { opacity: 1; }
    }
    
    /* Enhanced highlight items styling */
    .highlight-item {
        background: linear-gradient(90deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.5));
        margin: 15px 0;
        padding: 20px 25px;
        border-radius: 16px;
        border-left: 4px solid #B2FEFA;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3);
    }

    .highlight-item:hover {
        transform: translateX(5px);
        box-shadow: 0 12px 25px rgba(0, 0, 0, 0.4);
        border-left: 4px solid #ffffff;
    }
    
    /* Textarea styling */
    .stTextArea>div>textarea {
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.15);
        padding: 16px;
        font-size: 16px;
        background-color: rgba(15, 23, 42, 0.5);
        color: white;
        box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    
    .stTextArea>div>textarea:focus {
        border-color: #B2FEFA;
        box-shadow: 0 0 0 3px rgba(178, 254, 250, 0.3), inset 0 2px 10px rgba(0, 0, 0, 0.2);
    }
    
    /* Footer style */
    .footer {
        background: linear-gradient(to top, rgba(10, 10, 20, 0.9), rgba(10, 10, 20, 0));
        text-align: center;
        padding: 40px 0 20px;
        margin-top: 80px;
        position: relative;
    }
    
    .footer-content {
        color: rgba(255, 255, 255, 0.6);
        font-size: 14px;
        max-width: 600px;
        margin: 0 auto;
        line-height: 1.8;
    }
    
    .footer-brand {
        font-size: 24px;
        font-weight: 700;
        background: linear-gradient(135deg, #F5F7FA, #B2FEFA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 15px;
        display: inline-block;
    }
    
    /* Section divider */
    .section-divider {
        height: 4px;
        background: linear-gradient(90deg, rgba(178, 254, 250, 0), rgba(178, 254, 250, 0.8), rgba(178, 254, 250, 0));
        margin: 50px 0;
        border-radius: 2px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def create_travel_itinerary_pdf(
    destination, trip_type, budget, start_date, end_date, trip_days, travelers, result
):
    class UltraLuxuryTravelPDF(FPDF):
        def __init__(self):
            super().__init__("P", "mm", "A4")
            self.watermark_image = None
            self.destination_image = None

            self.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
            self.add_font("DejaVu", "B", "DejaVuSans.ttf", uni=True)
            self.add_font("DejaVu", "I", "DejaVuSans.ttf", uni=True)

            self.set_font("DejaVu", "", 12)

            self.colors = {
                "midnight_blue": (13, 23, 42),
                "deep_ocean": (0, 45, 79),
                "golden_accent": (218, 165, 32),
                "soft_white": (245, 245, 245),
                "shadow_gray": (72, 72, 74),
                "luxury_gold": (212, 175, 55),
                "silver_accent": (192, 192, 192),
                "champagne": (247, 231, 206),
                "royal_purple": (120, 81, 169),
                "emerald": (0, 135, 85),
            }

        def load_watermark_image(self, image_path):
            """Load watermark image with error handling"""
            try:
                self.watermark_image = image_path
            except Exception as e:
                print(f"Watermark image loading error: {e}")

        def load_destination_image(self, image_path):
            """Load destination showcase image"""
            try:
                self.destination_image = image_path
            except Exception as e:
                print(f"Destination image loading error: {e}")

        def apply_watermark(self):
            """Apply subtle watermark if image is loaded"""
            if self.watermark_image:
                try:
                    self.image(
                        self.watermark_image, x=0, y=0, w=210, h=297, type="", link=""
                    )
                    self.set_fill_color(*self.colors["midnight_blue"])
                    self.rect(0, 0, 210, 297, style="F")
                except Exception as e:
                    print(f"Error applying watermark: {e}")

        def header(self):
            
            self.set_fill_color(*self.colors["midnight_blue"])
            self.rect(0, 0, 210, 297, "F")

            self.apply_watermark()

            for i in range(30):
                opacity = 15 - (i * 0.5)
                if i % 3 == 0:
                    self.set_draw_color(*self.colors["deep_ocean"])
                elif i % 3 == 1:
                    self.set_draw_color(*self.colors["royal_purple"])
                else:
                    self.set_draw_color(*self.colors["midnight_blue"])

                self.set_line_width(0.3)
                self.line(0, 10 + i * 3, 210, 10 + i * 3)

            self.set_fill_color(*self.colors["luxury_gold"])
            self.rect(0, 0, 210, 5, "F")

            self.set_font("DejaVu", "B", 28)
            self.set_text_color(*self.colors["soft_white"])
            self.set_xy(15, 20)
            self.cell(0, 10, "WANDERLUXE", 0, 1)

            self.set_font("DejaVu", "I", 11)
            self.set_text_color(*self.colors["luxury_gold"])
            self.set_xy(15, 32)
            self.cell(0, 10, "BESPOKE GLOBAL EXPERIENCES", 0, 1)

            self.set_draw_color(*self.colors["luxury_gold"])
            self.set_line_width(0.9)
            self.line(15, 45, 195, 45)

            self.set_draw_color(*self.colors["silver_accent"])
            self.set_line_width(0.3)
            self.line(15, 47, 195, 47)

        def footer(self):
            self.set_y(-25)

            self.set_fill_color(*self.colors["luxury_gold"])
            self.rect(0, 287, 210, 2, "F")

            self.set_font("DejaVu", "", 8)
            self.set_text_color(*self.colors["champagne"])

            self.set_xy(15, -20)
            self.cell(50, 5, "WANDERLUXE PREMIUM", 0, 0, "L")

            page_info = f"{self.page_no()}/{self.alias_nb_pages()}"
            self.set_xy(90, -20)
            self.cell(30, 5, page_info, 0, 0, "C")

            coordinates = f"{destination.upper()} • {start_date.strftime('%Y')}"
            self.set_xy(145, -20)
            self.cell(50, 5, coordinates, 0, 0, "R")

        def create_destination_page(self, destination, trip_details):
            """Create a visually stunning destination introduction page"""
            self.add_page()

            if self.destination_image:
                try:
                    self.image(
                        self.destination_image,
                        x=0,
                        y=60,
                        w=210,
                        h=120,
                        type="",
                        link="",
                    )
                    
                    for i in range(50):
                        self.set_fill_color(*self.colors["midnight_blue"])
                        self.rect(0, 60 + 120 - i, 210, 1, style="F")
                except Exception as e:
                    print(f"Error displaying destination image: {e}")

            self.set_font("DejaVu", "B", 52)

            
            self.set_text_color(*self.colors["shadow_gray"])
            self.set_xy(17, 102)
            self.cell(0, 20, destination.upper(), 0, 1)

            
            self.set_text_color(*self.colors["soft_white"])
            self.set_xy(15, 100)
            self.cell(0, 20, destination.upper(), 0, 1)

            
            self.set_font("DejaVu", "", 14)
            self.set_text_color(*self.colors["luxury_gold"])

            details = [
                {"icon": "✈", "label": "JOURNEY", "value": trip_details["type"]},
                {"icon": "💎", "label": "BUDGET", "value": trip_details["budget"]},
                {
                    "icon": "👥",
                    "label": "TRAVELERS",
                    "value": str(trip_details["travelers"]),
                },
                {
                    "icon": "🗓",
                    "label": "DURATION",
                    "value": f"{trip_details['days']} Days",
                },
            ]

            y_pos = 160
            for detail in details:
                
                self.set_fill_color(*self.colors["deep_ocean"])
                self.rect(15, y_pos, 180, 16, style="F")

                
                self.set_fill_color(*self.colors["luxury_gold"])
                self.rect(15, y_pos, 3, 16, "F")

                
                self.set_font("DejaVu", "B", 10)
                self.set_text_color(*self.colors["champagne"])
                self.set_xy(25, y_pos + 4)
                self.cell(10, 8, detail["icon"], 0, 0)

                
                self.set_font("DejaVu", "B", 10)
                self.set_xy(40, y_pos + 4)
                self.cell(50, 8, detail["label"], 0, 0)

                
                self.set_font("DejaVu", "", 10)
                self.set_text_color(*self.colors["soft_white"])
                self.set_xy(95, y_pos + 4)
                self.cell(95, 8, detail["value"], 0, 0)

                y_pos += 20

            
            date_range = (
                f"{start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}"
            )

            
            self.set_fill_color(*self.colors["royal_purple"])
            self.rect(15, y_pos + 10, 180, 20, style="F")

            self.set_font("DejaVu", "B", 12)
            self.set_text_color(*self.colors["soft_white"])
            self.set_xy(20, y_pos + 16)
            self.cell(170, 8, date_range, 0, 0, "C")

            
            self.set_font("DejaVu", "I", 10)
            self.set_text_color(*self.colors["silver_accent"])
            self.set_xy(15, 270)
            self.cell(180, 8, "Your Exclusive Travel Experience Awaits", 0, 0, "R")

        def create_artistic_divider(self, y_position):
            """Create an artistic page divider with enhanced design"""
            
            gradient_width = 180
            gradient_height = 8

            
            self.set_fill_color(*self.colors["deep_ocean"])
            self.rect(15, y_position, gradient_width, gradient_height, "F")

            
            main_colors = [
                self.colors["luxury_gold"],
                self.colors["silver_accent"],
                self.colors["luxury_gold"],
            ]

            segments = 6
            segment_width = gradient_width / segments

            for i in range(segments):
                color_idx = i % len(main_colors)
                self.set_fill_color(*main_colors[color_idx])
                self.rect(
                    15 + (i * segment_width), y_position + 3, segment_width, 2, "F"
                )

            
            for i in range(0, segments + 1, 2):
                x_pos = 15 + (i * segment_width)
                self.set_fill_color(*self.colors["soft_white"])
                
                self.ellipse(x_pos, y_position + 4, 1.5, 1.5, "F")

        def day_header(self, day_num, title):
            """Create stylish day header"""
            
            self.set_fill_color(*self.colors["luxury_gold"])
            
            self.ellipse(25, self.get_y() + 6, 6, 6, "F")

            self.set_font("DejaVu", "B", 11)
            self.set_text_color(*self.colors["midnight_blue"])
            self.set_xy(22, self.get_y() + 3)
            self.cell(6, 6, str(day_num), 0, 0, "C")

            
            self.set_font("DejaVu", "B", 14)
            self.set_text_color(*self.colors["luxury_gold"])
            self.set_xy(35, self.get_y())
            self.cell(150, 12, title, 0, 1)

            
            self.set_x(35)

    
    pdf = UltraLuxuryTravelPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=30)

    
    trip_details = {
        "type": trip_type,
        "budget": budget,
        "travelers": travelers,
        "days": trip_days,
    }

    
    pdf.create_destination_page(destination, trip_details)

    
    pdf.add_page()

    
    pdf.set_font("DejaVu", "B", 26)
    pdf.set_text_color(*pdf.colors["luxury_gold"])
    pdf.set_xy(15, 60)
    pdf.cell(0, 10, "Your Curated Journey", 0, 1)

    
    pdf.set_font("DejaVu", "I", 12)
    pdf.set_text_color(*pdf.colors["soft_white"])
    pdf.set_xy(15, 72)
    pdf.cell(0, 10, f"A {trip_days}-day exclusive experience", 0, 1)

    
    pdf.create_artistic_divider(85)

    
    pdf.set_font("DejaVu", "", 11)
    pdf.set_text_color(*pdf.colors["champagne"])
    pdf.set_xy(15, 95)
    pdf.multi_cell(
        180,
        6,
        "This bespoke itinerary has been meticulously crafted to provide an unforgettable experience, balancing luxury, adventure, and authentic cultural immersion.",
    )

    pdf.ln(5)

    result_text = str(result)
    for old, new in [
        ("œ", "oe"),
        ("Œ", "OE"),
        ("é", "e"),
        ("è", "e"),
        ("ê", "e"),
        ("à", "a"),
    ]:
        result_text = result_text.replace(old, new)


    itinerary_lines = result_text.split("\n")
    current_day = 0

    pdf.set_font("DejaVu", "", 11)
    pdf.set_text_color(*pdf.colors["soft_white"])
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)

    for line in itinerary_lines:
        
        day_match = re.match(r"Day (\d+)[:\-]?\s*(.*)", line, re.IGNORECASE)
        if day_match:
            current_day = int(day_match.group(1))
            day_title = day_match.group(2).strip()
            if not day_title:
                day_title = "Exploration"

            pdf.ln(5)

            pdf.day_header(current_day, day_title)

            continue

        if line.strip():
            if ":" in line and not line.startswith("  "):
                
                time_part, activity = line.split(":", 1)

                pdf.set_font("DejaVu", "B", 10)
                pdf.set_text_color(*pdf.colors["luxury_gold"])
                pdf.set_x(35)
                pdf.cell(35, 6, time_part.strip() + ":", 0, 0)

                pdf.set_font("DejaVu", "", 10)
                pdf.set_text_color(*pdf.colors["soft_white"])
                pdf.set_x(70)
                pdf.multi_cell(125, 6, activity.strip())
            else:
                
                pdf.set_font("DejaVu", "", 10)
                pdf.set_text_color(*pdf.colors["soft_white"])

                
                if line.startswith("  ") or line.startswith("\t"):
                    pdf.set_x(45)
                    line = "• " + line.strip()
                else:
                    pdf.set_x(35)

                pdf.multi_cell(160, 6, line.strip())

        else:
            
            pdf.ln(3)

    pdf.add_page()

    pdf.set_font("DejaVu", "B", 24)
    pdf.set_text_color(*pdf.colors["luxury_gold"])
    pdf.set_xy(15, 60)
    pdf.cell(0, 10, "Additional Recommendations", 0, 1)

    
    pdf.create_artistic_divider(75)

    
    recommendations = [
        {
            "title": "Fine Dining",
            "icon": "🍽️",
            "content": "Curated selection of the finest restaurants offering local and international cuisine.",
        },
        {
            "title": "Cultural Experiences",
            "icon": "🏛️",
            "content": "Immersive cultural activities that showcase the authentic essence of your destination.",
        },
        {
            "title": "Luxury Shopping",
            "icon": "🛍️",
            "content": "Exclusive boutiques and artisanal markets for the discerning traveler.",
        },
        {
            "title": "Wellness & Spa",
            "icon": "💆",
            "content": "Premium relaxation and rejuvenation opportunities to enhance your journey.",
        },
    ]

    y_pos = 85
    for rec in recommendations:
        
        pdf.set_fill_color(*pdf.colors["deep_ocean"])
        pdf.rect(15, y_pos, 180, 35, style="F")

        
        pdf.set_draw_color(*pdf.colors["luxury_gold"])
        pdf.set_line_width(0.5)
        pdf.rect(15, y_pos, 180, 35, "D")

        
        pdf.set_font("DejaVu", "B", 16)
        pdf.set_text_color(*pdf.colors["luxury_gold"])
        pdf.set_xy(20, y_pos + 5)
        pdf.cell(15, 10, rec["icon"], 0, 0)

        
        pdf.set_font("DejaVu", "B", 14)
        pdf.set_xy(40, y_pos + 5)
        pdf.cell(150, 10, rec["title"], 0, 1)

        
        pdf.set_font("DejaVu", "", 10)
        pdf.set_text_color(*pdf.colors["soft_white"])
        pdf.set_xy(40, y_pos + 15)
        pdf.multi_cell(150, 5, rec["content"])

        y_pos += 45

    
    pdf.set_y(240)
    pdf.set_font("DejaVu", "B", 14)
    pdf.set_text_color(*pdf.colors["luxury_gold"])
    pdf.cell(0, 10, "Your Personal Concierge", 0, 1, "C")

    pdf.set_font("DejaVu", "", 10)
    pdf.set_text_color(*pdf.colors["soft_white"])
    pdf.multi_cell(
        0,
        6,
        "Available 24/7 for any adjustments or special requests during your journey.\nContact: concierge@wanderluxe.com | +1-800-LUXE-VIP",
        0,
        "C",
    )

    
    pdf.ln(10)
    pdf.set_font("DejaVu", "I", 12)
    pdf.set_text_color(*pdf.colors["luxury_gold"])
    pdf.cell(0, 10, "~ Crafted with Precision for Your Exclusive Journey ~", 0, 1, "C")

    
    try:
        pdf_bytes = pdf.output(dest="S")
        if isinstance(pdf_bytes, bytearray):  
            pdf_bytes = bytes(pdf_bytes)
        return pdf_bytes
    except Exception as e:
        print(f"PDF generation error: {e}")
        return None



def calculate_trip_duration(dates):
    try:
        start_date, end_date = dates.split("-")
        start_date = datetime.strptime(start_date.strip(), "%B %d, %Y")
        end_date = datetime.strptime(end_date.strip(), "%B %d, %Y")
        return (end_date - start_date).days + 1
    except ValueError:
        return None 



st.markdown(
    """
    <div class="main-header">
        <div class="main-title">WARDERLUXE</div>
        <div class="subtitle">Unparalleled Journeys, Designed by AI, Inspired by You</div>
    </div>
    """,
    unsafe_allow_html=True,
)


st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown(
    '<div class="card-title">🌍 Plan Your Perfect Journey</div>', unsafe_allow_html=True
)


col1, col2 = st.columns(2)

with col1:
    destination = st.text_input("Destination", placeholder="Paris, Bali, New York...")
    trip_type = st.selectbox(
        "Experience Type",
        [
            "Luxury Retreat",
            "Cultural Immersion",
            "Adventure Expedition",
            "Culinary Journey",
            "Romantic Getaway",
            "Wellness & Rejuvenation",
        ],
    )

    budget = st.selectbox(
        "Investment Level", ["Premium", "Luxury", "Ultra-Luxury", "Invitation-Only"]
    )
with col2:
    
    col2_1, col2_2 = st.columns(2)
    with col2_1:
        start_date = st.date_input(
            "Journey Start Date", value=datetime.now() + timedelta(days=30)
        )
    with col2_2:
        end_date = st.date_input(
            "Journey End Date", value=datetime.now() + timedelta(days=37)
        )
    travelers = st.number_input("How many travelers?", min_value=1, value=2, step=1)

    interests = st.multiselect(
        "What are your interests?",
        [
            "Private Tours",
            "Michelin Dining",
            "Exclusive Access",
            "Spa & Wellness",
            "Photography",
            "Wine Tasting",
            "Architecture",
            "Local Culture",
        ],
    )

st.markdown("</div>", unsafe_allow_html=True)



def calculate_trip_duration(start_date, end_date):
    return (end_date - start_date).days + 1


if st.button("Craft My Bespoke Journey"):
    if not all([destination, trip_type, budget, start_date, end_date, travelers]):
        st.error("Please complete all fields to begin crafting your journey.")
    else:
        
        if end_date < start_date:
            st.error("End date must be after start date")
            st.stop()

        trip_days = calculate_trip_duration(start_date, end_date)

        
        st.markdown(
            """
            <div class="loader">
                <div class="loader-animation"></div>
                <div class="loader-text">Generating Your Travel Plan...</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:
            
            GROQ_API_KEY = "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"

            model_name = "groq/llama3-70b-8192"
            llm = LLM(model=model_name, api_key=GROQ_API_KEY)

            
            flight_agent = Agent(
                role="Flight Booking Specialist",
                goal="Find the best flights for customers",
                backstory="An experienced travel consultant with deep knowledge of airline deals.",
                llm=llm,
                verbose=True,
            )

            hotel_agent = Agent(
                role="Hotel Booking Specialist",
                goal="Find the best accommodations",
                backstory="A hotel booking expert who finds the best deals.",
                llm=llm,
                verbose=True,
            )

            activity_agent = Agent(
                role="Activity Planner",
                goal=f"Suggest fun activities in {destination}",
                backstory="An expert in local attractions and entertainment.",
                llm=llm,
                verbose=True,
            )

            
            find_flights_task = Task(
                description=f"Search for the best flights to {destination} from {start_date} to {end_date} for {travelers} travelers with a {budget} budget.",
                agent=flight_agent,
                expected_output="A list of flights with airline names, times, price, and booking links.",
            )

            find_hotels_task = Task(
                description=f"Find the best hotels in {destination} from {start_date} to {end_date} for {travelers} travelers with a {budget} budget.",
                agent=hotel_agent,
                expected_output="A list of hotels with pricing, amenities, and booking links.",
            )

            plan_activities_task = Task(
                description=f"Plan a {trip_days}-day itinerary for a {trip_type} trip in {destination} covering all days.",
                agent=activity_agent,
                expected_output="A day-by-day itinerary covering the full trip duration.",
            )

            
            travel_crew = Crew(
                agents=[flight_agent, hotel_agent, activity_agent],
                tasks=[find_flights_task, find_hotels_task, plan_activities_task],
                process=Process.sequential,
                verbose=True,
            )

            
            result = travel_crew.kickoff()

            
            st.success(
                f"Your exclusive  {trip_days}-day journey to {destination} is ready!"
            )

            
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(
                f'<div class="card-title">Your Customized {trip_days}-Day Experience in {destination}</div>',
                unsafe_allow_html=True,
            )

            
            st.markdown(
                f"""
                <h3 style="color: #ffffff; font-size: 28px; font-weight: 700; margin-bottom: 25px; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">Journey Highlights</h3>
                """,
                unsafe_allow_html=True,
            )

            
            highlights = [
                (
                    "🏨",
                    "Accommodations",
                    f"Handpicked {budget.lower()} properties with exceptional service and amenities",
                ),
                (
                    "🍽️",
                    "Culinary",
                    "Private dining experiences and local gastronomy adventures",
                ),
                (
                    "🥂",
                    "Experiences",
                    f"Exclusive {trip_type.lower()} activities tailored for your group of {travelers}",
                ),
                (
                    "🚗",
                    "Transport",
                    "Premium private transfers between all destinations",
                ),
            ]

            for icon, title, description in highlights:
                st.markdown(
                    f"""
                    <div class="highlight-item">
                        <div style="font-size: 20px; font-weight: 700; margin-bottom: 8px; color: #B2FEFA; display: flex; align-items: center;">
                            <span style="margin-right: 10px; font-size: 24px;">{icon}</span>
                            <span style="text-shadow: 0 1px 3px rgba(0,0,0,0.4);">{title}</span>
                        </div>
                        <div style="color: rgba(255,255,255,0.9); font-size: 16px; line-height: 1.5;">{description}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            
            st.markdown(
                "<h3 style='color: #ffffff; font-size: 24px; font-weight: 700; margin: 30px 0 15px; text-shadow: 0 2px 4px rgba(0,0,0,0.3);'>Your Complete Travel Itinerary</h3>",
                unsafe_allow_html=True,
            )

            st.text_area("", value=str(result), height=400)

            
            pdf_bytes = create_travel_itinerary_pdf(
                destination,
                trip_type,
                budget,
                start_date,
                end_date,
                trip_days,
                travelers,
                str(result),
            )

            
            st.download_button(
                label="Download Your Travel Plan",
                data=pdf_bytes,
                file_name=f"travel_plan_{destination.replace(' ', '_')}.pdf",
                mime="application/pdf",
            )

            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"trip_plan_{destination.replace(' ', '_')}_{timestamp}.txt"

            with open(filename, "w") as f:
                f.write(str(result))

            st.markdown("</div>", unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Error generating travel plan: {str(e)}")


st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown(
    '<div class="card-title">Popular Destinations</div>', unsafe_allow_html=True
)


cols = st.columns(4)


def get_base64_image(image_path):
    """Convert image to base64 encoding."""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode()
    except FileNotFoundError:
        print(f"Image not found: {image_path}")
        return ""



destinations = [
    {
        "name": "Paris",
        "country": "France",
        "image": "paris.jpg",  
        "desc": "The City of Light with endless cultural treasures",
    },
    {
        "name": "Bali",
        "country": "Indonesia",
        "image": "bali.jpg",  
        "desc": "Tropical paradise with stunning beaches and temples",
    },
    {
        "name": "New York",
        "country": "USA",
        "image": "newyork.jpg",  
        "desc": "The Big Apple offering world-class experiences",
    },
    {
        "name": "Tokyo",
        "country": "Japan",
        "image": "tokyo.jpg",  
        "desc": "Blend of ultra-modern and traditional experiences",
    },
]

for i, dest in enumerate(destinations):
    with cols[i]:
        
        base64_image = get_base64_image(dest["image"])

        if base64_image:
            st.markdown(
                f"""
                <div style="border-radius: 16px; overflow: hidden; box-shadow: 0 15px 25px rgba(0,0,0,0.3); margin-bottom: 20px; height: 100%;">
                    <img src="data:image/jpeg;base64,{base64_image}" style="width: 100%; height: 200px; object-fit: cover;">
                    <div style="padding: 15px; background: linear-gradient(135deg, rgba(255, 255, 255, 0.1), rgba(255, 255, 255, 0.05)); backdrop-filter: blur(10px);">
                        <h3 style="color: white; margin-bottom: 5px;">{dest['name']}, {dest['country']}</h3>
                        <p style="color: rgba(255,255,255,0.8); font-size: 14px;">{dest['desc']}</p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            
            st.markdown(
                f"""
                <div style="border-radius: 16px; overflow: hidden; box-shadow: 0 15px 25px rgba(0,0,0,0.3); margin-bottom: 20px; height: 100%;">
                    <div style="width: 100%; height: 200px; background-color: #2C3E50;"></div>
                    <div style="padding: 15px; background: linear-gradient(135deg, rgba(255, 255, 255, 0.1), rgba(255, 255, 255, 0.05)); backdrop-filter: blur(10px);">
                        <h3 style="color: white; margin-bottom: 5px;">{dest['name']}, {dest['country']}</h3>
                        <p style="color: rgba(255,255,255,0.8); font-size: 14px;">{dest['desc']}</p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown("</div>", unsafe_allow_html=True)


st.markdown(
    """
    <div class="footer">
        <div class="footer-brand">AI Travel Planner</div>
        <div class="footer-content">
            Creating personalized travel experiences with AI-powered intelligence.<br>
            Your journey, expertly planned.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
