import sys
from PIL import Image, ImageDraw, ImageFont

R = '/home/claude/work/assets/repo/'
W, H, M = 1080, 1350, 48
BG, GREEN, INK, GRAY, LINE, RED = '#FAFAF8', '#084734', '#1b1b1b', '#6b6b66', '#E2E2DC', '#E02020'
TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'

def font(weight, size):
    for i in range(6):
        f = ImageFont.truetype(TTC % weight, size, index=i)
        if f.getname()[0].endswith('KR'):
            return f
    raise SystemExit('KR font not found')

def tw(d, s, f):
    return d.textlength(s, font=f)

def wrap(d, text, f, maxw):
    lines = []
    for para in text.split('\n'):
        cur = ''
        for ch in para:
            if tw(d, cur + ch, f) > maxw and cur:
                lines.append(cur); cur = ch.lstrip()
            else:
                cur += ch
        lines.append(cur)
    return lines

def circle_num(d, cx, cy, r, n, fill=RED, fsize=None):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    f = font('Bold', fsize or int(r * 1.25))
    s = str(n)
    d.text((cx, cy - 1), s, font=f, fill='white', anchor='mm')

def rbox(d, box, w):
    d.rounded_rectangle(box, radius=w * 2, outline=RED, width=w)

def annotate(im, rects=(), nums=(), w=5, r=17):
    im = im.convert('RGB').copy()
    d = ImageDraw.Draw(im)
    for b in rects:
        rbox(d, b, w)
    for (x, y, n) in nums:
        circle_num(d, x, y, r, n)
    return im

def new_card(num, title, sub=None):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    if num is not None:
        circle_num(d, M + 42, M + 42, 42, num, fill=GREEN, fsize=54)
        d.text((M + 110, M + 4), title, font=font('Bold', 56), fill=INK)
        if sub:
            d.text((M + 112, M + 76), sub, font=font('Regular', 31), fill=GRAY)
    else:
        d.text((M, M), title, font=font('Bold', 56), fill=INK)
    return im, d

def put_image(card, img, y, width=W - 2 * M, pad=14, maxh=None):
    d = ImageDraw.Draw(card)
    sc = (width - 2 * pad) / img.width
    nh = int(img.height * sc)
    if maxh and nh > maxh:
        sc = maxh / img.height; nh = maxh
    nw = int(img.width * sc)
    x = (W - (nw + 2 * pad)) // 2
    d.rounded_rectangle((x, y, x + nw + 2 * pad, y + nh + 2 * pad), radius=22, fill='white', outline=LINE, width=3)
    card.paste(img.resize((nw, nh), Image.LANCZOS).convert('RGB'), (x + pad, y + pad))
    return y + nh + 2 * pad

def steps(card, items, y, size=40, gap=22, x0=M, maxw=W - 2 * M):
    d = ImageDraw.Draw(card)
    f = font('Bold', size)
    fs = font('Regular', size - 8)
    for it in items:
        n, text = it[0], it[1]
        sub = it[2] if len(it) > 2 else None
        lines = wrap(d, text, f, maxw - 80)
        circle_num(d, x0 + 28, y + int(size * 0.62), 28, n)
        for ln in lines:
            d.text((x0 + 76, y), ln, font=f, fill=INK); y += int(size * 1.35)
        if sub:
            for ln in wrap(d, sub, fs, maxw - 80):
                d.text((x0 + 76, y), ln, font=fs, fill=GRAY); y += int(size * 1.15)
        y += gap
    return y

def pill(card, text, y, size=36):
    d = ImageDraw.Draw(card)
    f = font('Bold', size)
    w = tw(d, text, f) + 60
    x = (W - w) // 2
    d.rounded_rectangle((x, y, x + w, y + size + 34), radius=(size + 34) // 2, fill='#E8F3EE', outline=GREEN, width=3)
    d.text((W // 2, y + (size + 34) // 2 - 1), text, font=f, fill=GREEN, anchor='mm')
    return y + size + 34

def footer(card, n, total):
    d = ImageDraw.Draw(card)
    d.text((W // 2, H - 40), f'{n} / {total}', font=font('Regular', 26), fill='#9a9a94', anchor='mm')

TOTAL = 7
out = '/home/claude/work/out/'

# ---------- 1. cover ----------
c, d = new_card(None, '')
d.text((M, 110), '클래스인', font=font('Bold', 84), fill=GREEN)
d.text((M, 215), '온라인 수업 참여 방법', font=font('Bold', 84), fill=INK)
d.text((M, 335), '사진만 따라 하시면 됩니다', font=font('Regular', 42), fill=GRAY)
y = 430
for n, t, s in [(1, '앱 설치하기', '컴퓨터·스마트폰·태블릿'), (2, '로그인하기', '전달받은 아이디와 비밀번호'), (3, '수업 들어가기', '수업 시간이 되면 [교실 입장]')]:
    d.rounded_rectangle((M, y, W - M, y + 160), radius=28, fill='white', outline=LINE, width=3)
    circle_num(d, M + 80, y + 80, 48, n, fill=GREEN, fsize=60)
    d.text((M + 170, y + 22), t, font=font('Bold', 58), fill=INK)
    d.text((M + 172, y + 98), s, font=font('Regular', 33), fill=GRAY)
    y += 182
d.rounded_rectangle((M, y + 10, W - M, y + 270), radius=28, fill='#E8F3EE', outline=GREEN, width=3)
d.text((M + 36, y + 38), '미리 준비해 주세요', font=font('Bold', 40), fill=GREEN)
for i, t in enumerate(['전달받은 클래스인 아이디·비밀번호', '카메라와 마이크가 되는 기기', '안정적인 인터넷']):
    d.text((M + 36, y + 104 + i * 52), '•  ' + t, font=font('Regular', 36), fill=INK)
footer(c, 1, TOTAL); c.save(out + 'card_01_cover.png')

# ---------- 2. PC install ----------
src = Image.open('/home/claude/work/assets/win_download.png').convert('RGB')
crop = src.crop((100, 0, 1130, 470))
crop = annotate(crop, rects=[], nums=[(572 - 100, 38, 1), (125 - 100 + 12, 398, 2)], r=19)
c, d = new_card(1, '앱 설치 · 컴퓨터', '윈도우(Windows) 컴퓨터 기준')
y = put_image(c, crop, 215)
y = pill(c, 'www.classin.com/kr/download', y + 24)
y = steps(c, [(1, '위쪽 [다운로드] 메뉴를 누르면 이 화면이 나옵니다', '(위 주소를 주소창에 입력해도 됩니다)'),
              (2, '초록색 [다운로드] 버튼을 누릅니다'),
              (3, '받은 설치 파일을 열면 설치가 진행됩니다', '설치가 끝나면 ClassIn을 열어 주세요')], y + 36, size=38)
footer(c, 2, TOTAL); c.save(out + 'card_02_install_pc.png')

# ---------- 3. mobile install ----------
a = Image.open(R + 'legacy/invite-link/01_install_android_playstore.png').convert('RGB').crop((0, 175, 1646, 1081))
b = Image.open(R + 'legacy/invite-link/02_install_ios_appstore.png').convert('RGB').crop((0, 175, 1646, 952))
c, d = new_card(1, '앱 설치 · 스마트폰·태블릿', '기기에 맞는 스토어에서 설치합니다')
d.text((M, 205), '안드로이드 (갤럭시 등)  →  Play 스토어', font=font('Bold', 36), fill=GREEN)
y = put_image(c, a, 255, width=800, pad=8)
d.text((M, y + 22), '아이폰·아이패드  →  App Store', font=font('Bold', 36), fill=GREEN)
y = put_image(c, b, y + 75, width=800, pad=8)
d.text((W // 2, y + 45), "스토어에서 'ClassIn' 검색 → [설치] 또는 [받기] → [열기]", font=font('Bold', 34), fill=INK, anchor='mm')
footer(c, 3, TOTAL); c.save(out + 'card_03_install_mobile.png')

# ---------- 4. login ----------
lg = Image.open(R + 'password-guide/pw_find_01_login.png').convert('RGB').crop((0, 195, 758, 700))
lg = annotate(lg, rects=[(34, 12, 732, 122), (34, 140, 732, 252), (34, 310, 732, 418)], nums=[(30, 12, 1), (30, 140, 2), (30, 310, 3)], w=6, r=24)
c, d = new_card(2, '로그인', '전달받은 아이디와 비밀번호를 입력합니다')
y = put_image(c, lg, 215, width=700)
y = steps(c, [(1, '전달받은 아이디 입력', '아이디는 휴대폰 번호 형태입니다\n+82 선택 후, 맨 앞 0은 빼고 입력\n(예: 010-1234-5678 → 1012345678)'),
              (2, '전달받은 비밀번호 입력', '눈 모양을 누르면 입력한 글자가 보입니다'),
              (3, '초록색 [로그인] 누르기')], y + 30, size=38, gap=14)
footer(c, 4, TOTAL); c.save(out + 'card_04_login.png')

# ---------- 5. find class ----------
hm = Image.open(R + 'imisuk-ipad/8L_ipad_course.png').convert('RGB').crop((0, 0, 1200, 400))
hm = annotate(hm, rects=[(546, 34, 654, 80)], nums=[(530, 100, 1)], w=6, r=24)
c, d = new_card(3, '수업 들어가기 ①', '수업 시간이 되면 첫 화면에 나타납니다')
y = put_image(c, hm, 215)
y = steps(c, [(1, '화면 위쪽 가운데 검은색 [수업] 버튼을 누릅니다', '진행 중이거나 곧 시작하는 수업이 있을 때 보입니다'),
              (2, '목록에서 오늘의 수업을 선택합니다')], y + 36, size=40)
d = ImageDraw.Draw(c)
d.text((W // 2, H - 90), '※ 아이패드 화면 예시입니다. 기기마다 모양이 조금 다를 수 있어요.', font=font('Regular', 27), fill=GRAY, anchor='mm')
footer(c, 5, TOTAL); c.save(out + 'card_05_find_class.png')

# ---------- 6. enter ----------
en = Image.open(R + 'trial/first-class/03_enter_class.png').convert('RGB').crop((0, 85, 1062, 698))
c, d = new_card(3, '수업 들어가기 ②', '수업 정보 창에서 입장합니다')
y = put_image(c, en, 215)
y = steps(c, [(1, '아래쪽 초록색 [교실 입장] 버튼을 누릅니다', '수업 시간 전에 먼저 눌러서 들어와 계셔도 됩니다')], y + 40, size=42)
d = ImageDraw.Draw(c)
d.text((W // 2, H - 90), '※ 화면 예시입니다. 수업 이름·시간은 실제와 다릅니다.', font=font('Regular', 27), fill=GRAY, anchor='mm')
footer(c, 6, TOTAL); c.save(out + 'card_06_enter_class.png')

# ---------- 7. pre-entry check ----------
pe = Image.open(R + 'imisuk-ipad/8R_ipad_entry_v3.png').convert('RGB').crop((378, 38, 822, 800))
pe = annotate(pe, rects=[(336, 46, 406, 88), (336, 288, 406, 330), (336, 458, 406, 500), (40, 526, 408, 586), (40, 609, 408, 679)], nums=[(318, 67, 1), (318, 309, 1), (318, 479, 1), (22, 556, 2), (22, 644, 3)], w=5, r=18)
c, d = new_card(3, '수업 들어가기 ③', '입장 전에 카메라·마이크를 확인합니다')
iw = 470
sc = iw / pe.width
img2 = pe.resize((iw, int(pe.height * sc)), Image.LANCZOS)
x0 = M; y0 = 215
d.rounded_rectangle((x0, y0, x0 + iw + 28, y0 + img2.height + 28), radius=22, fill='white', outline=LINE, width=3)
c.paste(img2, (x0 + 14, y0 + 14))
tx = x0 + iw + 28 + 36
yy = y0 + 20
for n, t, s in [(1, '카메라·마이크·스피커가 초록(켜짐)인지 확인', None),
                (2, '[오디오 테스트]를 눌러 확인', None),
                (3, '이상 없으면 초록색 [교실 입장]', None)]:
    circle_num(d, tx + 24, yy + 24, 24, n)
    for ln in wrap(d, t, font('Bold', 34), W - M - tx - 70):
        d.text((tx + 66, yy), ln, font=font('Bold', 34), fill=INK); yy += 46
    yy += 40
d.rounded_rectangle((tx, yy, W - M, yy + 260), radius=22, fill='#FFF6E0', outline='#E8C66A', width=3)
for i, ln in enumerate(['카메라·마이크 허용', '창이 나오면', '[허용]을 눌러 주세요']):
    d.text((tx + 28, yy + 30 + i * 52), ln, font=font('Bold', 36), fill=INK)
d.text((W // 2, H - 90), '※ 아이패드 화면 예시입니다. 컴퓨터도 같은 순서입니다.', font=font('Regular', 27), fill=GRAY, anchor='mm')
footer(c, 7, TOTAL); c.save(out + 'card_07_pre_entry_check.png')
print('ok')
