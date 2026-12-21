# -*- coding: utf-8 -*-
"""作者信息 / 语言切换 / 打赏 三个对话框, 以及自绘的链接图标。"""
import os
import sys

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QImage, QPainter, QPixmap, QIcon, QColor, QPen, QBrush, QFont
from PySide6.QtWidgets import (
    QDialog, QLabel, QPushButton, QRadioButton, QButtonGroup, QGridLayout,
    QVBoxLayout, QHBoxLayout, QFrame, QLineEdit, QComboBox,
)

from i18n import T, LANGS, LANGUAGE_NAMES, current_language
import theme as theme_mod

AUTHOR_NAME = '醉清风影视制作'
QQ_NUMBER = '1416218511'
WEBSITE = 'https://space.bilibili.com/32739052'

# 图片素材放在 exe 所在目录, 由程序运行时读取(不打包进 exe, 便于随时替换)
QR_KOFI = 'ko-fi_qrcode.jpg'
QR_ALIPAY = 'alipay_qrcode.jpg'
IMG_DJI = 'dji.jpg'
QQ_PNG = 'qq_penguin.png'


def qrcode_dirs():
    """exe 运行时取 exe 所在目录与单文件解包目录; 源码运行时兼容项目根与 dist/。"""
    if getattr(sys, 'frozen', False):
        dirs = [os.path.dirname(os.path.abspath(sys.executable))]
        meipass = getattr(sys, '_MEIPASS', None)
        if meipass:
            dirs.append(meipass)
        return dirs
    root = os.path.dirname(os.path.abspath(__file__))
    return [root, os.path.join(root, 'dist')]


def find_asset(name):
    """在 exe 所在目录查找二维码 / 帮助示意图。"""
    for d in qrcode_dirs():
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    return None


def find_qr(name):
    return find_asset(name)

def CARD_QSS():
    """随当前主题返回对话框样式表(浅色/深色自适应)。"""
    return theme_mod.dialog_qss(theme_mod.current_theme())


def _hline():
    line = QFrame()
    line.setObjectName('line')
    line.setFrameShape(QFrame.HLine)
    line.setFixedHeight(1)
    return line


def link_icon(kind, size=64):
    """用 QPainter 画简洁的扁平图标, 不依赖外部图片/字体文件。"""
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    s = size / 64.0
    p.scale(s, s)

    def rounded(color):
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(color)))
        p.drawRoundedRect(4, 4, 56, 56, 15, 15)

    if kind == 'email':
        rounded('#0b6e8f')
        p.setBrush(QBrush(QColor('#ffffff')))
        p.drawRoundedRect(13, 20, 38, 26, 4, 4)
        p.setPen(QPen(QColor('#0b6e8f'), 2.5))
        p.drawLine(13, 22, 32, 36)
        p.drawLine(51, 22, 32, 36)
    elif kind == 'website':
        rounded('#2b7a55')
        p.setPen(QPen(QColor('#ffffff'), 2.6))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(14, 14, 36, 36)
        p.drawEllipse(25, 14, 14, 36)
        p.drawLine(14, 32, 50, 32)
        p.drawLine(17, 23, 47, 23)
        p.drawLine(17, 41, 47, 41)
    elif kind == 'instagram':
        rounded('#c13584')
        p.setPen(QPen(QColor('#ffffff'), 3))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(15, 15, 34, 34, 9, 9)
        p.drawEllipse(24, 24, 16, 16)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor('#ffffff')))
        p.drawEllipse(41, 20, 5, 5)
    elif kind == 'x':
        rounded('#101820')
        p.setPen(QPen(QColor('#ffffff'), 4, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(21, 21, 43, 43)
        p.drawLine(43, 21, 21, 43)
    elif kind == 'developer':
        rounded('#27BCD9')
        p.setBrush(QBrush(QColor('#ffffff')))
        p.drawEllipse(24, 15, 16, 16)
        p.drawEllipse(17, 35, 30, 20)
    elif kind == 'qq':
        # 直接使用用户提供的企鹅 LOGO 素材, 不重绘
        rounded('#F2F6F8')
        qpath = find_asset(QQ_PNG)
        if qpath:
            qpm = QPixmap(qpath)
            if not qpm.isNull():
                scaled = qpm.scaled(46, 46, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                p.drawPixmap((64 - scaled.width()) // 2, (64 - scaled.height()) // 2, scaled)
    elif kind == 'alipay':
        rounded('#1677ff')
        f = QFont()
        f.setPointSize(30)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor('#ffffff'))
        p.drawText(4, 4, 56, 56, Qt.AlignCenter, 'A')
    elif kind == 'paypal':
        rounded('#003087')
        f = QFont()
        f.setPointSize(30)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor('#ffffff'))
        p.drawText(4, 4, 56, 56, Qt.AlignCenter, 'P')
    elif kind == 'heart':
        rounded('#e2544b')
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor('#ffffff')))
        p.drawEllipse(20, 19, 14, 14)
        p.drawEllipse(30, 19, 14, 14)
        from PySide6.QtGui import QPolygonF
        from PySide6.QtCore import QPointF
        p.drawPolygon(QPolygonF([QPointF(18, 30), QPointF(46, 30), QPointF(32, 48)]))
    p.end()
    return QIcon(QPixmap.fromImage(img))


def _icon_label(kind):
    lab = QLabel()
    lab.setPixmap(link_icon(kind).pixmap(QSize(26, 26)))
    lab.setFixedSize(26, 26)
    lab.setScaledContents(True)
    return lab


def _qr_label(name, size=178):
    """显示二维码图片; 文件缺失时给出明确提示而不是崩溃。"""
    lab = QLabel()
    lab.setObjectName('qrimage')
    lab.setFixedSize(size, size)
    lab.setAlignment(Qt.AlignCenter)
    lab.setWordWrap(True)
    path = find_qr(name)
    if path:
        pm = QPixmap(path)
        if not pm.isNull():
            lab.setPixmap(pm.scaled(size - 10, size - 10, Qt.KeepAspectRatio,
                                    Qt.SmoothTransformation))
            return lab
    lab.setText(T('donate_qr_missing', name=name))
    c = theme_mod.colors(theme_mod.current_theme())
    lab.setStyleSheet(f'background:{c["card_alt"]}; border:1px dashed {c["border"]};'
                      f' border-radius:8px; color:{c["text_sub"]}; font-size:11px; padding:10px;')
    return lab


def _help_image_label(name, width=400, max_height=300):
    """显示 exe 目录下的示意图(如 dji.jpg); 文件缺失时给出提示而不是崩溃。"""
    lab = QLabel()
    lab.setObjectName('helpimage')
    lab.setAlignment(Qt.AlignCenter)
    lab.setWordWrap(True)
    path = find_asset(name)
    if path:
        pm = QPixmap(path)
        if not pm.isNull():
            scaled = pm.scaled(QSize(width, max_height), Qt.KeepAspectRatio,
                               Qt.SmoothTransformation)
            lab.setFixedSize(scaled.size())
            lab.setPixmap(scaled)
            return lab
    lab.setFixedSize(width, 90)
    lab.setText(T('donate_qr_missing', name=name))
    c = theme_mod.colors(theme_mod.current_theme())
    lab.setStyleSheet(f'background:{c["card_alt"]}; border:1px dashed {c["border"]};'
                      f' border-radius:8px; color:{c["text_sub"]}; font-size:11px; padding:8px;')
    return lab


def _link_label(text, url=None):
    accent = theme_mod.colors(theme_mod.current_theme())['accent']
    lab = QLabel(f'<a href="{url or text}" style="color:{accent}; text-decoration:none;">{text}</a>')
    lab.setObjectName('value')
    lab.setOpenExternalLinks(True)
    lab.setTextInteractionFlags(Qt.TextBrowserInteraction)
    return lab


class AuthorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(T('dlg_author_title'))
        self.setStyleSheet(CARD_QSS())
        self.setMinimumWidth(470)
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(10)

        section = QLabel(T('section_contact'))
        section.setObjectName('section')
        root.addWidget(section)

        rows = [
            ('developer', T('label_developer'), AUTHOR_NAME, None),
            ('qq', T('label_qq'), QQ_NUMBER, None),
            ('website', T('label_website'), WEBSITE, WEBSITE),
        ]
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(11)
        for i, (kind, key, text, url) in enumerate(rows):
            grid.addWidget(_icon_label(kind), i, 0)
            k = QLabel(key)
            k.setObjectName('key')
            grid.addWidget(k, i, 1)
            if url:
                grid.addWidget(_link_label(text, url), i, 2)
            else:
                v = QLabel(text)
                v.setObjectName('authorval')
                grid.addWidget(v, i, 2)
        grid.setColumnStretch(2, 1)
        root.addLayout(grid)

        btn = QPushButton(T('btn_ok'))
        btn.setFixedWidth(110)
        btn.clicked.connect(self.accept)
        hb = QHBoxLayout()
        hb.addStretch(1)
        hb.addWidget(btn)
        root.addSpacing(6)
        root.addLayout(hb)


class _PopupCombo(QComboBox):
    """点击框体任意位置即展开下拉(可编辑下拉点文字区默认不展开, 这里补齐)。"""

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            self.showPopup()


# 补充相机信息预设: 品牌 -> 机身(型号, 固定镜头名或 None) + 常用镜头列表。
# 机身第二元素为字符串: 固定镜头, 镜头栏自动填入并锁定; 为 None: 可换镜头, 镜头从 lenses 选或手输。
PRESET_BRANDS = [
    {
        'label': 'DJI 无人机', 'make': 'DJI',
        'bodies': [
            ('Mavic 4 Pro', 'Hasselblad L2D-20c'),
            ('Mavic 3 Pro', 'Hasselblad L2D-20c'),
            ('Mavic 3 Classic', 'Hasselblad L2D-20c'),
            ('Mavic 3', 'Hasselblad L2D-20c'),
            ('Mavic 2 Pro', 'Hasselblad L1D-20c'),
            ('Mavic 2 Zoom', 'DJI optical zoom lens'),
            ('Air 3S', 'dual wide/tele lens'),
            ('Air 3', 'dual wide/tele lens'),
            ('Air 2S', '1-inch wide-angle lens'),
            ('Mini 5 Pro', '1/1.3" wide-angle lens'),
            ('Mini 4 Pro', '1/1.3" wide-angle lens'),
            ('Mini 3 Pro', '1/1.3" wide-angle lens'),
            ('Mini 3', '1/1.3" wide-angle lens'),
            ('Mini 2 SE', '1/2.3" wide-angle lens'),
            ('Avata 2', '1/1.3" wide-angle lens'),
            ('Avata 360', 'dual 360 lens'),
            ('Neo', '1/1.3" wide-angle lens'),
            ('FPV', '1/2.3" wide-angle lens'),
            ('Inspire 3', '1-inch wide-angle lens'),
            ('Phantom 4 Pro V2.0', '1-inch wide-angle lens'),
        ],
        'lenses': [],
    },
    {
        'label': 'DJI 运动/手持', 'make': 'DJI',
        'bodies': [
            ('Osmo Action 5 Pro', '1/1.3" wide-angle lens'),
            ('Osmo Action 4', '1/1.3" wide-angle lens'),
            ('Osmo Action 3', '1/1.7" wide-angle lens'),
            ('Osmo Pocket 4', '20mm f/2 gimbal lens'),
            ('Osmo Pocket 4P', '20mm f/2 gimbal lens'),
            ('Osmo Pocket 3', '20mm f/2 gimbal lens'),
            ('Osmo Nano', 'wide-angle gimbal lens'),
        ],
        'lenses': [],
    },
    {
        'label': 'Insta360 影石', 'make': 'Insta360',
        'bodies': [
            ('X6', 'dual 1/1.3" 360 lens'),
            ('X5', 'dual 1/1.3" 360 lens'),
            ('X4', 'dual 1/2" 360 lens'),
            ('X4 Air', 'dual 360 lens'),
            ('X3', 'dual 1/2" 360 lens'),
            ('ONE RS', 'modular lens'),
            ('ONE R', 'modular lens'),
            ('Ace Pro 2', '1/1.3" wide-angle lens'),
            ('Ace Pro', '1/1.3" wide-angle lens'),
            ('GO Ultra', 'ultra-wide lens'),
            ('GO 3S', 'ultra-wide lens'),
            ('GO 3', 'ultra-wide lens'),
            ('Luna Pro', 'wide-angle lens'),
        ],
        'lenses': [],
    },
    {
        'label': 'GoPro', 'make': 'GoPro',
        'bodies': [
            ('Hero 13 Black', 'wide-angle fixed lens'),
            ('Hero 12 Black', 'wide-angle fixed lens'),
            ('Hero 11 Black', 'wide-angle fixed lens'),
            ('Hero 10 Black', 'wide-angle fixed lens'),
            ('Hero 9 Black', 'wide-angle fixed lens'),
            ('MAX', 'dual 360 lens'),
        ],
        'lenses': [],
    },
    {
        'label': '索尼 Sony', 'make': 'Sony',
        'bodies': [
            # 全画幅
            ('Alpha 1 (ILCE-1)', None),
            ('Alpha 9 III (ILCE-9M3)', None),
            ('Alpha 9 II (ILCE-9M2)', None),
            ('Alpha 7R VI (ILCE-7RM6)', None),
            ('Alpha 7R V (ILCE-7R5)', None),
            ('Alpha 7R IV (ILCE-7RM4A)', None),
            ('Alpha 7 V (ILCE-7M5)', None),
            ('Alpha 7 IV (ILCE-7M4)', None),
            ('Alpha 7 III (ILCE-7M3)', None),
            ('Alpha 7S III (ILCE-7S3)', None),
            ('Alpha 7C II (ILCE-7CM2)', None),
            ('Alpha 7CR (ILCE-7CR)', None),
            ('Alpha 7C (ILCE-7C)', None),
            # APS-C
            ('Alpha 6700 (ILCE-6700)', None),
            ('Alpha 6600 (ILCE-6600)', None),
            ('Alpha 6500 (ILCE-6500)', None),
            ('Alpha 6400 (ILCE-6400)', None),
            ('Alpha 6300 (ILCE-6300)', None),
            ('Alpha 6100 (ILCE-6100)', None),
            ('ZV-E10', None),
            ('ZV-E10 II (ZV-E10M2)', None),
            ('ZV-E1', None),
            # 固定镜头卡片
            ('ZV-1 II', '24-70mm fixed lens'),
            ('ZV-1', '24-70mm fixed lens'),
            ('RX100 VII (DSC-RX100M7)', '24-200mm fixed lens'),
            ('RX10 IV (DSC-RX10M4)', '24-600mm fixed lens'),
        ],
        'lenses': [
            'FE 28-70mm F3.5-5.6 OSS',
            'FE 28-60mm F4-5.6',
            'FE 24-70mm F2.8 GM II',
            'FE 16-35mm F2.8 GM II',
            'FE 24-105mm F4 G OSS',
            'FE 70-200mm F2.8 GM II',
            'FE 35mm F1.4 GM',
            'FE 50mm F1.4 GM',
            'FE 85mm F1.4 GM',
            'FE 50mm F1.8',
            'FE 85mm F1.8',
            'E 18-135mm F3.5-5.6 OSS',
            'E 16-50mm F3.5-5.6 OSS',
            'E 15mm F1.4 G',
            'E 50mm F1.8 OSS',
        ],
    },
    {
        'label': '富士 FUJIFILM', 'make': 'FUJIFILM',
        'bodies': [
            ('X-T5', None),
            ('X-T50', None),
            ('X-S20', None),
            ('X-S10', None),
            ('X-H2', None),
            ('X-H2S', None),
            ('X-Pro3', None),
            ('X100VI', '23mm F2 fixed lens'),
            ('X-E5', None),
            ('GFX100 II', None),
            ('GFX50S II', None),
        ],
        'lenses': [
            'XF 18-55mm F2.8-4 R LM OIS',
            'XC 15-45mm F3.5-5.6 OIS PZ',
            'XF 16-55mm F2.8 R LM WR',
            'XF 56mm F1.2 R',
            'XF 23mm F1.4 R LM WR',
            'XF 35mm F2 R WR',
            'GF 35-70mm F4.5-5.6',
            'GF 45-100mm F3.5-5.6 R LM OIS WR',
        ],
    },
    {
        'label': '松下 Panasonic', 'make': 'Panasonic',
        'bodies': [
            ('LUMIX S5II (DC-S5M2)', None),
            ('LUMIX S5IIX (DC-S5M2X)', None),
            ('LUMIX S5 (DC-S5)', None),
            ('LUMIX S1H', None),
            ('LUMIX S1R', None),
            ('LUMIX GH7 (DC-GH7)', None),
            ('LUMIX GH6 (DC-GH6)', None),
            ('LUMIX G9 II (DC-G9M2)', None),
        ],
        'lenses': [
            'S 20-60mm F3.5-5.6',
            'S 24-70mm F2.8',
            'S 70-200mm F2.8',
            'S 50mm F1.8',
            'G 12-60mm F3.5-5.6',
            'G 12-35mm F2.8 II',
        ],
    },
    {
        'label': '佳能 Canon', 'make': 'Canon',
        'bodies': [
            ('EOS R5 Mark II', None),
            ('EOS R5', None),
            ('EOS R6 Mark III', None),
            ('EOS R6 Mark II', None),
            ('EOS R8', None),
            ('EOS RP', None),
            ('EOS R3', None),
            ('EOS R7', None),
            ('EOS R10', None),
            ('EOS R50', None),
            ('EOS R100', None),
            ('EOS R50 V', 'fixed wide-angle lens'),
        ],
        'lenses': [
            'RF 24-105mm F4-7.1 IS STM',
            'RF 28-70mm F2.8 IS STM',
            'RF 24-70mm F2.8 L IS USM',
            'RF 70-200mm F2.8 L IS USM',
            'RF 35mm F1.8 MACRO IS STM',
            'RF 50mm F1.8 STM',
            'RF 85mm F1.2 L USM',
            'RF-S 18-45mm F4.5-6.3 IS STM',
            'RF-S 18-150mm F3.5-6.3 IS STM',
        ],
    },
    {
        'label': '尼康 NIKON', 'make': 'NIKON',
        'bodies': [
            ('Z8', None),
            ('Z9', None),
            ('Z6 III', None),
            ('Z7 II', None),
            ('Z5 II', None),
            ('Z5', None),
            ('Z fc', None),
            ('Z30', None),
            ('Z50', None),
        ],
        'lenses': [
            'Z 24-70mm F4 S',
            'Z 24-120mm F4 S',
            'Z 24-70mm F2.8 S',
            'Z 70-200mm F2.8 VR S',
            'Z 35mm F1.8 S',
            'Z 50mm F1.8 S',
            'Z 85mm F1.8 S',
            'Z DX 16-50mm F3.5-6.3 VR',
            'Z DX 18-140mm F3.5-6.3 VR',
        ],
    },
]


class SupplementDialog(QDialog):
    """补充相机信息(厂商/型号/镜头型号)二级弹窗, 确定后由调用方取 values()。"""

    def __init__(self, parent=None, make='', model='', lens=''):
        super().__init__(parent)
        self.setWindowTitle(T('dlg_supplement_title'))
        self.setStyleSheet(CARD_QSS())
        self.setMinimumWidth(400)

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 20)
        root.setSpacing(12)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)

        k_brand = QLabel(T('label_brand'))
        k_brand.setObjectName('key')
        grid.addWidget(k_brand, 0, 0)
        self.brand_combo = _PopupCombo()
        self.brand_combo.setEditable(True)
        self.brand_combo.lineEdit().setPlaceholderText(T('ph_make'))
        self._brand_custom = False
        for brand in PRESET_BRANDS:
            self.brand_combo.addItem(brand['label'], brand)
        grid.addWidget(self.brand_combo, 0, 1)

        k_model = QLabel(T('label_model'))
        k_model.setObjectName('key')
        grid.addWidget(k_model, 1, 0)
        self.body_combo = _PopupCombo()
        self.body_combo.setEditable(True)
        self.body_combo.lineEdit().setPlaceholderText(T('ph_model'))
        grid.addWidget(self.body_combo, 1, 1)

        k_lens = QLabel(T('label_lens'))
        k_lens.setObjectName('key')
        grid.addWidget(k_lens, 2, 0)
        self.lens_combo = _PopupCombo()
        self.lens_combo.setEditable(True)
        self.lens_combo.lineEdit().setPlaceholderText(T('ph_lens'))
        grid.addWidget(self.lens_combo, 2, 1)

        # 可编辑下拉的内部输入框显式跟随深色/浅色主题(继承选择器在部分 Qt 版本不命中)
        c = theme_mod.colors(theme_mod.current_theme())
        edit_qss = (
            f"QLineEdit {{ background: {c['input']}; border: none; color: {c['text']};"
            f" selection-background-color: {c['accent_soft']}; }}"
        )
        self.brand_combo.lineEdit().setStyleSheet(edit_qss)
        self.body_combo.lineEdit().setStyleSheet(edit_qss)
        self.lens_combo.lineEdit().setStyleSheet(edit_qss)

        grid.setColumnStretch(1, 1)
        root.addLayout(grid)

        self.brand_combo.currentIndexChanged.connect(self._on_brand_changed)
        self.brand_combo.lineEdit().textEdited.connect(self._on_brand_edited)
        self.body_combo.currentIndexChanged.connect(self._on_body_changed)

        self._restore(make, model, lens)

        hb = QHBoxLayout()
        hb.addStretch(1)
        btn_cancel = QPushButton(T('btn_cancel'))
        btn_cancel.setObjectName('ghost')
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton(T('btn_ok'))
        btn_ok.setProperty('primary', True)
        btn_ok.clicked.connect(self.accept)
        hb.addWidget(btn_cancel)
        hb.addWidget(btn_ok)
        root.addLayout(hb)

    def _current_brand(self):
        if self._brand_custom:
            return {}
        return self.brand_combo.currentData() or {}

    def _has_brand_data(self):
        """品牌是否选中了预设项; 手输自定义厂商时为 False, 机身/镜头保留手输不联动清空。"""
        return not self._brand_custom

    def _on_brand_edited(self, _text=''):
        self._brand_custom = True

    def _populate_bodies(self, select_model=''):
        brand = self._current_brand()
        self.body_combo.blockSignals(True)
        self.body_combo.clear()
        for model, _lens in brand.get('bodies', []):
            self.body_combo.addItem(model, model)
        if select_model:
            idx = self.body_combo.findText(select_model)
            if idx >= 0:
                self.body_combo.setCurrentIndex(idx)
            else:
                self.body_combo.setCurrentText(select_model)
        self.body_combo.blockSignals(False)

    def _populate_lenses(self, fixed_lens=None):
        brand = self._current_brand()
        self.lens_combo.blockSignals(True)
        self.lens_combo.clear()
        if fixed_lens:
            # 固定镜头自动带入默认值, 但不锁死, 仍可手动改/自定义
            self.lens_combo.addItem(fixed_lens, fixed_lens)
            self.lens_combo.setCurrentText(fixed_lens)
        else:
            for lens in brand.get('lenses', []):
                self.lens_combo.addItem(lens, lens)
            self.lens_combo.setCurrentText('')
        self.lens_combo.setEnabled(True)
        self.lens_combo.blockSignals(False)

    def _fixed_lens_of(self, body_text):
        brand = self._current_brand()
        for model, lens in brand.get('bodies', []):
            if model == body_text:
                return lens
        return None

    def _on_brand_changed(self):
        self._brand_custom = False
        self._populate_bodies()
        self._on_body_changed()

    def _on_body_changed(self):
        if not self._has_brand_data():
            return  # 自定义品牌: 不按预设固定镜头覆盖镜头
        self._populate_lenses(self._fixed_lens_of(self.body_combo.currentText().strip()))

    def _restore(self, make, model, lens):
        brand_idx = -1
        for i, brand in enumerate(PRESET_BRANDS):
            if make and brand['make'].lower() == make.strip().lower():
                brand_idx = i
                break
        if not make:
            brand_idx = 0  # 空厂商: 默认第一个预设品牌, 机身列表照常填充

        self.brand_combo.blockSignals(True)
        if brand_idx >= 0:
            self._brand_custom = False
            self.brand_combo.setCurrentIndex(brand_idx)
        else:
            # 自定义厂商: 回填手输文本, 机身/镜头沿用历史值, 不套预设联动
            self._brand_custom = True
            self.brand_combo.setCurrentText(make.strip())
        self.brand_combo.blockSignals(False)

        if brand_idx < 0:
            self.body_combo.setCurrentText(model.strip())
            self.lens_combo.setCurrentText(lens.strip())
            return

        self._populate_bodies(model)
        current_model = self.body_combo.currentText().strip()
        fixed_lens = self._fixed_lens_of(current_model)
        self._populate_lenses(fixed_lens)
        if fixed_lens is None and lens:
            self.lens_combo.setCurrentText(lens)

    def values(self):
        brand = self._current_brand()
        make = brand.get('make', '').strip() or self.brand_combo.currentText().strip()
        return (
            make,
            self.body_combo.currentText().strip(),
            self.lens_combo.currentText().strip(),
        )


class LanguageDialog(QDialog):
    """弹出选择框, 选中语言后由调用方应用。"""

    def __init__(self, parent=None, current=None):
        super().__init__(parent)
        self.setWindowTitle(T('dlg_language_title'))
        self.setStyleSheet(CARD_QSS())
        self.setMinimumWidth(380)
        cur = current or current_language()
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(12)
        desc = QLabel(T('dlg_language_desc'))
        desc.setObjectName('section')
        root.addWidget(desc)

        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)
        self.radios = {}
        idx = 0
        for code, name in zip(LANGS, LANGUAGE_NAMES):
            if code == 'ar':
                continue  # 阿拉伯语(RTL) 已下线
            rb = QRadioButton(name)
            rb.setObjectName('lang_' + code)
            rb.setChecked(code == cur)
            self.group.addButton(rb, idx)
            self.radios[code] = rb
            grid.addWidget(rb, idx // 2, idx % 2)
            idx += 1
        root.addLayout(grid)
        root.addWidget(_hline())

        ok = QPushButton(T('btn_ok'))
        cancel = QPushButton(T('btn_cancel'))
        cancel.setObjectName('ghost')
        ok.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        hb = QHBoxLayout()
        hb.addStretch(1)
        hb.addWidget(cancel)
        hb.addWidget(ok)
        root.addLayout(hb)

    def selected_lang(self):
        for code, rb in self.radios.items():
            if rb.isChecked():
                return code
        return current_language()


class SoftwareInfoDialog(QDialog):
    """关于 -> 软件功能介绍: 三项功能 + 软件由来。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(T('dlg_software_title'))
        self.setStyleSheet(CARD_QSS())
        self.setMinimumWidth(640)
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(12)

        title = QLabel(T('dlg_software_title'))
        title.setObjectName('title')
        root.addWidget(title)
        head = QLabel(T('software_feature_head'))
        head.setObjectName('section')
        root.addWidget(head)

        cards = QGridLayout()
        cards.setHorizontalSpacing(12)
        cards.setVerticalSpacing(12)
        cards.setColumnStretch(0, 1)
        cards.setColumnStretch(1, 1)
        for i in range(1, 5):
            card = QFrame()
            card.setObjectName('featcard')
            cv = QVBoxLayout(card)
            cv.setContentsMargins(13, 12, 13, 12)
            cv.setSpacing(6)
            headrow = QHBoxLayout()
            headrow.setSpacing(9)
            num = QLabel(str(i))
            num.setObjectName('cardnum')
            num.setFixedSize(24, 24)
            num.setAlignment(Qt.AlignCenter)
            ct = QLabel(T('software_card%d_title' % i))
            ct.setObjectName('cardtitle')
            headrow.addWidget(num)
            headrow.addWidget(ct, 1)
            desc = QLabel(T('software_card%d_desc' % i))
            desc.setObjectName('carddesc')
            desc.setWordWrap(True)
            cv.addLayout(headrow)
            cv.addWidget(desc)
            cards.addWidget(card, (i - 1) // 2, (i - 1) % 2)
        root.addLayout(cards)
        root.addWidget(_hline())

        why = QLabel(T('software_why_head'))
        why.setObjectName('whyhead')
        root.addWidget(why)
        body = QLabel(T('software_why_text'))
        body.setObjectName('whytext')
        body.setWordWrap(True)
        root.addWidget(body)

        btn = QPushButton(T('btn_ok'))
        btn.setFixedWidth(110)
        btn.clicked.connect(self.accept)
        hb = QHBoxLayout()
        hb.addStretch(1)
        hb.addWidget(btn)
        root.addSpacing(6)
        root.addLayout(hb)


class SrtHelpDialog(QDialog):
    """如何获得大疆无人机字幕: 五个步骤 + 结果说明。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(T('dlg_srt_help_title'))
        self.setStyleSheet(CARD_QSS())
        self.setMinimumWidth(980)
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(12)

        title = QLabel(T('dlg_srt_help_title'))
        title.setObjectName('title')
        root.addWidget(title)
        desc = QLabel(T('srt_help_desc'))
        desc.setObjectName('subtitle')
        desc.setWordWrap(True)
        root.addWidget(desc)
        root.addWidget(_hline())

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(11)
        for i in range(1, 6):
            num = QLabel(str(i))
            num.setObjectName('stepno')
            num.setFixedSize(26, 26)
            num.setAlignment(Qt.AlignCenter)
            text = QLabel(T('srt_step%d' % i))
            text.setObjectName('steptext')
            text.setWordWrap(True)
            grid.addWidget(num, i - 1, 0, Qt.AlignTop)
            grid.addWidget(text, i - 1, 1)
        grid.setColumnStretch(1, 1)

        # 左侧五步说明, 右侧 exe 目录下的 dji.jpg 示意图
        body = QHBoxLayout()
        body.setSpacing(22)
        body.addLayout(grid, 1)
        col = QVBoxLayout()
        col.setSpacing(7)
        col.addWidget(_help_image_label(IMG_DJI), 0, Qt.AlignCenter)
        cap = QLabel(T('srt_help_img_cap'))
        cap.setObjectName('imgcap')
        cap.setAlignment(Qt.AlignCenter)
        cap.setWordWrap(True)
        col.addWidget(cap)
        col.addStretch(1)
        body.addLayout(col)
        root.addLayout(body)

        result = QLabel(T('srt_help_result'))
        result.setObjectName('tip')
        result.setWordWrap(True)
        root.addWidget(result)

        btn = QPushButton(T('btn_ok'))
        btn.setFixedWidth(110)
        btn.clicked.connect(self.accept)
        hb = QHBoxLayout()
        hb.addStretch(1)
        hb.addWidget(btn)
        root.addSpacing(4)
        root.addLayout(hb)


class DonateDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(T('dlg_donate_title'))
        self.setStyleSheet(CARD_QSS())
        self.setMinimumWidth(620)
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(12)

        title = QLabel(T('dlg_donate_title'))
        title.setObjectName('title')
        root.addWidget(title)
        tip = QLabel(T('donate_tip'))
        tip.setObjectName('tip')
        tip.setWordWrap(True)
        root.addWidget(tip)
        root.addWidget(_hline())

        # 两张二维码并排, 每张上方紧邻标注打赏去向
        qr = QHBoxLayout()
        qr.setSpacing(26)
        for label_key, filename, sub in (
                ('donate_kofi', QR_KOFI, 'Ko-Fi'),
                ('donate_alipay_qr', QR_ALIPAY, T('label_alipay'))):
            col = QVBoxLayout()
            col.setSpacing(7)
            head = QLabel(T(label_key))
            head.setObjectName('qrsection')
            head.setAlignment(Qt.AlignCenter)
            col.addWidget(head)
            col.addWidget(_qr_label(filename), 0, Qt.AlignCenter)
            foot = QLabel(sub)
            foot.setObjectName('qrsub')
            foot.setAlignment(Qt.AlignCenter)
            col.addWidget(foot)
            col.addStretch(1)
            qr.addLayout(col)
        root.addLayout(qr)

        btn = QPushButton(T('btn_ok'))
        btn.setFixedWidth(110)
        btn.clicked.connect(self.accept)
        hb = QHBoxLayout()
        hb.addStretch(1)
        hb.addWidget(btn)
        root.addSpacing(6)
        root.addLayout(hb)

