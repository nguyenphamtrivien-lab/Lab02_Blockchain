# -*- coding: utf-8 -*-
"""
Trình tạo Báo cáo Thực hành Lab 02 (Report.pdf) đồng bộ 100% phong cách và thông tin nhóm từ Lab 01.
- Trường ĐH Khoa học Tự nhiên - ĐHQG-HCM, Khoa Công nghệ Thông tin, Lớp 23_22.
- Nhóm sinh viên:
  1. Nguyễn Duy Trường (23120182)
  2. Trần Nguyễn Nguyên (23120307)
  3. Nguyễn Phạm Trí Viễn (23120107)
- Tuân thủ tuyệt đối Mục 7 (Submission regulation):
  + Tối đa 15 trang, single page, cỡ chữ 12pt.
  + KHÔNG chèn source code vào báo cáo ("DO NOT insert your source code in the report").
  + Đầy đủ: Thông tin thành viên, Cấu trúc dự án, Ghi chú thiết kế & cài đặt,
    Mô tả chi tiết luồng hoạt động hệ thống (kèm sơ đồ kiến trúc và bảng trạng thái Stack),
    Phân tích bảo mật & ứng dụng Bitcoin Script (Task 3), Thách thức & cách giải quyết,
    Bài học kinh nghiệm, và Tài liệu tham khảo / Liên kết.
"""
import os
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERATOR_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(GENERATOR_DIR, "logo_0_Image26.png")
OUTPUT_PDF = os.path.join(BASE_DIR, "Report.pdf")


def register_vietnamese_fonts():
    """Đăng ký bộ font Times New Roman và Consolas của Windows để hiển thị tiếng Việt hoàn hảo."""
    font_dir = r"C:\Windows\Fonts"
    pdfmetrics.registerFont(TTFont("VN-Times", os.path.join(font_dir, "times.ttf")))
    pdfmetrics.registerFont(TTFont("VN-Times-Bold", os.path.join(font_dir, "timesbd.ttf")))
    pdfmetrics.registerFont(TTFont("VN-Times-Italic", os.path.join(font_dir, "timesi.ttf")))
    pdfmetrics.registerFont(TTFont("VN-Times-BoldItalic", os.path.join(font_dir, "timesbi.ttf")))
    pdfmetrics.registerFontFamily(
        "VN-Times",
        normal="VN-Times",
        bold="VN-Times-Bold",
        italic="VN-Times-Italic",
        boldItalic="VN-Times-BoldItalic",
    )

    consola_path = os.path.join(font_dir, "consola.ttf")
    if os.path.exists(consola_path):
        pdfmetrics.registerFont(TTFont("VN-Mono", consola_path))
    else:
        pdfmetrics.registerFont(TTFont("VN-Mono", os.path.join(font_dir, "cour.ttf")))


def draw_first_page(canvas, doc):
    """Trang bìa không đánh số header/footer giống Lab 01."""
    pass


def draw_later_pages(canvas, doc):
    """Header và Footer từ trang 2 trở đi theo đúng mẫu Lab 01."""
    canvas.saveState()
    canvas.setFont("VN-Times", 10)
    canvas.setFillColor(colors.HexColor("#2B547E"))
    canvas.drawString(2.2 * cm, A4[1] - 1.45 * cm, "Lab 02 – Ngôn ngữ Kịch bản Bitcoin (Bitcoin Script)")
    canvas.setStrokeColor(colors.HexColor("#B0C4DE"))
    canvas.setLineWidth(0.6)
    canvas.line(2.2 * cm, A4[1] - 1.62 * cm, A4[0] - 2.2 * cm, A4[1] - 1.62 * cm)

    page_str = f"pg. {doc.page}"
    canvas.drawCentredString(A4[0] / 2.0, 1.25 * cm, page_str)
    canvas.restoreState()


def build_module_architecture_diagram() -> Drawing:
    """Vẽ sơ đồ kiến trúc các module và luồng phụ thuộc giống Hình 1 của Lab 01."""
    d = Drawing(460, 195)

    # Khung ngoài cùng
    d.add(Rect(0, 5, 460, 185, rx=6, ry=6, fillColor=colors.HexColor("#F8FAFC"), strokeColor=colors.HexColor("#94A3B8"), strokeWidth=1))

    # Tầng Orchestrator (trên cùng)
    d.add(Rect(15, 148, 430, 32, rx=4, ry=4, fillColor=colors.HexColor("#DBEAFE"), strokeColor=colors.HexColor("#2563EB"), strokeWidth=1))
    d.add(String(230, 166, "run_lab02_cli.py (Bộ điều phối CLI & Kịch bản Chaining Task 1 -> Task 2)", fontName="VN-Times-Bold", fontSize=10, textAnchor="middle", fillColor=colors.HexColor("#1E3A8A")))
    d.add(String(230, 153, "Khởi tạo ví, kiểm tra số dư UTXO, ký giao dịch, gọi kiểm thử cục bộ và phát tán", fontName="VN-Times", fontSize=9, textAnchor="middle", fillColor=colors.HexColor("#1E40AF")))

    # Tầng Task 1 & Task 2 (ở giữa)
    d.add(Rect(15, 84, 205, 50, rx=4, ry=4, fillColor=colors.HexColor("#EFF6FF"), strokeColor=colors.HexColor("#3B82F6"), strokeWidth=1))
    d.add(String(117, 118, "task1_p2pkh/ (Task 1: P2PKH)", fontName="VN-Times-Bold", fontSize=10, textAnchor="middle", fillColor=colors.HexColor("#1D4ED8")))
    d.add(String(117, 104, "• create_p2pkh.py: Sinh khóa & địa chỉ m/n...", fontName="VN-Times", fontSize=9, textAnchor="middle"))
    d.add(String(117, 91, "• spend_p2pkh.py: Mở khóa <sig> <pubKey>", fontName="VN-Times", fontSize=9, textAnchor="middle"))

    d.add(Rect(240, 84, 205, 50, rx=4, ry=4, fillColor=colors.HexColor("#ECFDF5"), strokeColor=colors.HexColor("#10B981"), strokeWidth=1))
    d.add(String(342, 118, "task2_multisig/ (Task 2: 2-of-2 P2SH)", fontName="VN-Times-Bold", fontSize=10, textAnchor="middle", fillColor=colors.HexColor("#047857")))
    d.add(String(342, 104, "• create_multisig.py: Tạo redeemScript & 2...", fontName="VN-Times", fontSize=9, textAnchor="middle"))
    d.add(String(342, 91, "• spend_multisig.py: Ký kép + OP_0 + script", fontName="VN-Times", fontSize=9, textAnchor="middle"))

    # Tầng Core Utils & Wallets (bên dưới)
    d.add(Rect(15, 16, 135, 52, rx=4, ry=4, fillColor=colors.HexColor("#FEF3C7"), strokeColor=colors.HexColor("#D97706"), strokeWidth=1))
    d.add(String(82, 52, "utils/tx_helpers.py", fontName="VN-Times-Bold", fontSize=9.5, textAnchor="middle", fillColor=colors.HexColor("#92400E")))
    d.add(String(82, 39, "create_txin / create_txout", fontName="VN-Times", fontSize=8.5, textAnchor="middle"))
    d.add(String(82, 26, "SIGHASH_ALL & VerifyScript", fontName="VN-Times", fontSize=8.5, textAnchor="middle"))

    d.add(Rect(162, 16, 135, 52, rx=4, ry=4, fillColor=colors.HexColor("#FCE7F3"), strokeColor=colors.HexColor("#DB2777"), strokeWidth=1))
    d.add(String(229, 52, "utils/api_client.py", fontName="VN-Times-Bold", fontSize=9.5, textAnchor="middle", fillColor=colors.HexColor("#9D174D")))
    d.add(String(229, 39, "fetch_utxos (Testnet3 & 4)", fontName="VN-Times", fontSize=8.5, textAnchor="middle"))
    d.add(String(229, 26, "broadcast_tx (Mempool API)", fontName="VN-Times", fontSize=8.5, textAnchor="middle"))

    d.add(Rect(310, 16, 135, 52, rx=4, ry=4, fillColor=colors.HexColor("#F3E8FF"), strokeColor=colors.HexColor("#7C3AED"), strokeWidth=1))
    d.add(String(377, 52, "compat_patch & wallets/", fontName="VN-Times-Bold", fontSize=9.5, textAnchor="middle", fillColor=colors.HexColor("#5B21B6")))
    d.add(String(377, 39, "OpenSSL 3.x + RIPEMD160", fontName="VN-Times", fontSize=8.5, textAnchor="middle"))
    d.add(String(377, 26, "Lưu trữ JSON & tests/ (7 tests)", fontName="VN-Times", fontSize=8.5, textAnchor="middle"))

    # Đường nối
    d.add(Line(117, 148, 117, 134, strokeColor=colors.HexColor("#475569"), strokeWidth=1))
    d.add(Line(342, 148, 342, 134, strokeColor=colors.HexColor("#475569"), strokeWidth=1))
    d.add(Line(82, 84, 82, 68, strokeColor=colors.HexColor("#475569"), strokeWidth=1))
    d.add(Line(229, 84, 229, 68, strokeColor=colors.HexColor("#475569"), strokeWidth=1))
    d.add(Line(377, 84, 377, 68, strokeColor=colors.HexColor("#475569"), strokeWidth=1))

    return d


def build_report():
    register_vietnamese_fonts()

    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2.2 * cm,
        bottomMargin=2.0 * cm,
        title="Báo cáo Thực hành Lab 02 - Ngôn ngữ Kịch bản Bitcoin (Bitcoin Script)",
        author="Nguyễn Duy Trường (23120182), Trần Nguyễn Nguyên (23120307), Nguyễn Phạm Trí Viễn (23120107)",
    )

    styles = getSampleStyleSheet()

    # Các style cho trang bìa (giống hệt trang 1 của Lab 01)
    cover_univ = ParagraphStyle(
        "CoverUniv",
        fontName="VN-Times-Bold",
        fontSize=13,
        leading=18.5,
        alignment=TA_CENTER,
        spaceAfter=2,
    )
    cover_title = ParagraphStyle(
        "CoverTitle",
        fontName="VN-Times-Bold",
        fontSize=21,
        leading=26,
        alignment=TA_CENTER,
        spaceBefore=10,
        spaceAfter=8,
    )
    cover_course = ParagraphStyle(
        "CoverCourse",
        fontName="VN-Times-Bold",
        fontSize=14,
        leading=18,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    cover_topic = ParagraphStyle(
        "CoverTopic",
        fontName="VN-Times-Bold",
        fontSize=13.5,
        leading=19,
        alignment=TA_CENTER,
        spaceAfter=16,
    )
    cover_label = ParagraphStyle(
        "CoverLabel",
        fontName="VN-Times",
        fontSize=12,
        leading=16,
        alignment=TA_LEFT,
        leftIndent=1.2 * cm,
        spaceAfter=6,
    )
    cover_date = ParagraphStyle(
        "CoverDate",
        fontName="VN-Times",
        fontSize=12,
        leading=16,
        alignment=TA_CENTER,
        spaceBefore=22,
    )

    # Style nội dung chuẩn 12pt theo đúng quy định Mục 7 của đề ("at most 15 pages, single page, 12pt font")
    body_style = ParagraphStyle(
        "Body12",
        fontName="VN-Times",
        fontSize=12,
        leading=17.5,
        alignment=TA_JUSTIFY,
        firstLineIndent=0.7 * cm,
        spaceAfter=7,
    )
    body_no_indent = ParagraphStyle(
        "BodyNoIndent12",
        parent=body_style,
        firstLineIndent=0,
    )
    bullet_style = ParagraphStyle(
        "Bullet12",
        fontName="VN-Times",
        fontSize=12,
        leading=17,
        alignment=TA_JUSTIFY,
        leftIndent=0.75 * cm,
        firstLineIndent=-0.4 * cm,
        spaceAfter=5,
    )
    caption_style = ParagraphStyle(
        "CaptionStyle",
        fontName="VN-Times-Italic",
        fontSize=10.5,
        leading=14,
        alignment=TA_CENTER,
        spaceBefore=4,
        spaceAfter=10,
    )

    h1_style = ParagraphStyle(
        "H1_Lab01",
        fontName="VN-Times-Bold",
        fontSize=15,
        leading=20,
        textColor=colors.HexColor("#1F4E79"),
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True,
    )
    h2_style = ParagraphStyle(
        "H2_Lab01",
        fontName="VN-Times-Bold",
        fontSize=13,
        leading=17.5,
        textColor=colors.HexColor("#2E75B6"),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True,
    )

    tbl_header = ParagraphStyle(
        "TblHeader",
        fontName="VN-Times-Bold",
        fontSize=10,
        leading=13.5,
        alignment=TA_LEFT,
    )
    tbl_cell = ParagraphStyle(
        "TblCell",
        fontName="VN-Times",
        fontSize=10,
        leading=13.5,
        alignment=TA_LEFT,
    )
    tree_style = ParagraphStyle(
        "TreeMono",
        fontName="VN-Mono",
        fontSize=9.8,
        leading=13.5,
        alignment=TA_LEFT,
    )

    story = []

    # =========================================================================
    # TRANG 1: TRANG BÌA (ĐỒNG BỘ 100% VỚI BÁO CÁO LAB 01)
    # =========================================================================
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", cover_univ))
    story.append(Paragraph("TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN", cover_univ))
    story.append(Paragraph("KHOA CÔNG NGHỆ THÔNG TIN", cover_univ))
    story.append(Paragraph("LỚP: 23_22", cover_univ))
    story.append(Paragraph("-----***-----", cover_univ))
    story.append(Spacer(1, 0.4 * cm))

    if os.path.exists(LOGO_PATH):
        logo_img = Image(LOGO_PATH, width=4.6 * cm, height=4.5 * cm)
        logo_img.hAlign = "CENTER"
        story.append(logo_img)
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("BÁO CÁO THỰC HÀNH", cover_title))
    story.append(Paragraph("MÔN BLOCKCHAIN VÀ ỨNG DỤNG", cover_course))
    story.append(
        Paragraph(
            "<u>NỘI DUNG:</u> TÌM HIỂU NGÔN NGỮ KỊCH BẢN BITCOIN<br/>"
            "(UNDERSTANDING BITCOIN’S SCRIPTING LANGUAGE:<br/>"
            "GIAO DỊCH P2PKH VÀ ĐA CHỮ KÝ P2SH 2-OF-2 MULTISIG)",
            cover_topic,
        )
    )

    story.append(Paragraph("Sinh viên thực hiện", cover_label))

    team_rows = [
        [
            Paragraph("<b>STT</b>", tbl_header),
            Paragraph("<b>Họ và tên</b>", tbl_header),
            Paragraph("<b>MSSV</b>", tbl_header),
            Paragraph("<b>Công việc chính</b>", tbl_header),
        ],
        [
            Paragraph("1", tbl_cell),
            Paragraph("Nguyễn Duy Trường", tbl_cell),
            Paragraph("23120182", tbl_cell),
            Paragraph(
                "Task 1 (Khóa & chi tiêu P2PKH), lõi tạo giao dịch & ký số ECDSA (tx_helpers, compat_patch); viết báo cáo",
                tbl_cell,
            ),
        ],
        [
            Paragraph("2", tbl_cell),
            Paragraph("Trần Nguyễn Nguyên", tbl_cell),
            Paragraph("23120307", tbl_cell),
            Paragraph(
                "Task 2 (Kịch bản đa chữ ký 2-of-2 P2SH Multisig, redeemScript, đồng ký khóa kép); phân tích bảo mật Task 3",
                tbl_cell,
            ),
        ],
        [
            Paragraph("3", tbl_cell),
            Paragraph("Nguyễn Phạm Trí Viễn", tbl_cell),
            Paragraph("23120107", tbl_cell),
            Paragraph(
                "Tích hợp API Testnet3/Testnet4 (api_client, CLI runner) và bộ kiểm thử trình thông dịch Stack (VerifyScript)",
                tbl_cell,
            ),
        ],
    ]
    team_table = Table(team_rows, colWidths=[1.3 * cm, 4.3 * cm, 2.3 * cm, 8.7 * cm])
    team_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(team_table)
    story.append(Paragraph("TP.HCM, 02/12/2026", cover_date))
    story.append(PageBreak())

    # =========================================================================
    # TRANG 2: 1. CẤU TRÚC DỰ ÁN & 2. GIỚI THIỆU / QUYẾT ĐỊNH THIẾT KẾ
    # =========================================================================
    story.append(Paragraph("1. Cấu trúc dự án", h1_style))
    story.append(
        Paragraph(
            "Tuân thủ nghiêm ngặt quy định nộp bài tại Mục 7 của đề (đóng gói thư mục nhóm gồm thư mục "
            "<b>Code</b> chứa toàn bộ mã nguồn dự án và file báo cáo <b>Report.pdf</b> không chèn mã nguồn), "
            "cấu trúc tổ chức của dự án được thiết kế tách bạch theo từng tầng chức năng như sau:",
            body_style,
        )
    )

    tree_lines = (
        "Lab02_23120182_23120107_23120307 /\n"
        "├── Report.pdf                        báo cáo kỹ thuật (<= 15 trang, 12pt)\n"
        "└── Code/\n"
        "    ├── README.md                     hướng dẫn cài đặt, chạy & gọi test\n"
        "    ├── requirements.txt              thư viện (python-bitcoinlib, requests)\n"
        "    ├── config.py                     tham số Testnet3/Testnet4, API, phí\n"
        "    ├── run_lab02_cli.py              entry point duy nhất điều phối Lab 02\n"
        "    ├── utils/\n"
        "    │   ├── __init__.py               nạp bản vá OpenSSL & SelectParams\n"
        "    │   ├── compat_patch.py           định vị libcrypto DLL & RIPEMD-160\n"
        "    │   ├── tx_helpers.py             create_txin/txout, ký số & VerifyScript\n"
        "    │   └── api_client.py             fetch_utxos & broadcast_tx qua REST API\n"
        "    ├── task1_p2pkh/\n"
        "    │   ├── create_p2pkh.py           Task 1.1: sinh khóa & địa chỉ P2PKH\n"
        "    │   └── spend_p2pkh.py            Task 1.2: mở khóa & chi tiêu P2PKH\n"
        "    ├── task2_multisig/\n"
        "    │   ├── create_multisig.py        Task 2.1: tạo redeemScript & P2SH 2-of-2\n"
        "    │   └── spend_multisig.py         Task 2.2: đồng ký 2 khóa & chi tiêu P2SH\n"
        "    ├── wallets/\n"
        "    │   ├── p2pkh_wallet.json         lưu trữ bền vững khóa & địa chỉ P2PKH\n"
        "    │   └── multisig_wallet.json      lưu trữ 2 khóa, redeemScript & P2SH\n"
        "    └── tests/\n"
        "        └── test_script_execution.py  (7 test) kiểm thử máy ảo VerifyScript"
    ).replace("\n", "<br/>").replace(" ", "&nbsp;")

    tree_box = Table([[Paragraph(tree_lines, tree_style)]], colWidths=[16.6 * cm])
    tree_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(tree_box)
    story.append(Spacer(1, 8))

    story.append(Paragraph("2. Giới thiệu và các ghi chú thiết kế chính", h1_style))
    story.append(
        Paragraph(
            "<b>Mục đích:</b> Xây dựng hệ thống hoàn chỉnh cho phép khởi tạo khóa mật mã đường cong elliptic "
            "secp256k1, thiết lập kịch bản khóa quỹ (<i>locking script / scriptPubKey</i>) và kịch bản mở khóa "
            "(<i>unlocking script / scriptSig</i>) trên mạng thử nghiệm Bitcoin Testnet cho hai mô hình giao dịch "
            "cốt lõi: <b>Pay-to-Public-Key-Hash (P2PKH)</b> ở Task 1 và <b>Pay-to-Script-Hash (P2SH) 2-of-2 "
            "Multisignature</b> ở Task 2, đồng thời phân tích chuyên sâu cơ chế thực thi trên ngăn xếp (Stack) "
            "và các hệ quả bảo mật ở Task 3.",
            body_style,
        )
    )
    story.append(Paragraph("<b>Các quyết định thiết kế và ghi chú hiện thực chính:</b>", body_no_indent))

    decisions_rows = [
        [
            Paragraph("<b>Vấn đề kỹ thuật</b>", tbl_header),
            Paragraph("<b>Lựa chọn thiết kế và lý do</b>", tbl_header),
        ],
        [
            Paragraph("Chuẩn hóa giao diện hàm theo đề bài", tbl_cell),
            Paragraph(
                "Đề bài sử dụng bốn hàm trừu tượng để minh họa luồng tạo và gửi giao dịch gồm "
                "<i>create_txin</i>, <i>create_txout</i>, <i>create_signed_transaction</i> và <i>broadcast_tx</i>. "
                "Nhóm hiện thực đầy đủ bốn hàm này trong tầng <i>utils/</i> với chữ ký hàm tương thích hoàn toàn "
                "cho cả P2PKH (3 tham số) và 2-of-2 P2SH Multisig (4 tham số, nhận thêm <i>redeem_script</i>).",
                tbl_cell,
            ),
        ],
        [
            Paragraph("Nối chuỗi giao dịch (Transaction Chaining)", tbl_cell),
            Paragraph(
                "Các vòi nhận coin thử nghiệm (Testnet Faucet) giới hạn tần suất cấp phát. Hệ thống được thiết kế "
                "để sau khi nhận Faucet vào địa chỉ P2PKH (Task 1), giao dịch chi tiêu của Task 1 sẽ chuyển trực tiếp "
                "số dư đó vào địa chỉ P2SH 2-of-2 Multisig của Task 2, rồi Task 2 tiếp tục chi tiêu quay về P2PKH. "
                "Nhờ vậy, chỉ cần 1 lần nạp Faucet duy nhất để hoàn tất thực nghiệm cả hai Task trên mạng thật.",
                tbl_cell,
            ),
        ],
        [
            Paragraph("Hỗ trợ chế độ kép (Dual-Mode CLI)", tbl_cell),
            Paragraph(
                "Bên cạnh việc tự sinh khóa ngẫu nhiên 32 byte từ nguồn entropy hệ điều hành theo mã mẫu mục 4.3 & 5.3, "
                "các script còn nhận tham số dòng lệnh tùy chọn (cặp khóa công khai có sẵn hoặc địa chỉ đích bất kỳ) "
                "để đáp ứng linh hoạt yêu cầu ở mục 4.2 và 5.2 khi giảng viên cung cấp tham số trực tiếp lúc chấm bài.",
                tbl_cell,
            ),
        ],
        [
            Paragraph("Kiểm chứng máy ảo cục bộ trước khi gửi", tbl_cell),
            Paragraph(
                "Mọi giao dịch sau khi ký đều được đưa qua trình thông dịch <i>VerifyScript</i> với cờ đồng thuận "
                "<i>SCRIPT_VERIFY_P2SH</i> ngay tại máy cục bộ. Nếu chữ ký sai, thiếu phần tử giả <i>OP_0</i> hoặc "
                "sai băm kịch bản, hệ thống lập tức phát hiện trước khi gọi HTTP POST lên mạng Testnet.",
                tbl_cell,
            ),
        ],
        [
            Paragraph("Tương thích song song Testnet3 & Testnet4", tbl_cell),
            Paragraph(
                "Do địa chỉ P2PKH (tiền tố m/n) và P2SH (tiền tố 2) dùng chung byte phiên bản trên cả Testnet3 và "
                "Testnet4, module <i>api_client.py</i> tự động truy vấn UTXO và phát tán giao dịch qua REST API của "
                "cả hai mạng (Mempool.space và Blockstream.info), loại bỏ rủi ro tắc nghẽn một mạng đơn lẻ.",
                tbl_cell,
            ),
        ],
    ]
    dec_table = Table(decisions_rows, colWidths=[4.2 * cm, 12.4 * cm], repeatRows=1)
    dec_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(dec_table)

    # =========================================================================
    # 3. THIẾT KẾ HỆ THỐNG VÀ MÔ TẢ LUỒNG HOẠT ĐỘNG
    # =========================================================================
    story.append(Paragraph("3. Thiết kế hệ thống và mô tả luồng hoạt động", h1_style))
    story.append(Paragraph("3.1. Sơ đồ kiến trúc module", h2_style))
    story.append(
        Paragraph(
            "Hệ thống được chia thành ba tầng độc lập: tầng điều phối giao diện dòng lệnh (<i>run_lab02_cli.py</i>), "
            "tầng nghiệp vụ kịch bản theo từng bài tập (<i>task1_p2pkh/</i> và <i>task2_multisig/</i>), và tầng "
            "dịch vụ cốt lõi (<i>utils/</i>, <i>wallets/</i>, <i>tests/</i>). Các khóa sinh ra đều được lưu trữ "
            "bền vững vào tệp JSON kèm theo cả định dạng byte gốc (32-byte hex) và định dạng WIF (Wallet Import Format) "
            "để đảm bảo không bao giờ mất quyền kiểm soát UTXO sau khi đã nạp coin từ Faucet.",
            body_style,
        )
    )

    story.append(
        KeepTogether(
            [
                build_module_architecture_diagram(),
                Paragraph(
                    "Hình 1: Kiến trúc các module và luồng phụ thuộc trong hệ thống Lab 02.",
                    caption_style,
                ),
            ]
        )
    )

    story.append(Paragraph("3.2. Mô hình UTXO và cơ chế thực thi của máy ảo Bitcoin Script", h2_style))
    story.append(
        Paragraph(
            "Khác với mô hình số dư tài khoản (Account-based), Bitcoin quản lý quyền sở hữu thông qua các "
            "Đầu ra Giao dịch Chưa Chi tiêu (<b>UTXO - Unspent Transaction Output</b>). Mỗi UTXO chứa một mệnh giá "
            "tính bằng satoshi (1 BTC = 10<super>8</super> satoshis) đi kèm một kịch bản khóa gọi là "
            "<b>scriptPubKey</b>. Để chi tiêu một UTXO, giao dịch mới phải khai báo một đầu vào (<b>TxIn</b>) "
            "tham chiếu tới mã băm giao dịch trước đó (<b>TXID</b>, biểu diễn ở dạng 32 byte Little-Endian) và "
            "chỉ số thứ tự của đầu ra (<b>vout</b>), đồng thời cung cấp kịch bản mở khóa gọi là <b>scriptSig</b>.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "Khi một nút mạng (node) xác thực giao dịch, nó nối <i>scriptSig</i> phía trước <i>scriptPubKey</i> "
            "và thực thi tuần tự từng chỉ thị (Opcode) từ trái sang phải trên một cấu trúc dữ liệu Ngăn xếp "
            "(LIFO Stack). Giao dịch được công nhận là hợp lệ khi và chỉ khi quá trình thực thi không vi phạm "
            "bất kỳ lệnh kiểm tra nào (như <i>OP_EQUALVERIFY</i>) và sau khi kết thúc, phần tử nằm trên đỉnh "
            "ngăn xếp có giá trị logic khác không (<b>True / 0x01</b>).",
            body_style,
        )
    )

    story.append(Paragraph("3.3. Luồng hoạt động chi tiết Task 1: Giao dịch P2PKH", h2_style))
    story.append(
        Paragraph(
            "Trong Task 1, nhóm xây dựng quy trình khóa và mở khóa quỹ bằng kịch bản <b>Pay-to-Public-Key-Hash "
            "(P2PKH)</b> qua 3 giai đoạn nối tiếp:",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>1. Sinh khóa và suy diễn địa chỉ P2PKH:</b> Module <i>create_p2pkh.py</i> lấy 32 byte ngẫu nhiên "
            "mật mã học để khởi tạo khóa bí mật <i>private_key</i>. Từ khóa bí mật, hệ thống nhân điểm sinh G trên "
            "đường cong <i>secp256k1</i> để thu được khóa công khai nén 33 byte (<i>public_key</i>, bắt đầu bằng byte "
            "0x02 hoặc 0x03). Tiếp theo, khóa công khai được băm qua hàm kép <b>HASH160(pubKey) = "
            "RIPEMD160(SHA256(pubKey))</b> tạo ra định danh 20 byte (<i>pubKeyHash</i>), sau đó ghép với byte phiên bản "
            "Testnet (0x6F) và mã hóa Base58Check để tạo địa chỉ P2PKH bắt đầu bằng ký tự 'm' hoặc 'n'.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "<b>2. Khóa quỹ (Locking Funds):</b> Khi gửi Testnet BTC tới địa chỉ P2PKH này, mạng lưới tạo ra một "
            "UTXO mang kịch bản khóa gồm 25 byte: <i>OP_DUP OP_HASH160 &lt;20-byte pubKeyHash&gt; OP_EQUALVERIFY "
            "OP_CHECKSIG</i>.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "<b>3. Ký số và mở khóa quỹ (Spending Funds):</b> Module <i>spend_p2pkh.py</i> truy vấn UTXO của địa chỉ, "
            "khởi tạo cấu trúc giao dịch chưa ký, tính giá trị băm thông điệp <i>SignatureHash</i> theo cờ "
            "<i>SIGHASH_ALL (0x01)</i> (ký toàn bộ các đầu vào và đầu ra), dùng khóa bí mật tạo chữ ký ECDSA theo "
            "chuẩn mã hóa DER, ghép thêm 1 byte cờ <i>SIGHASH_ALL</i> ở cuối, rồi đóng gói kịch bản mở khóa "
            "<i>scriptSig = &lt;sig&gt; &lt;pubKey&gt;</i>. Bảng dưới đây mô tả chi tiết từng bước biến đổi của "
            "Ngăn xếp (Stack) khi xác thực giao dịch P2PKH:",
            bullet_style,
        )
    )

    p2pkh_rows = [
        [
            Paragraph("<b>Bước</b>", tbl_header),
            Paragraph("<b>Chỉ thị / Dữ liệu</b>", tbl_header),
            Paragraph("<b>Trạng thái Stack (Đỉnh ở bên phải)</b>", tbl_header),
            Paragraph("<b>Giải thích tác vụ trên Stack</b>", tbl_header),
        ],
        [
            Paragraph("1", tbl_cell),
            Paragraph("&lt;sig&gt;", tbl_cell),
            Paragraph("[ &lt;sig&gt; ]", tbl_cell),
            Paragraph("Đẩy chữ ký ECDSA (kèm byte SIGHASH_ALL) từ scriptSig vào stack.", tbl_cell),
        ],
        [
            Paragraph("2", tbl_cell),
            Paragraph("&lt;pubKey&gt;", tbl_cell),
            Paragraph("[ &lt;sig&gt;, &lt;pubKey&gt; ]", tbl_cell),
            Paragraph("Đẩy khóa công khai nén 33 byte từ scriptSig lên đỉnh stack.", tbl_cell),
        ],
        [
            Paragraph("3", tbl_cell),
            Paragraph("OP_DUP (0x76)", tbl_cell),
            Paragraph("[ &lt;sig&gt;, &lt;pubKey&gt;, &lt;pubKey&gt; ]", tbl_cell),
            Paragraph("Nhân bản phần tử ở đỉnh stack (&lt;pubKey&gt;).", tbl_cell),
        ],
        [
            Paragraph("4", tbl_cell),
            Paragraph("OP_HASH160 (0xA9)", tbl_cell),
            Paragraph("[ &lt;sig&gt;, &lt;pubKey&gt;, &lt;hash160_A&gt; ]", tbl_cell),
            Paragraph("Lấy phần tử đỉnh, băm SHA-256 rồi RIPEMD-160, đẩy kết quả 20 byte.", tbl_cell),
        ],
        [
            Paragraph("5", tbl_cell),
            Paragraph("&lt;pubKeyHash&gt;", tbl_cell),
            Paragraph("[ &lt;sig&gt;, &lt;pubKey&gt;, &lt;hash160_A&gt;, &lt;pubKeyHash&gt; ]", tbl_cell),
            Paragraph("Đẩy mã băm khóa công khai 20 byte đang khóa trong scriptPubKey vào stack.", tbl_cell),
        ],
        [
            Paragraph("6", tbl_cell),
            Paragraph("OP_EQUALVERIFY (0x88)", tbl_cell),
            Paragraph("[ &lt;sig&gt;, &lt;pubKey&gt; ]", tbl_cell),
            Paragraph("Lấy 2 mã băm trên đỉnh ra so sánh; nếu trùng nhau thì tiếp tục, nếu khác thì hủy ngay.", tbl_cell),
        ],
        [
            Paragraph("7", tbl_cell),
            Paragraph("OP_CHECKSIG (0xAC)", tbl_cell),
            Paragraph("[ True (0x01) ]", tbl_cell),
            Paragraph("Kiểm tra chữ ký &lt;sig&gt; với &lt;pubKey&gt; trên SIGHASH của giao dịch; đẩy True nếu hợp lệ.", tbl_cell),
        ],
    ]
    p2pkh_tbl = Table(p2pkh_rows, colWidths=[1.3 * cm, 4.1 * cm, 5.4 * cm, 5.8 * cm], repeatRows=1)
    p2pkh_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(p2pkh_tbl)
    story.append(Spacer(1, 8))

    story.append(Paragraph("3.4. Luồng hoạt động chi tiết Task 2: Đa chữ ký 2-of-2 qua P2SH", h2_style))
    story.append(
        Paragraph(
            "Ở Task 2, hệ thống triển khai kịch bản đa chữ ký yêu cầu đồng thuận của cả 2 khóa bí mật độc lập "
            "(<b>2-of-2 Multisignature</b>) được gói bên trong chuẩn <b>Pay-to-Script-Hash (P2SH - BIP 16)</b>:",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>1. Thiết lập Redeem Script và Địa chỉ P2SH:</b> Module <i>create_multisig.py</i> sinh hai khóa bí mật "
            "độc lập <i>private_key1</i> và <i>private_key2</i>, suy diễn hai khóa công khai 33 byte tương ứng, và "
            "đóng gói kịch bản chuộc (<b>redeemScript</b>, dài 71 byte) theo cấu trúc chuẩn BIP-11: "
            "<i>OP_2 &lt;public_key1&gt; &lt;public_key2&gt; OP_2 OP_CHECKMULTISIG</i>. Thay vì đưa toàn bộ 71 byte "
            "này vào đầu ra giao dịch của người gửi, hệ thống lấy mã băm 20 byte <i>scriptHash = HASH160(redeemScript)</i> "
            "và mã hóa với byte phiên bản Testnet P2SH (0xC4) để tạo ra địa chỉ Multisig bắt đầu bằng chữ số '2'. "
            "Kịch bản khóa trên UTXO khi đó cực kỳ ngắn gọn (23 byte): <i>OP_HASH160 &lt;20-byte scriptHash&gt; OP_EQUAL</i>.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "<b>2. Đồng ký hai khóa và giải quyết lỗi lịch sử của OP_CHECKMULTISIG:</b> Khi chi tiêu UTXO từ địa chỉ "
            "P2SH, module <i>spend_multisig.py</i> phải tính giá trị băm <i>SignatureHash</i> trên chính nội dung của "
            "<i>redeemScript</i> (chứ không phải trên lớp vỏ <i>OP_HASH160</i> bên ngoài). Cả hai khóa bí mật lần lượt "
            "ký lên <i>SignatureHash</i> này tạo ra <i>sig1</i> và <i>sig2</i> theo đúng thứ tự xuất hiện của "
            "<i>public_key1</i> và <i>public_key2</i>. Đặc biệt, do một lỗi lập trình lịch sử trong mã nguồn Bitcoin Core "
            "khiến chỉ thị <i>OP_CHECKMULTISIG</i> luôn lấy thừa (pop) thêm 1 phần tử không sử dụng khỏi ngăn xếp, "
            "kịch bản mở khóa bắt buộc phải chèn chỉ thị rỗng <b>OP_0 (0x00)</b> ở đầu: "
            "<i>scriptSig = OP_0 &lt;sig1&gt; &lt;sig2&gt; &lt;redeemScript&gt;</i>.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "Quá trình xác thực P2SH 2-of-2 diễn ra qua 2 pha liên tiếp trên ngăn xếp như trình bày dưới đây:",
            body_no_indent,
        )
    )

    p2sh_rows = [
        [
            Paragraph("<b>Pha / Bước</b>", tbl_header),
            Paragraph("<b>Chỉ thị thực thi</b>", tbl_header),
            Paragraph("<b>Trạng thái Stack (Đỉnh ở bên phải)</b>", tbl_header),
            Paragraph("<b>Giải thích tác vụ xác thực hai pha</b>", tbl_header),
        ],
        [
            Paragraph("Pha 1.1", tbl_cell),
            Paragraph("Nạp scriptSig", tbl_cell),
            Paragraph("[ OP_0, &lt;sig1&gt;, &lt;sig2&gt;, &lt;redeemScript&gt; ]", tbl_cell),
            Paragraph("Đẩy phần tử giả OP_0, hai chữ ký và chuỗi byte redeemScript vào stack.", tbl_cell),
        ],
        [
            Paragraph("Pha 1.2", tbl_cell),
            Paragraph("OP_HASH160", tbl_cell),
            Paragraph("[ OP_0, &lt;sig1&gt;, &lt;sig2&gt;, &lt;hash160_R&gt; ]", tbl_cell),
            Paragraph("Lưu bản sao stack; băm HASH160 phần tử đỉnh (&lt;redeemScript&gt;).", tbl_cell),
        ],
        [
            Paragraph("Pha 1.3", tbl_cell),
            Paragraph("&lt;scriptHash&gt; OP_EQUAL", tbl_cell),
            Paragraph("[ True ] -> Khôi phục stack: [ OP_0, &lt;sig1&gt;, &lt;sig2&gt; ]", tbl_cell),
            Paragraph("So khớp mã băm của redeemScript với scriptPubKey; nếu khớp, giải tuần tự hóa redeemScript để chạy Pha 2.", tbl_cell),
        ],
        [
            Paragraph("Pha 2.1", tbl_cell),
            Paragraph("OP_2 &lt;pub1&gt; &lt;pub2&gt; OP_2", tbl_cell),
            Paragraph("[ OP_0, &lt;sig1&gt;, &lt;sig2&gt;, 2, &lt;pub1&gt;, &lt;pub2&gt;, 2 ]", tbl_cell),
            Paragraph("Thực thi phần thân redeemScript: đẩy ngưỡng M=2, hai khóa công khai và tổng số khóa N=2.", tbl_cell),
        ],
        [
            Paragraph("Pha 2.2", tbl_cell),
            Paragraph("OP_CHECKMULTISIG", tbl_cell),
            Paragraph("[ True (0x01) ]", tbl_cell),
            Paragraph("Lấy N=2 khóa công khai, lấy M=2 chữ ký, lấy bỏ phần tử dư OP_0; kiểm tra tuần tự sig1 với pub1 và sig2 với pub2.", tbl_cell),
        ],
    ]
    p2sh_tbl = Table(p2sh_rows, colWidths=[1.7 * cm, 4.0 * cm, 5.3 * cm, 5.6 * cm], repeatRows=1)
    p2sh_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(p2sh_tbl)
    story.append(Spacer(1, 8))

    # =========================================================================
    # 4. PHÂN TÍCH VÀ PHẢN BIỆN CHUYÊN SÂU (TASK 3: ANALYSIS & REFLECTION)
    # =========================================================================
    story.append(Paragraph("4. Phân tích và đánh giá ngôn ngữ Bitcoin Script (Task 3)", h1_style))

    story.append(Paragraph("4.1. Ưu điểm cốt lõi của Bitcoin Script", h2_style))
    adv_items = [
        "<b>1. Tính dừng tất định nhờ chủ đích phi Turing-complete:</b> Bitcoin Script hoàn toàn loại bỏ các cấu trúc vòng lặp (loops), đệ quy và lệnh nhảy ngược (backward jumps). Mọi kịch bản đều có độ phức tạp thời gian thực thi bị chặn trên nghiêm ngặt bởi tổng số lượng chỉ thị (tối đa 201 opcodes mỗi kịch bản). Thiết kế này giải quyết triệt để Bài toán Dừng (Halting Problem), giúp các nút mạng xác thực giao dịch mà không bao giờ bị tấn công từ chối dịch vụ (DoS) bởi vòng lặp vô hạn và không cần cơ chế đếm nhiên liệu (Gas) phức tạp như máy ảo EVM.",
        "<b>2. Xác thực phi trạng thái (Stateless Verification) và an toàn đồng thời:</b> Mỗi kịch bản khóa UTXO chỉ phụ thuộc duy nhất vào dữ liệu cục bộ được cung cấp trong <i>scriptSig</i> và các trường cố định của giao dịch hiện tại. Do không đọc/ghi vào một biến trạng thái toàn cục dùng chung, Bitcoin Script miễn nhiễm hoàn toàn với các lỗ hổng tái nhập (Re-entrancy attacks) hoặc tranh chấp thứ tự giao dịch (MEV/front-running state corruption).",
        "<b>3. Khả năng tổ hợp điều kiện chi tiêu linh hoạt:</b> Nhờ kết hợp các nhóm chỉ thị thao tác ngăn xếp, băm mật mã (<i>OP_HASH160, OP_SHA256</i>), kiểm tra chữ ký đơn/đa phương (<i>OP_CHECKSIG, OP_CHECKMULTISIG</i>) và khóa thời gian (<i>OP_CHECKLOCKTIMEVERIFY - BIP 65, OP_CHECKSEQUENCEVERIFY - BIP 112</i>), nhà phát triển có thể xây dựng các hợp đồng thông minh tài chính có độ bảo mật cao như ví đa chữ ký, kênh thanh toán Lightning Network, và hoán đổi nguyên tử xuyên chuỗi (Hash Time-Locked Contracts - HTLC).",
        "<b>4. Che giấu độ phức tạp và chuyển dịch chi phí nhờ P2SH:</b> Với cơ chế Pay-to-Script-Hash ở Task 2, người gửi tiền không cần biết bên nhận đang sử dụng điều kiện bảo mật phức tạp thế nào (ví đơn, 2-of-2 hay 3-of-5 kèm khóa thời gian); họ chỉ cần chuyển tới một địa chỉ băm 20 byte cố định. Toàn bộ kích thước lưu trữ của <i>redeemScript</i> được chuyển sang cho người nhận chịu phí khi thực hiện giao dịch mở khóa.",
    ]
    for item in adv_items:
        story.append(Paragraph(f"• {item}", bullet_style))

    story.append(Paragraph("4.2. Hạn chế và giới hạn của Bitcoin Script", h2_style))
    lim_items = [
        "<b>1. Thiếu khả năng kiểm soát đầu ra tiếp theo (Lack of Covenants / Introspection):</b> Các chỉ thị truyền thống của Bitcoin Script chỉ trả lời câu hỏi <i>“Ai có quyền mở khóa UTXO đầu vào này?”</i> chứ không thể kiểm tra cấu trúc hay giới hạn địa chỉ nhận của các UTXO đầu ra mới (trừ khi toàn bộ giao dịch đã được đồng ký trước ngoại tuyến).",
        "<b>2. Chi phí kích thước giao dịch và rò rỉ quyền riêng tư trong P2SH Multisig:</b> Khi chi tiêu một UTXO P2SH đa chữ ký, toàn bộ nội dung <i>redeemScript</i> (chứa tất cả N khóa công khai và ngưỡng M-of-N) cùng M chữ ký ECDSA phải được công khai nguyên văn trên chuỗi khối. Trong thực nghiệm của nhóm trên Testnet3, giao dịch mở khóa 2-of-2 P2SH có kích thước <b>304 bytes</b> (với <i>scriptSig</i> chiếm 219 bytes), lớn hơn <b>60,8%</b> so với giao dịch P2PKH (<b>189 bytes</b>, <i>scriptSig</i> 106 bytes). Điều này vừa làm tăng phí giao dịch, vừa tiết lộ cho bên thứ ba biết địa chỉ đó thuộc mô hình quản trị đồng ký 2-of-2.",
        "<b>3. Giới hạn kiểu dữ liệu và các chỉ thị bị vô hiệu hóa:</b> Các phép toán số học trên ngăn xếp chỉ hỗ trợ số nguyên có dấu 32-bit (4 byte), trong khi nhiều chỉ thị nối chuỗi hoặc thao tác bit (như <i>OP_CAT, OP_MUL</i>) đã bị Satoshi Nakamoto vô hiệu hóa từ sớm để ngăn chặn lỗ hổng tràn bộ nhớ.",
    ]
    for item in lim_items:
        story.append(Paragraph(f"• {item}", bullet_style))

    story.append(Paragraph("4.3. So sánh bảo mật và ứng dụng thực tế: P2PKH vs. 2-of-2 P2SH Multisig", h2_style))
    cmp_rows = [
        [
            Paragraph("<b>Tiêu chí phân tích</b>", tbl_header),
            Paragraph("<b>Task 1: P2PKH (Đơn chữ ký)</b>", tbl_header),
            Paragraph("<b>Task 2: 2-of-2 P2SH Multisig (Đa chữ ký)</b>", tbl_header),
        ],
        [
            Paragraph("Kịch bản khóa (scriptPubKey)", tbl_cell),
            Paragraph("OP_DUP OP_HASH160 &lt;20B pubKeyHash&gt; OP_EQUALVERIFY OP_CHECKSIG (25 bytes)", tbl_cell),
            Paragraph("OP_HASH160 &lt;20B scriptHash&gt; OP_EQUAL (23 bytes)", tbl_cell),
        ],
        [
            Paragraph("Kịch bản mở khóa (scriptSig)", tbl_cell),
            Paragraph("&lt;sig&gt; &lt;pubKey&gt; (~106 bytes)", tbl_cell),
            Paragraph("OP_0 &lt;sig1&gt; &lt;sig2&gt; &lt;redeemScript&gt; (~219 bytes)", tbl_cell),
        ],
        [
            Paragraph("Điểm lỗi đơn (Single Point of Failure)", tbl_cell),
            Paragraph("<b>Có:</b> Mất hoặc lộ 1 khóa bí mật duy nhất đồng nghĩa với mất trắng toàn bộ quỹ.", tbl_cell),
            Paragraph("<b>Chống đánh cắp đơn lẻ:</b> Kẻ tấn công chiếm được 1 máy vẫn không thể rút tiền nếu thiếu chữ ký thứ hai.", tbl_cell),
        ],
        [
            Paragraph("Rủi ro khả dụng (Availability Risk)", tbl_cell),
            Paragraph("Chỉ cần sao lưu 1 khóa bí mật.", tbl_cell),
            Paragraph("Trong mô hình 2-of-2, nếu 1 trong 2 bên làm mất khóa mà không có bản sao lưu, quỹ sẽ bị khóa vĩnh viễn (nên thực tế thường kết hợp timelock dự phòng hoặc dùng 2-of-3).", tbl_cell),
        ],
        [
            Paragraph("Ứng dụng thực tế điển hình", tbl_cell),
            Paragraph("Ví cá nhân hàng ngày, thanh toán nhỏ lẻ cần phí thấp và tốc độ ký nhanh.", tbl_cell),
            Paragraph("(1) Ví bảo mật xác thực 2 nhân tố (2FA Wallet: Điện thoại + Máy chủ đồng ký); (2) Kênh thanh toán Lightning Network (anchor 2-of-2); (3) Quỹ đồng quản trị doanh nghiệp (CEO + CFO).", tbl_cell),
        ],
    ]
    cmp_tbl = Table(cmp_rows, colWidths=[3.8 * cm, 6.2 * cm, 6.6 * cm], repeatRows=1)
    cmp_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(cmp_tbl)
    story.append(Spacer(1, 8))

    # =========================================================================
    # 5. THÁCH THỨC KỸ THUẬT GẶP PHẢI VÀ CÁCH GIẢI QUYẾT
    # =========================================================================
    story.append(Paragraph("5. Thách thức gặp phải trong quá trình hiện thực và cách giải quyết", h1_style))

    hurdles = [
        "<b>1. Xung đột thư viện mật mã OpenSSL 3.x và thuật toán RIPEMD-160 trên Python hiện đại:</b> Thư viện <i>python-bitcoinlib</i> mặc định gọi hàm tìm kiếm thư viện động theo tên cũ của OpenSSL 1.0 (<i>libeay32</i> hoặc <i>ssl</i>) để nạp các hàm ký đường cong <i>secp256k1</i>, đồng thời gọi <i>hashlib.new('ripemd160')</i>. Trên môi trường Windows với Python 3.12+ / 3.14 đi kèm OpenSSL 3.x, tệp DLL được đổi tên thành <i>libcrypto-3-x64.dll</i> (hoặc <i>libcrypto-3.dll</i>) và thuật toán RIPEMD-160 bị tắt mặc định trong provider chuẩn, gây lỗi <i>TypeError</i> ngay khi nạp module. <b>Cách giải quyết:</b> Nhóm xây dựng module <i>utils/compat_patch.py</i> tự động quét và ánh xạ đường dẫn thực tế của <i>libcrypto-3*.dll</i> vào <i>ctypes.util.find_library</i>, đồng thời cài đặt hàm băm <i>RIPEMD-160</i> thuần Python tuân thủ đặc tả ISO/IEC 10118-3 làm phương án dự phòng tự động. Nhờ đó hệ thống chạy hoàn hảo trên mọi máy chấm bài mà không cần can thiệp cấu hình hệ điều hành.",
        "<b>2. Lỗi lấy dư phần tử ngăn xếp (Off-by-one Bug) của chỉ thị OP_CHECKMULTISIG:</b> Khi thử nghiệm ban đầu việc mở khóa P2SH 2-of-2 chỉ với <i>[sig1, sig2, redeemScript]</i>, trình thông dịch <i>VerifyScript</i> lập tức báo lỗi <i>ArgumentsInvalidError: OP_CHECKMULTISIG args invalid: missing dummy value</i>. <b>Cách giải quyết:</b> Nghiên cứu mã nguồn đánh giá kịch bản của Bitcoin Core và BIP-147 (NULLDUMMY), nhóm xác định <i>OP_CHECKMULTISIG</i> luôn pop thêm 1 phần tử dư sau khi lấy đủ M chữ ký. Nhóm đã chèn <i>OP_0</i> vào đầu <i>scriptSig</i> và viết bài kiểm thử chuyên biệt (Test 04) để chứng minh hành vi đồng thuận này.",
        "<b>3. Quy tắc thứ tự chữ ký nghiêm ngặt trong Multisig:</b> Chỉ thị <i>OP_CHECKMULTISIG</i> đối chiếu lần lượt từng chữ ký với từng khóa công khai theo một chiều duy nhất. Nếu đảo vị trí thành <i>[OP_0, sig2, sig1, redeemScript]</i> trong khi <i>redeemScript</i> khai báo <i>[pubKey1, pubKey2]</i>, lần kiểm tra <i>sig2</i> với <i>pubKey1</i> sẽ thất bại và làm hủy luôn khóa công khai đầu tiên, dẫn tới thiếu khóa cho <i>sig1</i>. <b>Cách giải quyết:</b> Cố định thứ tự ký đồng bộ chặt chẽ với danh sách khóa công khai trong <i>redeemScript</i> và kiểm chứng bằng Test 05.",
        "<b>4. Đảo ngược thứ tự byte của TXID (Big-Endian vs. Little-Endian) và quy tắc thế kịch bản SIGHASH:</b> Các trình khám phá khối (Block Explorers) hiển thị TXID theo thứ tự Big-Endian, nhưng cấu trúc <i>COutPoint</i> trong giao dịch nhị phân của Bitcoin yêu cầu 32 byte theo thứ tự đảo ngược Little-Endian. Ngoài ra, khi tính <i>SignatureHash</i> cho giao dịch P2SH (Task 2), tham số kịch bản truyền vào hàm băm phải là phần thân <i>redeemScript</i> bên trong chứ không phải <i>scriptPubKey</i> của địa chỉ P2SH. Nhóm đã chuẩn hóa việc chuyển đổi qua hàm <i>lx(txid)</i> và phân nhánh rõ ràng trong hàm <i>create_signed_transaction</i>.",
    ]
    for h in hurdles:
        story.append(Paragraph(f"• {h}", bullet_style))

    # =========================================================================
    # 6. KIỂM THỬ VÀ KẾT QUẢ THỰC NGHIỆM
    # =========================================================================
    story.append(Paragraph("6. Kiểm thử và kết quả thực nghiệm", h1_style))
    story.append(
        Paragraph(
            "Nhóm xây dựng bộ kiểm thử tự động trong <i>Code/tests/test_script_execution.py</i> kết hợp cùng "
            "kịch bản chạy thực tế qua <i>Code/run_lab02_cli.py</i> và phát tán giao dịch trực tiếp lên mạng "
            "<b>Bitcoin Testnet3</b> thông qua Mempool.space API. Toàn bộ các thông số mật mã, địa chỉ Testnet3 "
            "và các giao dịch thật của Task 1 và Task 2 đều vượt qua kiểm chứng <i>VerifyScript</i> và được mạng lưới "
            "Testnet3 chấp nhận:",
            body_style,
        )
    )

    exp_rows = [
        [
            Paragraph("<b>Hạng mục / Thông số</b>", tbl_header),
            Paragraph("<b>Giá trị thực nghiệm thu được trên Bitcoin Testnet3</b>", tbl_header),
        ],
        [
            Paragraph("Task 1 — Địa chỉ P2PKH Testnet3", tbl_cell),
            Paragraph("<b>mvmzuQy5r97xGVL4vXuvroQLpTufPHk9Pk</b><br/>PubKey (33B): 0213285663b3745135e12030cf158471e7865cda40f9d4291b0daeca32392829b4", tbl_cell),
        ],
        [
            Paragraph("Task 1 — Kịch bản khóa (scriptPubKey)", tbl_cell),
            Paragraph("Hex (25B): 76a914a7624dfb32679d93d96c2cd11c5201ad868e7c4188ac<br/>ASM: OP_DUP OP_HASH160 a7624dfb32679d93d96c2cd11c5201ad868e7c41 OP_EQUALVERIFY OP_CHECKSIG", tbl_cell),
        ],
        [
            Paragraph("Task 2 — Địa chỉ 2-of-2 P2SH Testnet3", tbl_cell),
            Paragraph("<b>2N2irSpHNVs6urLqpCsWGCZpWq7CXTFTh2E</b><br/>PubKey 1: 02023f5d97ea4e17fcf5e79d59c08e00141073e45c8486a994b623da39dce44d70<br/>PubKey 2: 025d857b9f52adea04840f9811e859fb0db3b1552a32f81fb5bb340ce16a37762e", tbl_cell),
        ],
        [
            Paragraph("Task 2 — Redeem Script & scriptPubKey", tbl_cell),
            Paragraph("Redeem Script Hex (71B): 522102023f5d...ce44d7021025d857b...37762e52ae<br/>P2SH scriptPubKey Hex (23B): a91467f2cbd1b4d4c35439e269c3f9847cbdb958da7f87", tbl_cell),
        ],
        [
            Paragraph("Nạp Faucet (Lock Funds Task 1 — Testnet3)", tbl_cell),
            Paragraph("TXID: 9eaac99a94f514c45e9a7a2edc554f2bb6a41fc3c422e69792cdffa45709ba3e (vout: 0)<br/>Giá trị: 180.732 satoshis -> mvmzuQy5r97xGVL4vXuvroQLpTufPHk9Pk", tbl_cell),
        ],
        [
            Paragraph("Giao dịch chi tiêu Task 1 (P2PKH -> P2SH 2-of-2, Testnet3)", tbl_cell),
            Paragraph("TXID: e5b3a4c185c862800b83be86c3016a3d8e56594db378036aeaf473840a6b4599<br/>Kích thước: 189 bytes (scriptSig: 106 bytes) | Phí: 300 satoshis | Chuyển 180.432 satoshis | VerifyScript & Broadcast Testnet3: <b>PASSED</b><br/>Explorer: https://mempool.space/testnet/tx/e5b3a4c185c862800b83be86c3016a3d8e56594db378036aeaf473840a6b4599", tbl_cell),
        ],
        [
            Paragraph("Giao dịch chi tiêu Task 2 (P2SH 2-of-2 -> P2PKH, Testnet3)", tbl_cell),
            Paragraph("TXID: 3ff38efb39aa3ef9983069347c369fe0b4f07a0038a3d759f0b52a12582a3f84<br/>Kích thước: 304 bytes (scriptSig: 219 bytes) | Phí: 450 satoshis | Chuyển 179.982 satoshis | VerifyScript (P2SH) & Broadcast Testnet3: <b>PASSED</b><br/>Explorer: https://mempool.space/testnet/tx/3ff38efb39aa3ef9983069347c369fe0b4f07a0038a3d759f0b52a12582a3f84", tbl_cell),
        ],
    ]
    exp_tbl = Table(exp_rows, colWidths=[4.8 * cm, 11.8 * cm], repeatRows=1)
    exp_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(exp_tbl)
    story.append(Spacer(1, 8))

    test_rows = [
        [
            Paragraph("<b>Mã Test</b>", tbl_header),
            Paragraph("<b>Kịch bản kiểm thử máy ảo Bitcoin Script</b>", tbl_header),
            Paragraph("<b>Kết quả kỳ vọng</b>", tbl_header),
            Paragraph("<b>Kết quả thực tế</b>", tbl_header),
        ],
        [
            Paragraph("Test 01", tbl_cell),
            Paragraph("Khóa và mở khóa P2PKH hợp lệ với đúng khóa bí mật của chủ sở hữu.", tbl_cell),
            Paragraph("VerifyScript thành công", tbl_cell),
            Paragraph("<b>OK (PASSED)</b>", tbl_cell),
        ],
        [
            Paragraph("Test 02", tbl_cell),
            Paragraph("Dùng khóa bí mật của kẻ tấn công (intruder) ký giao dịch mở khóa P2PKH.", tbl_cell),
            Paragraph("Bị chặn tại OP_EQUALVERIFY", tbl_cell),
            Paragraph("<b>OK (VerifyOpFailedError)</b>", tbl_cell),
        ],
        [
            Paragraph("Test 03", tbl_cell),
            Paragraph("Mở khóa P2SH 2-of-2 Multisig hợp lệ với OP_0, sig1, sig2 và redeemScript.", tbl_cell),
            Paragraph("VerifyScript P2SH thành công", tbl_cell),
            Paragraph("<b>OK (PASSED)</b>", tbl_cell),
        ],
        [
            Paragraph("Test 04", tbl_cell),
            Paragraph("Bỏ qua phần tử giả OP_0 ở đầu scriptSig trong giao dịch 2-of-2 Multisig.", tbl_cell),
            Paragraph("Bị từ chối do thiếu dummy value", tbl_cell),
            Paragraph("<b>OK (ArgumentsInvalidError)</b>", tbl_cell),
        ],
        [
            Paragraph("Test 05", tbl_cell),
            Paragraph("Đảo ngược thứ tự hai chữ ký [OP_0, sig2, sig1, redeemScript].", tbl_cell),
            Paragraph("OP_CHECKMULTISIG trả về False", tbl_cell),
            Paragraph("<b>OK (VerifyScriptError)</b>", tbl_cell),
        ],
        [
            Paragraph("Test 06", tbl_cell),
            Paragraph("Ký 2-of-2 Multisig với 1 chữ ký đúng và 1 chữ ký sai (intruder).", tbl_cell),
            Paragraph("Bị từ chối vì thiếu chữ ký thứ hai", tbl_cell),
            Paragraph("<b>OK (VerifyScriptError)</b>", tbl_cell),
        ],
        [
            Paragraph("Test 07", tbl_cell),
            Paragraph("Kiểm tra các hàm dựng script tường minh và verify_transaction_script.", tbl_cell),
            Paragraph("Khớp scriptPubKey, redeemScript và VerifyScript", tbl_cell),
            Paragraph("<b>OK (PASSED)</b>", tbl_cell),
        ],
    ]
    test_tbl = Table(test_rows, colWidths=[1.6 * cm, 6.2 * cm, 4.2 * cm, 4.6 * cm], repeatRows=1)
    test_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(test_tbl)
    story.append(Spacer(1, 8))

    # =========================================================================
    # 7. BÀI HỌC KINH NGHIỆM (LESSONS LEARNED)
    # =========================================================================
    story.append(Paragraph("7. Bài học kinh nghiệm (Lessons Learned)", h1_style))
    lessons = [
        "<b>Hiểu sâu bản chất lập trình ngăn xếp (Stack-based Programming) trong xác thực mật mã:</b> Thông qua việc tự tay lắp ghép từng chỉ thị <i>OP_DUP, OP_HASH160, OP_EQUALVERIFY, OP_CHECKSIG</i> và <i>OP_CHECKMULTISIG</i>, nhóm đã nắm vững cách Bitcoin biến mỗi đầu ra giao dịch thành một chương trình tự kiểm chứng phi trạng thái mà không cần vòng lặp hay biến toàn cục.",
        "<b>Thấu hiểu tính bất biến của quy tắc đồng thuận (Consensus Immutability):</b> Trải nghiệm thực tế với lỗi lấy dư phần tử của <i>OP_CHECKMULTISIG</i> (bắt buộc chèn <i>OP_0</i>) giúp nhóm nhận thức rõ vì sao trong một mạng lưới phi tập trung, ngay cả một lỗi cài đặt nhỏ từ thuở sơ khai cũng trở thành luật đồng thuận vĩnh viễn để bảo toàn tính tương thích ngược và tránh chia tách chuỗi (Hard Fork).",
        "<b>Kỹ năng thiết kế phần mềm tài chính an toàn (Defensive Blockchain Engineering):</b> Việc tích hợp bộ kiểm chứng kịch bản cục bộ (<i>VerifyScript</i>), tự động quản lý tiền thừa (<i>Change Output</i>) kết hợp ngưỡng chống rác (<i>Dust Threshold 546 satoshis</i>) và lưu trữ khóa bền vững giúp nhóm rèn luyện tư duy kiểm thử chặt chẽ trước khi phát tán bất kỳ giao dịch không thể đảo ngược nào lên mạng lưới.",
    ]
    for ls in lessons:
        story.append(Paragraph(f"• {ls}", bullet_style))

    # =========================================================================
    # 8. TÀI LIỆU THAM KHẢO (BOOKS & LINKS)
    # =========================================================================
    story.append(Paragraph("8. Tài liệu tham khảo và liên kết liên quan", h1_style))
    refs = [
        "[1] A. M. Antonopoulos, D. A. Harding. <i>Mastering Bitcoin: Programming the Open Blockchain</i> (3rd Edition). O'Reilly Media, 2023. (Chương 6: Transactions & Chương 7: Authorization and Authentication).",
        "[2] J. Song. <i>Programming Bitcoin: Learn How to Program Bitcoin from Scratch</i>. O'Reilly Media, 2019. (Chương 6: Script & Chương 8: Pay-to-Script-Hash).",
        "[3] A. Narayanan, J. Bonneau, E. Felten, A. Miller, S. Goldfeder. <i>Bitcoin and Cryptocurrency Technologies: A Comprehensive Introduction</i>. Princeton University Press, 2016. (Chương 3: Mechanics of Bitcoin).",
        "[4] G. Andresen. <i>BIP-0011: M-of-N Standard Transactions</i>, 2011. https://github.com/bitcoin/bips/blob/master/bip-0011.mediawiki",
        "[5] G. Andresen. <i>BIP-0016: Pay to Script Hash (P2SH)</i>, 2012. https://github.com/bitcoin/bips/blob/master/bip-0016.mediawiki",
        "[6] P. Wuille. <i>BIP-0147: Dealing with dummy stack element malleability (NULLDUMMY)</i>, 2016. https://github.com/bitcoin/bips/blob/master/bip-0147.mediawiki",
        "[7] Bitcoin Developer Reference — <i>Transactions and Script Opcodes</i>: https://developer.bitcoin.org/reference/transactions.html",
        "[8] Bitcoin Wiki — <i>Script Language Specification</i>: https://en.bitcoin.it/wiki/Script",
        "[9] P. Todd — <i>Thư viện python-bitcoinlib (Python3 interface to Bitcoin data structures and protocol)</i>: https://github.com/petertodd/python-bitcoinlib",
        "[10] Mempool.space Testnet Explorer & Esplora REST API: https://mempool.space/testnet/docs/api/rest",
        "[11] Blockstream Testnet Explorer & HTTP API: https://blockstream.info/testnet/",
    ]
    for r in refs:
        story.append(Paragraph(r, bullet_style))

    doc.build(story, onFirstPage=draw_first_page, onLaterPages=draw_later_pages)
    print(f"[SUCCESS] Generated Vietnamese Report.pdf matching Lab 01 style at: {OUTPUT_PDF}")


if __name__ == "__main__":
    build_report()
