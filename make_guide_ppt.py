from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank

BG = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x1A, 0x1A, 0x2E)
ACCENT = RGBColor(0x00, 0x6A, 0x4E)
GRAY = RGBColor(0x5A, 0x5A, 0x5A)
LIGHT_BG = RGBColor(0xF5, 0xF7, 0xFA)
BORDER = RGBColor(0xD0, 0xD5, 0xDD)
RED = RGBColor(0xC4, 0x3D, 0x3D)
CHECK_GREEN = RGBColor(0x00, 0x7A, 0x5A)

slide.background.fill.solid()
slide.background.fill.fore_color.rgb = BG


def add_text(slide, left, top, width, height, text, size=11, bold=False, color=DARK, align=PP_ALIGN.LEFT, font_name="Arial"):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return tf


def add_rect(slide, left, top, width, height, fill_color, border_color=None):
    shape = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(0.75)
    else:
        shape.line.fill.background()
    return shape


def add_multiline(slide, left, top, width, height, lines, size=10, color=DARK, line_spacing=1.3, font_name="Arial"):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, (text, is_bold, txt_color) in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = text
        p.font.size = Pt(size)
        p.font.bold = is_bold
        p.font.color.rgb = txt_color
        p.font.name = font_name
        p.space_after = Pt(2)
        p.line_spacing = Pt(size * line_spacing)
    return tf


# === 상단 헤더 바 ===
add_rect(slide, 0, 0, 13.33, 0.75, DARK)
add_text(slide, 0.5, 0.12, 8, 0.5, "Shopify 앱 권한(Scope) 설정 가이드", size=22, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
add_text(slide, 8.5, 0.18, 4.5, 0.4, "LX Pantos 260527  |  returnity-shop.myshopify.com", size=11, color=RGBColor(0xB0, 0xB8, 0xC4), align=PP_ALIGN.RIGHT)

# === 현재 상태 박스 ===
add_rect(slide, 0.4, 1.0, 3.8, 0.9, RGBColor(0xFE, 0xF3, 0xF2), RGBColor(0xE8, 0xC0, 0xBD))
add_multiline(slide, 0.55, 1.05, 3.5, 0.8, [
    ("현재 상태", True, RED),
    ("토큰 발급은 정상이나 access scope가 0개입니다.", False, DARK),
    ("scope 추가 → 버전 배포 → 권한 승인 3단계가 필요합니다.", False, GRAY),
], size=10)

# === STEP 1 ===
y1 = 2.15
add_rect(slide, 0.4, y1, 3.8, 2.9, LIGHT_BG, BORDER)
add_rect(slide, 0.4, y1, 3.8, 0.4, ACCENT)
add_text(slide, 0.55, y1 + 0.05, 3.5, 0.3, "STEP 1   Dev Dashboard — Scope 추가 + 버전 배포", size=11, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

add_multiline(slide, 0.55, y1 + 0.5, 3.5, 2.3, [
    ("1. partners.shopify.com 로그인", False, DARK),
    ("2. Apps → \"LX Pantos 260527\" 선택", False, DARK),
    ("3. 상단 Versions 탭 클릭", False, DARK),
    ("4. Create version 클릭", True, DARK),
    ("5. Access scopes 필드에서 필요한 권한 추가", True, ACCENT),
    ("   예: read_products, read_orders,", False, GRAY),
    ("   read_fulfillments, write_fulfillments 등", False, GRAY),
    ("6. 나머지 설정은 기존과 동일하게 유지", False, DARK),
    ("7. Release 버튼 클릭", True, ACCENT),
], size=10, line_spacing=1.35)

# === STEP 2 ===
x2 = 4.55
add_rect(slide, x2, y1, 4.2, 2.9, LIGHT_BG, BORDER)
add_rect(slide, x2, y1, 4.2, 0.4, ACCENT)
add_text(slide, x2 + 0.15, y1 + 0.05, 3.9, 0.3, "STEP 2   스토어 Admin — 권한 승인", size=11, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

add_multiline(slide, x2 + 0.15, y1 + 0.5, 3.9, 2.3, [
    ("※ 새 버전 배포만으로는 기존 스토어에 자동 반영되지 않음", True, RED),
    ("", False, DARK),
    ("1. returnity-shop.myshopify.com/admin 로그인", False, DARK),
    ("2. Settings → Apps and sales channels", False, DARK),
    ("3. \"LX Pantos 260527\" 찾기", False, DARK),
    ("4. \"Update permissions\" 알림 클릭", True, ACCENT),
    ("5. 새 scope 목록 확인 → Update 클릭", True, ACCENT),
    ("", False, DARK),
    ("알림이 안 보이는 경우:", False, GRAY),
    ("→ 앱 제거(Uninstall) 후 재설치(Install)", False, GRAY),
], size=10, line_spacing=1.35)

# === STEP 3 ===
x3 = 9.1
add_rect(slide, x3, y1, 3.85, 2.9, LIGHT_BG, BORDER)
add_rect(slide, x3, y1, 3.85, 0.4, ACCENT)
add_text(slide, x3 + 0.15, y1 + 0.05, 3.5, 0.3, "STEP 3   토큰 재발급 + 검증", size=11, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

add_multiline(slide, x3 + 0.15, y1 + 0.5, 3.5, 2.3, [
    ("권한 승인 완료 후:", False, DARK),
    ("", False, DARK),
    ("1. 토큰 재발급 요청", True, DARK),
    ("   (기존 토큰에는 새 scope 미반영)", False, GRAY),
    ("2. 발급 응답의 scope 필드 확인", False, DARK),
    ("3. GraphQL로 accessScopes 조회", False, DARK),
    ("4. 필요한 scope가 모두 표시되면 완료", True, ACCENT),
    ("", False, DARK),
    ("발급 엔드포인트:", False, GRAY),
    ("POST /admin/oauth/access_token", False, GRAY),
    ("grant_type=client_credentials", False, GRAY),
], size=10, line_spacing=1.35)

# === 하단 체크리스트 ===
y_ck = 5.3
add_rect(slide, 0.4, y_ck, 12.55, 1.05, RGBColor(0xF0, 0xF9, 0xF6), RGBColor(0xB8, 0xDB, 0xD0))
add_text(slide, 0.55, y_ck + 0.08, 2, 0.3, "체크리스트", size=12, bold=True, color=ACCENT)
add_multiline(slide, 0.55, y_ck + 0.4, 12, 0.6, [
    ("☐ Dev Dashboard에서 필요한 scope를 추가했는가?     ☐ 새 버전을 Release 했는가? (저장만 하면 안 됨)     ☐ 스토어 Admin에서 권한 승인을 했는가?     ☐ 토큰을 재발급 했는가?", False, DARK),
], size=10)

# === 하단 참조 ===
y_ref = 6.55
add_text(slide, 0.4, y_ref, 12.5, 0.25, "참조 문서", size=9, bold=True, color=GRAY)
add_multiline(slide, 0.4, y_ref + 0.25, 12.5, 0.6, [
    ("• Shopify Dev Dashboard 앱 생성: https://shopify.dev/docs/apps/build/dev-dashboard/create-apps-using-dev-dashboard", False, GRAY),
    ("• Client Credentials 토큰 발급: https://shopify.dev/docs/apps/build/dev-dashboard/get-api-access-tokens", False, GRAY),
    ("• Access Scopes 설정 (TOML): https://shopify.dev/docs/apps/build/cli-for-apps/app-configuration#access_scopes", False, GRAY),
    ("• GraphQL Admin API: https://shopify.dev/docs/api/admin-graphql", False, GRAY),
], size=8, line_spacing=1.4)

prs.save("/Users/hangryongcho/Desktop/shopify-token-manager/Shopify_Scope_Guide.pptx")
print("PPT 생성 완료")
