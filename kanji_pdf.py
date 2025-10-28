from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from fontTools.ttLib import TTCollection
import re
import os
import configparser
import io

# ==== 設定クラス ====
class PracticeConfig:
    def __init__(self, config='config.ini'):
        # ページレイアウト
        self.page_size = landscape(A4)

        # Default configs
        #[MARGIN]
        self.margin_x = 12 * mm
        self.margin_top = 20 * mm
        self.margin_bottom = 20 * mm
        self.margin_middle = 5 * mm
        self.column_spacing = 30 * mm

        #[FONT_SIZE]
        self.box_size = 60
        self.font_main_size = 18
        self.font_ruby_size = 10
        self.font_header_size = 14
        self.font_footer_size = 10

        #[TEXT]
        self.header_text = ""

        #[FILE]
        self.output_file_name = "kanji_practice.pdf"

        config = configparser.ConfigParser()
        config.read("config.ini", encoding='utf-8')
        if config['MARGIN']['margin_x'] is not None:
            self.margin_x = float(config['MARGIN']['margin_x']) * mm
        if config['MARGIN']['margin_top'] is not None:
            self.margin_top = float(config['MARGIN']['margin_top']) * mm
        if config['MARGIN']['margin_bottom'] is not None:
            self.margin_bottom = float(config['MARGIN']['margin_bottom']) * mm
        if config['MARGIN']['margin_middle'] is not None:
            self.margin_middle = float(config['MARGIN']['margin_middle']) * mm
        if config['MARGIN']['column_spacing'] is not None:
            self.column_spacing = float(config['MARGIN']['column_spacing']) * mm
        if config['FONT_SIZE']['box_size'] is not None:
            self.box_size = float(config['FONT_SIZE']['box_size'])
        if config['FONT_SIZE']['font_main_size'] is not None:
            self.font_main_size = float(config['FONT_SIZE']['font_main_size'])
        if config['FONT_SIZE']['font_ruby_size'] is not None:
            self.font_ruby_size = float(config['FONT_SIZE']['font_ruby_size'])
        if config['FONT_SIZE']['font_header_size'] is not None:
            self.font_header_size = float(config['FONT_SIZE']['font_header_size'])
        if config['FONT_SIZE']['font_footer_size'] is not None:
            self.font_footer_size = float(config['FONT_SIZE']['font_footer_size'])
        if config['TEXT']['header_text'] is not None:
            self.header_text = config['TEXT']['header_text']
        if config['FILE']['output_file_name'] is not None:
            self.output_file_name = config['FILE']['output_file_name']


# ==== メインクラス ====
class KanjiPracticePDF:
    def __init__(self, config: PracticeConfig):

        self.font_source = r"C:\Windows\Fonts\UDDigiKyokashoN-R.ttc"

        # self.font_path = "./UDDigiKyokashoN-R.ttf" 
        self.font_path = r"./fonts/KleeOne-Regular.ttf"
        if not os.path.exists(self.font_path):
            self.ttc = TTCollection(self.font_source)
            self.ttc[0].save(self.font_path)
        self.font_name = "Kyokasho"
        pdfmetrics.registerFont(TTFont(self.font_name, self.font_path))
        
        self.cfg = config
        self.c = canvas.Canvas(self.cfg.output_file_name, pagesize=self.cfg.page_size)
        self.width, self.height = self.cfg.page_size
        self.header_text = self.cfg.header_text

    # --- 共通描画メソッド ---
    def draw_box(self, x, y, ruby):
        """中心線付きの練習マス＋ルビを描く"""
        size = self.cfg.box_size
        c = self.c
        c.rect(x - size / 2, y, size, size)
        c.setDash(1, 2)
        c.line(x, y, x, y + size)
        c.line(x - size / 2, y + size / 2, x + size / 2, y + size / 2)
        c.setDash()
        # ルビ（縦に右側）
        c.setFont(self.font_name, self.cfg.font_ruby_size)
        l_ruby = len(ruby)
        for idx in range(l_ruby):
            c.drawCentredString(
                x + size / 2 + (self.cfg.font_ruby_size + 4) * 0.5,
                y + size / 2 + (-idx + l_ruby * 0.5 - 0.5) * (size / l_ruby) - (self.cfg.font_ruby_size) * 0.5,
                ruby[idx]
            )

    def draw_vertical_text(self, x, y, limit_y, text):
        """縦書き1列を描く。()部分はマス、その他は小文字"""
        c = self.c
        cursor_y = y
        tokens = re.findall(r'\((.*?)\)|([^\(\)]+)', text)
        for ruby, plain in tokens:
            if ruby:
                self.draw_box(x, cursor_y - self.cfg.box_size, ruby)
                cursor_y -= self.cfg.box_size
            elif plain:
                for ch in plain:
                    if ch.strip() == "":
                        continue
                    c.setFont(self.font_name, self.cfg.font_main_size)
                    c.drawCentredString(
                        x,
                        cursor_y - self.cfg.font_main_size + 1,
                        ch
                    )
                    cursor_y -= self.cfg.font_main_size + 2
        if cursor_y > limit_y:
            return 0
        else:
            return -1

    def draw_header_footer(self, page_num):
        """ヘッダー・フッターを横書きで描画"""
        c = self.c
        c.setFont(self.font_name, self.cfg.font_header_size)
        c.drawCentredString(self.width / 2, self.height - (self.cfg.margin_top / 2.0) - self.cfg.font_header_size / 2.0, self.header_text)

        c.setFont(self.font_name, self.cfg.font_footer_size)
        footer_text = f"- {page_num} -"
        c.drawCentredString(self.width / 2, self.cfg.margin_bottom / 2.0 - self.cfg.font_footer_size / 2.0, footer_text)

    def draw_horizontal_divider(self, center_y):
        """上下段の間に水平線を描く"""
        c = self.c
        c.setLineWidth(0.5)
        c.setDash(2, 2)
        c.line(self.cfg.margin_x, center_y, self.width - self.cfg.margin_x, center_y)
        c.setDash()

    # --- ページ描画 ---
    def make_pages(self, sentences):
        c = self.c
        cfg = self.cfg
        page_num = 0
    
        margin_x = self.width - cfg.margin_x
        top_y = self.height - cfg.margin_top
        bottom_y = cfg.margin_bottom
        center_y = (top_y + bottom_y) / 2.0

        top_y_ary = [top_y, center_y - cfg.margin_middle]  # 1st row, 2nd row
        bottom_y_ary = [center_y + cfg.margin_middle, bottom_y]  # 1st row, 2nd row

        col = 0
        row = 0
        current_y = top_y_ary[0]
        limit_y = bottom_y_ary[0]
        is_new_page = True
    
        for sentence in sentences:
            # check new page
            if sentence.startswith("@"):
                if not is_new_page:
                    row = 0
                    current_y = top_y_ary[row]
                    limit_y = bottom_y_ary[row]
                    col = 0
                    self.c.showPage()
                    is_new_page = True
                header_text = sentence[1:].strip()
                if header_text != "":
                    self.header_text = sentence[1:].strip()
                else:
                    self.header_text = self.cfg.header_text
                continue

            if is_new_page:
                page_num = page_num + 1
                # draw header and footer
                self.draw_header_footer(page_num)
                self.draw_horizontal_divider(center_y)
                is_new_page = False

            x = margin_x - (col + 0.5) * cfg.column_spacing
            ret = self.draw_vertical_text(x, current_y, limit_y, sentence)
            if ret != 0:
                print(f"[Warning at page {page_num}] Y coordinate exceeded to the limit. sentence: {sentence}")
            col += 1

            next_x = x - 1.5 * cfg.column_spacing
            # if not enough left margin
            if next_x < cfg.margin_x:
                if row == 0:
                    row = 1
                    current_y = top_y_ary[row]
                    limit_y = bottom_y_ary[row]
                    col = 0
                else:
                    row = 0
                    current_y = top_y_ary[row]
                    limit_y = bottom_y_ary[row]
                    col = 0
                    self.c.showPage()
                    is_new_page = True

        if is_new_page != True:
            self.c.showPage()
        
    # --- 出力 ---
    def save(self, sentences, output_file=None):
        if output_file:
            self.c = canvas.Canvas(output_file, pagesize=self.cfg.page_size)
        else:
            self.c = canvas.Canvas(self.cfg.output_file_name, pagesize=self.cfg.page_size)
        self.make_pages(sentences)
        self.c.save()
        print(f"PDF saved: {output_file or self.cfg.output_file_name}")

    def generate_bytes(self, sentences):
        """メモリ上でPDF生成"""
        buffer = io.BytesIO()
        self.c = canvas.Canvas(buffer, pagesize=self.cfg.page_size)
        self.make_pages(sentences)
        self.c.save()
        buffer.seek(0)
        return buffer

# ==== 実行部 ====
if __name__ == "__main__":
    cfg = PracticeConfig()
    pdf = KanjiPracticePDF(cfg)

    sentences = [
        "(おお)きい(き)",
        "(ちい)さな(き)",
        "(あお)い(そら)",
        "(せん)(せい)の(て)",
        "(てん)ぷら",
        "(いち)ねん(せい)",
        "(に)さんかたんそ",
        "(さん)かくけい",
        "(し)かくけい",
        "(ご)さいのねね",
        "つぎは(ろく)さい",
        "(しち)にんの(こ)びと",
        "(はち)まいのコイン",
        "(きゅう)ほんのしっぽ",
        "(じゅう)えんだま",
    ]

    pdf.save(sentences)
