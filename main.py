# -*- coding: utf-8 -*-
"""
AI 学习宝典 v2.0 - 主程序
- 字体可调（A-/A+ 与滑块，持久化）
- 现代化卡片 UI
- 章节/练习/考试/错题/进度 全功能
"""
import sys
import os
import json
import random
from datetime import datetime

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QListWidget, QListWidgetItem, QTextBrowser,
    QRadioButton, QCheckBox, QButtonGroup, QMessageBox,
    QProgressBar, QFrame, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QSplitter, QSlider,
    QToolButton, QSizePolicy
)

from chapters import CHAPTERS
from questions import QUESTIONS

APP_VERSION = "v2.1"

# ============= 用户数据持久化 =============
def get_data_dir():
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return base

DATA_FILE = os.path.join(get_data_dir(), "userdata.json")

def load_userdata():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                d = json.load(f)
                # 兼容旧版
                d.setdefault("chapter_read", {})
                d.setdefault("chapter_done", {})
                d.setdefault("wrong_book", [])
                d.setdefault("exam_history", [])
                d.setdefault("settings", {})
                d["settings"].setdefault("font_scale", 100)  # 字体百分比
                return d
        except Exception:
            pass
    return {
        "chapter_read": {},
        "chapter_done": {},
        "wrong_book": [],
        "exam_history": [],
        "settings": {"font_scale": 100},
    }

def save_userdata(data):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("保存失败:", e)


# ============= 全局样式 =============
def build_qss(scale=100):
    """根据字体缩放生成全局 QSS。scale=100 表示 100%。"""
    s = scale / 100.0
    f13 = max(11, int(13 * s))
    f14 = max(12, int(14 * s))
    f15 = max(13, int(15 * s))
    f16 = max(14, int(16 * s))
    f18 = max(16, int(18 * s))
    f22 = max(18, int(22 * s))

    return f"""
QMainWindow, QWidget {{ background: #f5f7fb; }}

QTabWidget::pane {{
    border: none; background: transparent; top: -1px;
}}
QTabBar::tab {{
    padding: 12px 28px; background: #eef1f7;
    color: #57606f;
    border: none;
    border-top-left-radius: 8px; border-top-right-radius: 8px;
    font-size: {f15}px; font-weight: 600;
    margin-right: 4px;
}}
QTabBar::tab:hover {{ background: #dfe6f1; color: #2f3542; }}
QTabBar::tab:selected {{
    background: white; color: #3742fa;
    border-bottom: 3px solid #3742fa;
}}

QListWidget {{
    background: white; border: 1px solid #e3e7ee; border-radius: 10px;
    padding: 8px; font-size: {f14}px; outline: none;
}}
QListWidget::item {{ padding: 12px 10px; border-radius: 6px; margin: 2px 0; }}
QListWidget::item:hover {{ background: #eef1f7; }}
QListWidget::item:selected {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #3742fa, stop:1 #5352ed);
    color: white;
}}

QPushButton {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #3742fa, stop:1 #2f37d6);
    color: white; border: none; border-radius: 8px;
    padding: 10px 22px; font-size: {f14}px; font-weight: 600;
}}
QPushButton:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #5352ed, stop:1 #3742fa);
}}
QPushButton:pressed {{ background: #2f37d6; }}
QPushButton:disabled {{ background: #c5cad6; color: #f1f2f6; }}

QPushButton#secondary {{
    background: white; color: #2f3542; border: 1px solid #d2d8e3;
}}
QPushButton#secondary:hover {{ background: #f1f3f9; border-color: #3742fa; color: #3742fa; }}

QPushButton#success {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #2ed573, stop:1 #20bf6b);
}}
QPushButton#success:hover {{ background: #20bf6b; }}

QPushButton#danger {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #ff6b6b, stop:1 #ee5253);
}}
QPushButton#danger:hover {{ background: #ee5253; }}

QPushButton#warn {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #ffa502, stop:1 #ff7f50);
}}
QPushButton#warn:hover {{ background: #ff7f50; }}

QToolButton {{
    background: white; color: #2f3542; border: 1px solid #d2d8e3;
    border-radius: 6px; padding: 4px 10px; font-size: {f13}px; font-weight: 600;
}}
QToolButton:hover {{ background: #eef1f7; border-color: #3742fa; color: #3742fa; }}

QTextBrowser {{
    background: white; border: 1px solid #e3e7ee; border-radius: 10px;
    padding: 18px; font-size: {f15}px; selection-background-color: #5352ed;
}}

QLabel#title {{ font-size: {f22}px; font-weight: 700; color: #2f3542; }}
QLabel#subtitle {{ font-size: {f14}px; color: #57606f; }}
QLabel#bigScore {{ font-size: 56px; font-weight: 800; color: #3742fa; }}

QFrame#card {{
    background: white; border: 1px solid #e3e7ee; border-radius: 12px;
}}
QFrame#statCard {{
    background: white; border: none; border-radius: 14px;
}}

QProgressBar {{
    border: none; border-radius: 6px; background: #eef1f7;
    text-align: center; height: 22px; color: #2f3542;
    font-size: {f13}px; font-weight: 600;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #2ed573, stop:1 #20bf6b);
    border-radius: 6px;
}}

QTableWidget {{
    background: white; border: 1px solid #e3e7ee; border-radius: 10px;
    gridline-color: #f1f3f9; font-size: {f14}px; outline: none;
}}
QTableWidget::item {{ padding: 8px; }}
QTableWidget::item:selected {{ background: #eef1f7; color: #2f3542; }}
QHeaderView::section {{
    background: #f7f9fc; padding: 10px 8px; border: none;
    border-bottom: 2px solid #e3e7ee; font-weight: 700;
    color: #2f3542; font-size: {f13}px;
}}

QSlider::groove:horizontal {{
    border: none; height: 6px; background: #eef1f7; border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: #3742fa; border: 2px solid white; width: 16px; height: 16px;
    margin: -6px 0; border-radius: 9px;
}}
QSlider::sub-page:horizontal {{ background: #3742fa; border-radius: 3px; }}

QRadioButton, QCheckBox {{
    font-size: {f15}px; color: #2f3542; padding: 8px 4px; spacing: 8px;
}}
QRadioButton::indicator, QCheckBox::indicator {{ width: 18px; height: 18px; }}

QScrollBar:vertical {{
    background: #f5f7fb; width: 10px; border: none;
}}
QScrollBar::handle:vertical {{
    background: #c5cad6; border-radius: 5px; min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: #a4b0be; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""


# ============= 答题视图 =============
class QuizView(QWidget):
    def __init__(self, title, questions, on_finish, font_scale=100,
                 show_explain=True, time_limit=None, parent=None):
        super().__init__(parent)
        self.title = title
        self.questions = questions
        self.on_finish = on_finish
        self.show_explain = show_explain
        self.time_limit = time_limit
        self.font_scale = font_scale
        self.current = 0
        self.user_answers = [None] * len(questions)
        self.start_time = datetime.now()
        self.timer = None
        self._build_ui()
        self._render_question()
        if time_limit:
            self._start_timer()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(14)

        # 顶部
        top = QHBoxLayout()
        self.title_label = QLabel(self.title)
        self.title_label.setObjectName("title")
        self.progress_label = QLabel("")
        self.progress_label.setObjectName("subtitle")
        self.timer_label = QLabel("")
        self.timer_label.setStyleSheet(
            "color:#ff4757;font-size:18px;font-weight:700;"
            "background:#fff0f0;padding:6px 14px;border-radius:6px;"
        )
        top.addWidget(self.title_label)
        top.addStretch()
        top.addWidget(self.progress_label)
        top.addSpacing(20)
        top.addWidget(self.timer_label)
        layout.addLayout(top)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(len(self.questions))
        self.progress_bar.setFormat("%v / %m")
        layout.addWidget(self.progress_bar)

        # 题目卡片
        q_card = QFrame()
        q_card.setObjectName("card")
        q_layout = QVBoxLayout(q_card)
        q_layout.setContentsMargins(0, 0, 0, 0)
        self.question_browser = QTextBrowser()
        self.question_browser.setMinimumHeight(150)
        self.question_browser.setMaximumHeight(220)
        q_layout.addWidget(self.question_browser)
        layout.addWidget(q_card)

        # 选项区
        opt_card = QFrame()
        opt_card.setObjectName("card")
        opt_outer = QVBoxLayout(opt_card)
        opt_outer.setContentsMargins(20, 16, 20, 16)
        self.options_widget = QWidget()
        self.options_layout = QVBoxLayout(self.options_widget)
        self.options_layout.setSpacing(6)
        self.options_layout.setContentsMargins(0, 0, 0, 0)
        opt_outer.addWidget(self.options_widget)
        layout.addWidget(opt_card)

        # 解析
        self.explain_label = QLabel("")
        self.explain_label.setWordWrap(True)
        self.explain_label.setTextFormat(Qt.RichText)
        self.explain_label.setStyleSheet(
            "background:#fffbe7;border:1px solid #ffd54f;"
            "border-radius:8px;padding:14px;font-size:14px;color:#2f3542;"
        )
        self.explain_label.hide()
        layout.addWidget(self.explain_label)

        layout.addStretch()

        # 底部按钮
        bottom = QHBoxLayout()
        self.back_btn = QPushButton("← 返回")
        self.back_btn.setObjectName("secondary")
        self.back_btn.clicked.connect(self._on_back)
        self.prev_btn = QPushButton("上一题")
        self.prev_btn.setObjectName("secondary")
        self.prev_btn.clicked.connect(self._prev)
        self.submit_btn = QPushButton("提交答案")
        self.submit_btn.clicked.connect(self._submit_answer)
        self.next_btn = QPushButton("下一题 →")
        self.next_btn.clicked.connect(self._next)
        self.finish_btn = QPushButton("✓ 交卷")
        self.finish_btn.setObjectName("success")
        self.finish_btn.clicked.connect(self._finish)

        for b in [self.back_btn, self.prev_btn, self.submit_btn, self.next_btn, self.finish_btn]:
            b.setMinimumHeight(40)
            b.setMinimumWidth(96)

        bottom.addWidget(self.back_btn)
        bottom.addStretch()
        bottom.addWidget(self.prev_btn)
        bottom.addWidget(self.submit_btn)
        bottom.addWidget(self.next_btn)
        bottom.addWidget(self.finish_btn)
        layout.addLayout(bottom)

    def _start_timer(self):
        self.remaining = self.time_limit
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(1000)
        self._update_timer_label()

    def _tick(self):
        self.remaining -= 1
        self._update_timer_label()
        if self.remaining <= 0:
            self.timer.stop()
            QMessageBox.information(self, "时间到", "考试时间结束，自动交卷")
            self._finish()

    def _update_timer_label(self):
        if self.timer_label:
            m = self.remaining // 60
            s = self.remaining % 60
            self.timer_label.setText(f"⏱ {m:02d}:{s:02d}")

    def _render_question(self):
        if not self.questions:
            self.question_browser.setHtml("<i>没有题目</i>")
            return
        q = self.questions[self.current]
        self.progress_label.setText(f"第 {self.current + 1} / {len(self.questions)} 题")
        self.progress_bar.setValue(self.current + 1)

        type_tag = {"single": "单选题", "multi": "多选题", "judge": "判断题"}.get(q["type"], "")
        tag_color = {"single": "#3742fa", "multi": "#ff6348", "judge": "#2ed573"}.get(q["type"], "#3742fa")
        s = self.font_scale / 100.0
        qfs = max(15, int(17 * s))
        html = f"""
        <div style='padding:14px 18px;'>
          <div style='display:inline-block;font-size:13px;color:white;
               background:{tag_color};padding:3px 12px;border-radius:12px;
               margin-bottom:10px;font-weight:600;'>{type_tag}</div>
          <div style='font-size:{qfs}px;font-weight:600;color:#2f3542;line-height:1.7;'>
            {q["q"]}
          </div>
        </div>
        """
        self.question_browser.setHtml(html)

        # 清空旧选项
        while self.options_layout.count():
            item = self.options_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        opt_fs = max(14, int(15 * s))
        opt_style = f"font-size:{opt_fs}px;padding:10px 8px;color:#2f3542;"
        if q["type"] == "multi":
            self.option_widgets = []
            for i, opt in enumerate(q["options"]):
                cb = QCheckBox(f"{chr(65+i)}.  {opt}")
                cb.setStyleSheet(opt_style)
                if self.user_answers[self.current] is not None:
                    if i in self.user_answers[self.current]:
                        cb.setChecked(True)
                self.options_layout.addWidget(cb)
                self.option_widgets.append(cb)
        else:
            self.option_group = QButtonGroup(self)
            self.option_widgets = []
            for i, opt in enumerate(q["options"]):
                rb = QRadioButton(f"{chr(65+i)}.  {opt}")
                rb.setStyleSheet(opt_style)
                if self.user_answers[self.current] == i:
                    rb.setChecked(True)
                self.option_group.addButton(rb, i)
                self.options_layout.addWidget(rb)
                self.option_widgets.append(rb)

        self.explain_label.hide()
        self._update_buttons()

    def _update_buttons(self):
        self.prev_btn.setEnabled(self.current > 0)
        is_last = (self.current == len(self.questions) - 1)
        self.next_btn.setVisible(not is_last)
        self.finish_btn.setVisible(is_last)
        self.submit_btn.setVisible(self.show_explain and self.user_answers[self.current] is None)

    def _collect_answer(self):
        q = self.questions[self.current]
        if q["type"] == "multi":
            return [i for i, w in enumerate(self.option_widgets) if w.isChecked()]
        else:
            for i, w in enumerate(self.option_widgets):
                if w.isChecked():
                    return i
            return None

    def _submit_answer(self):
        ans = self._collect_answer()
        if ans is None or (isinstance(ans, list) and not ans):
            QMessageBox.warning(self, "提示", "请先选择答案")
            return
        self.user_answers[self.current] = ans
        if self.show_explain:
            self._show_explain()
        self._update_buttons()

    def _show_explain(self):
        q = self.questions[self.current]
        my = self.user_answers[self.current]
        correct = q["answer"]
        if q["type"] == "multi":
            is_right = (sorted(my) == sorted(correct))
            correct_str = "、".join(chr(65+i) for i in correct)
        else:
            is_right = (my == correct)
            correct_str = chr(65 + correct)

        if is_right:
            head = "✓ 回答正确"
            color = "#2ed573"
            bg = "#e8f9ee"
        else:
            head = f"✗ 回答错误，正确答案：{correct_str}"
            color = "#ff4757"
            bg = "#fff0f0"

        self.explain_label.setStyleSheet(
            f"background:{bg};border-left:4px solid {color};"
            f"border-radius:8px;padding:14px;font-size:14px;color:#2f3542;"
        )
        html = (f"<div style='color:{color};font-weight:700;font-size:15px;margin-bottom:8px;'>{head}</div>"
                f"<div style='line-height:1.7;'>💡 解析：{q['explain']}</div>")
        self.explain_label.setText(html)
        self.explain_label.show()

    def _save_current(self):
        ans = self._collect_answer()
        if ans is not None and not (isinstance(ans, list) and not ans):
            self.user_answers[self.current] = ans

    def _prev(self):
        self._save_current()
        if self.current > 0:
            self.current -= 1
            self._render_question()

    def _next(self):
        self._save_current()
        if self.current < len(self.questions) - 1:
            self.current += 1
            self._render_question()

    def _finish(self):
        self._save_current()
        if self.timer:
            self.timer.stop()
        unanswered = sum(1 for a in self.user_answers if a is None or (isinstance(a, list) and not a))
        if unanswered > 0:
            ret = QMessageBox.question(self, "确认交卷",
                f"还有 {unanswered} 题未答，确认交卷？",
                QMessageBox.Yes | QMessageBox.No)
            if ret != QMessageBox.Yes:
                if self.time_limit and self.timer:
                    self.timer.start(1000)
                return
        correct_count = 0
        wrong_items = []
        for i, q in enumerate(self.questions):
            ua = self.user_answers[i]
            if ua is None:
                wrong_items.append((q, ua))
                continue
            if q["type"] == "multi":
                if isinstance(ua, list) and sorted(ua) == sorted(q["answer"]):
                    correct_count += 1
                else:
                    wrong_items.append((q, ua))
            else:
                if ua == q["answer"]:
                    correct_count += 1
                else:
                    wrong_items.append((q, ua))
        duration = int((datetime.now() - self.start_time).total_seconds())
        self.on_finish(correct_count, len(self.questions), wrong_items, duration)

    def _on_back(self):
        ret = QMessageBox.question(self, "确认返回", "返回会丢失当前答题进度，确认？",
            QMessageBox.Yes | QMessageBox.No)
        if ret == QMessageBox.Yes:
            if self.timer:
                self.timer.stop()
            self.on_finish(None, None, None, None)


# ============= 主窗口 =============
class MainWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.setWindowTitle(f"🎓 AI 学习宝典 {APP_VERSION}")
        self.resize(1240, 820)
        self.userdata = load_userdata()
        self.font_scale = self.userdata["settings"].get("font_scale", 100)
        self._build_ui()
        self._apply_font_scale()

    # ========== 字体调节 ==========
    def _apply_font_scale(self):
        scale = self.font_scale
        # QSS
        self.app.setStyleSheet(build_qss(scale))
        # 全局字体
        base_pt = max(9, int(10.5 * scale / 100))
        f = QFont("Microsoft YaHei", base_pt)
        self.app.setFont(f)
        # 持久化
        self.userdata["settings"]["font_scale"] = scale
        save_userdata(self.userdata)
        # 刷新当前章节内容
        if hasattr(self, 'chapter_list') and self.chapter_list.currentRow() >= 0:
            self._on_chapter_selected(self.chapter_list.currentRow())
        # 刷新错题本
        if hasattr(self, 'wrong_browser'):
            self._refresh_wrong_book()
        # 标签
        if hasattr(self, 'font_label'):
            self.font_label.setText(f"字号 {scale}%")
        if hasattr(self, 'font_slider'):
            self.font_slider.blockSignals(True)
            self.font_slider.setValue(scale)
            self.font_slider.blockSignals(False)

    def _font_decrease(self):
        self.font_scale = max(80, self.font_scale - 10)
        self._apply_font_scale()

    def _font_increase(self):
        self.font_scale = min(180, self.font_scale + 10)
        self._apply_font_scale()

    def _font_reset(self):
        self.font_scale = 100
        self._apply_font_scale()

    def _font_slider_changed(self, val):
        self.font_scale = val
        self._apply_font_scale()

    # ========== UI ==========
    def _build_ui(self):
        central = QWidget()
        v = QVBoxLayout(central)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        # 顶部条（标题+字体调节）
        top_bar = QWidget()
        top_bar.setStyleSheet(
            "background:qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #3742fa, stop:1 #5352ed);"
        )
        top_bar.setFixedHeight(56)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(24, 0, 24, 0)

        brand = QLabel("🎓  AI 学习宝典")
        brand.setStyleSheet("color:white;font-size:20px;font-weight:700;")
        top_layout.addWidget(brand)

        ver = QLabel(APP_VERSION)
        ver.setStyleSheet(
            "color:white;background:rgba(255,255,255,0.2);"
            "padding:3px 10px;border-radius:10px;font-size:12px;"
        )
        top_layout.addWidget(ver)
        top_layout.addStretch()

        # 字体控件
        font_label_static = QLabel("字号")
        font_label_static.setStyleSheet("color:white;font-size:13px;")
        top_layout.addWidget(font_label_static)

        btn_dec = QToolButton()
        btn_dec.setText("A-")
        btn_dec.clicked.connect(self._font_decrease)
        top_layout.addWidget(btn_dec)

        self.font_slider = QSlider(Qt.Horizontal)
        self.font_slider.setRange(80, 180)
        self.font_slider.setValue(self.font_scale)
        self.font_slider.setFixedWidth(140)
        self.font_slider.setSingleStep(10)
        self.font_slider.setPageStep(10)
        self.font_slider.valueChanged.connect(self._font_slider_changed)
        top_layout.addWidget(self.font_slider)

        btn_inc = QToolButton()
        btn_inc.setText("A+")
        btn_inc.clicked.connect(self._font_increase)
        top_layout.addWidget(btn_inc)

        self.font_label = QLabel(f"{self.font_scale}%")
        self.font_label.setStyleSheet(
            "color:white;background:rgba(255,255,255,0.2);"
            "padding:3px 10px;border-radius:6px;font-size:12px;min-width:48px;"
        )
        self.font_label.setAlignment(Qt.AlignCenter)
        top_layout.addWidget(self.font_label)

        btn_reset = QToolButton()
        btn_reset.setText("重置")
        btn_reset.clicked.connect(self._font_reset)
        top_layout.addWidget(btn_reset)

        v.addWidget(top_bar)

        # Tab 区
        self.tab = QTabWidget()
        self.tab.setDocumentMode(True)
        self.tab.setTabPosition(QTabWidget.North)

        self.home_page = QWidget()
        self.chapter_page = QWidget()
        self.exam_page = QWidget()
        self.wrong_page = QWidget()
        self.stats_page = QWidget()

        self.tab.addTab(self.home_page, "🏠  首页")
        self.tab.addTab(self.chapter_page, "📚  章节学习")
        self.tab.addTab(self.exam_page, "🎯  模拟考试")
        self.tab.addTab(self.wrong_page, "📝  错题本")
        self.tab.addTab(self.stats_page, "📊  学习进度")

        self.tab.currentChanged.connect(self._on_tab_changed)
        v.addWidget(self.tab)

        self.setCentralWidget(central)

        self._build_home()
        self._build_chapter_page()
        self._build_exam_page()
        self._build_wrong_page()
        self._build_stats_page()

    def _on_tab_changed(self, idx):
        if idx == 0:
            self._refresh_home_stats()
        elif idx == 1:
            self._refresh_chapter_list()
        elif idx == 2:
            self._refresh_exam_history()
        elif idx == 3:
            self._refresh_wrong_book()
        elif idx == 4:
            self._refresh_stats()

    # ---------- 首页 ----------
    def _build_home(self):
        layout = QVBoxLayout(self.home_page)
        layout.setContentsMargins(48, 36, 48, 36)
        layout.setSpacing(22)

        # 大标题
        title = QLabel("AI 学习宝典")
        title.setStyleSheet("font-size:34px;font-weight:800;color:#2f3542;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("LLM · Prompt · RAG · Agent · MCP · 产品方法 · 商业化  ——  10 章 350 题 · 8.5 万字干货 · 完全离线可用")
        subtitle.setStyleSheet("font-size:15px;color:#57606f;")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        # 数据统计卡片
        stat_layout = QHBoxLayout()
        stat_layout.setSpacing(18)
        self.stat_chapters = self._make_stat_card("📚", "章节学完", "0 / 10", "#3742fa")
        self.stat_questions = self._make_stat_card("✏️", "练习总数", "0 题", "#2ed573")
        self.stat_score = self._make_stat_card("🎯", "考试最高分", "未考试", "#ff6348")
        self.stat_wrong = self._make_stat_card("📝", "错题待消化", "0 题", "#ffa502")
        stat_layout.addWidget(self.stat_chapters)
        stat_layout.addWidget(self.stat_questions)
        stat_layout.addWidget(self.stat_score)
        stat_layout.addWidget(self.stat_wrong)
        layout.addLayout(stat_layout)

        # 入口大按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(18)

        btn1 = QPushButton("📖  开始章节学习")
        btn1.setMinimumHeight(72)
        btn1.setStyleSheet("font-size:18px;border-radius:12px;")
        btn1.clicked.connect(lambda: self.tab.setCurrentIndex(1))

        btn2 = QPushButton("🎯  模拟考试")
        btn2.setMinimumHeight(72)
        btn2.setObjectName("danger")
        btn2.setStyleSheet("font-size:18px;border-radius:12px;")
        btn2.clicked.connect(lambda: self.tab.setCurrentIndex(2))

        btn3 = QPushButton("📝  我的错题")
        btn3.setMinimumHeight(72)
        btn3.setObjectName("warn")
        btn3.setStyleSheet("font-size:18px;border-radius:12px;")
        btn3.clicked.connect(lambda: self.tab.setCurrentIndex(3))

        btn_layout.addWidget(btn1)
        btn_layout.addWidget(btn2)
        btn_layout.addWidget(btn3)
        layout.addLayout(btn_layout)

        # 学习路径说明卡
        tip_card = QFrame()
        tip_card.setObjectName("card")
        tip_layout = QVBoxLayout(tip_card)
        tip_layout.setContentsMargins(24, 18, 24, 18)
        tip_title = QLabel("💡 推荐学习路径")
        tip_title.setStyleSheet("font-size:16px;font-weight:700;color:#2f3542;margin-bottom:6px;")
        tip_layout.addWidget(tip_title)
        tip = QLabel(
            "1. <b>顺序通读 10 章</b>，每章配套 6 大板块（核心概念 / 底层原理 / 行业现状 / 实战案例 / 工具方法 / 学习要点）<br>"
            "2. 每章读完点击 <b>「本章练习」</b>，做 35 道题巩固，错题自动入错题本<br>"
            "3. 全部章节学完后参加 <b>「模拟考试」</b>（50 题 / 90 分钟），看真实掌握度<br>"
            "4. 反复刷 <b>「错题本」</b>直到清空，本次学习就毕业了"
        )
        tip.setWordWrap(True)
        tip.setTextFormat(Qt.RichText)
        tip.setStyleSheet("font-size:14px;color:#57606f;line-height:1.85;")
        tip_layout.addWidget(tip)
        layout.addWidget(tip_card)

        layout.addStretch()
        self._refresh_home_stats()

    def _make_stat_card(self, icon, label, value, color):
        f = QFrame()
        f.setObjectName("statCard")
        f.setStyleSheet(
            f"QFrame#statCard{{background:white;border-radius:14px;"
            f"border-left:5px solid {color};}}"
        )
        v = QVBoxLayout(f)
        v.setContentsMargins(20, 16, 20, 16)
        v.setSpacing(8)
        l1 = QLabel(f"{icon}  {label}")
        l1.setStyleSheet("font-size:13px;color:#57606f;font-weight:600;")
        l2 = QLabel(value)
        l2.setStyleSheet(f"font-size:28px;font-weight:800;color:{color};")
        l2.setObjectName("statValue")
        v.addWidget(l1)
        v.addWidget(l2)
        f.setMinimumHeight(110)
        return f

    def _refresh_home_stats(self):
        read_count = sum(1 for v in self.userdata["chapter_read"].values() if v)
        total_done = sum(d.get("total", 0) for d in self.userdata["chapter_done"].values())
        max_score = 0
        if self.userdata["exam_history"]:
            max_score = max(e["score"] for e in self.userdata["exam_history"])

        for card, value in [
            (self.stat_chapters, f"{read_count} / 10"),
            (self.stat_questions, f"{total_done} 题"),
            (self.stat_score, f"{max_score} 分" if self.userdata["exam_history"] else "未考试"),
            (self.stat_wrong, f"{len(self.userdata['wrong_book'])} 题"),
        ]:
            label = card.findChild(QLabel, "statValue")
            if label:
                label.setText(value)

    # ---------- 章节学习页 ----------
    def _build_chapter_page(self):
        layout = QHBoxLayout(self.chapter_page)
        layout.setContentsMargins(20, 18, 20, 18)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(4)

        # 左侧
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 8, 0)
        left_label = QLabel("📚 章节目录")
        left_label.setObjectName("title")
        left_layout.addWidget(left_label)
        self.chapter_list = QListWidget()
        self.chapter_list.currentRowChanged.connect(self._on_chapter_selected)
        left_layout.addWidget(self.chapter_list)
        splitter.addWidget(left)

        # 右侧
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(8, 0, 0, 0)
        right_layout.setSpacing(10)

        title_row = QHBoxLayout()
        self.chapter_title = QLabel("请选择章节")
        self.chapter_title.setObjectName("title")
        title_row.addWidget(self.chapter_title)
        title_row.addStretch()
        self.chapter_status = QLabel("")
        self.chapter_status.setStyleSheet("font-size:13px;color:#57606f;")
        title_row.addWidget(self.chapter_status)
        right_layout.addLayout(title_row)

        self.chapter_content = QTextBrowser()
        self.chapter_content.setOpenExternalLinks(True)
        right_layout.addWidget(self.chapter_content)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.mark_read_btn = QPushButton("✓ 标记本章已读")
        self.mark_read_btn.setObjectName("success")
        self.mark_read_btn.setMinimumHeight(42)
        self.mark_read_btn.clicked.connect(self._mark_read)
        self.start_practice_btn = QPushButton("✏️ 本章练习（35 题）")
        self.start_practice_btn.setMinimumHeight(42)
        self.start_practice_btn.clicked.connect(self._start_chapter_practice)
        btn_row.addWidget(self.mark_read_btn)
        btn_row.addWidget(self.start_practice_btn)
        right_layout.addLayout(btn_row)

        splitter.addWidget(right)
        splitter.setSizes([300, 940])
        layout.addWidget(splitter)
        self._refresh_chapter_list()

    def _refresh_chapter_list(self):
        cur = self.chapter_list.currentRow()
        self.chapter_list.clear()
        for ch in CHAPTERS:
            cid = str(ch["id"])
            mark = "✓" if self.userdata["chapter_read"].get(cid) else "○"
            done = self.userdata["chapter_done"].get(cid, {})
            score = ""
            if done.get("total"):
                pct = int(done["correct"] / done["total"] * 100)
                score = f"   ▸ {pct}%"
            item = QListWidgetItem(f"  {mark}   {ch['title']}{score}")
            self.chapter_list.addItem(item)
        if cur >= 0:
            self.chapter_list.setCurrentRow(cur)
        else:
            self.chapter_list.setCurrentRow(0)

    def _on_chapter_selected(self, row):
        if row < 0 or row >= len(CHAPTERS):
            return
        ch = CHAPTERS[row]
        self.chapter_title.setText(ch["title"])
        cid = str(ch["id"])
        read = self.userdata["chapter_read"].get(cid)
        done = self.userdata["chapter_done"].get(cid, {})
        status_parts = []
        status_parts.append("✓ 已读" if read else "○ 未读")
        if done.get("total"):
            pct = int(done["correct"] / done["total"] * 100)
            status_parts.append(f"练习 {done['total']} 题 · 正确率 {pct}%")
        self.chapter_status.setText("  |  ".join(status_parts))
        self.chapter_content.setHtml(self._wrap_lecture_html(ch["content"]))

    def _wrap_lecture_html(self, body: str) -> str:
        s = self.font_scale / 100.0
        f15 = max(13, int(15 * s))
        f16 = max(14, int(16 * s))
        f18 = max(15, int(18 * s))
        f22 = max(17, int(22 * s))
        f13 = max(11, int(13 * s))
        css = f"""
        <style>
        body {{ font-family: 'Microsoft YaHei','PingFang SC','Segoe UI',sans-serif;
               color: #2f3542; line-height: 1.9; font-size: {f16}px;
               padding: 12px 18px; }}
        h2 {{ font-size: {f22}px; color: #3742fa; border-left: 5px solid #3742fa;
             padding: 8px 0 8px 14px; margin: 30px 0 16px 0; background: #eef1f7;
             border-radius: 0 6px 6px 0; }}
        h3 {{ font-size: {f18}px; color: #2f3542; margin: 24px 0 12px 0;
             border-bottom: 2px solid #ecf0f1; padding-bottom: 8px; }}
        h4 {{ font-size: {f16}px; color: #3742fa; margin: 18px 0 10px 0;
             font-weight: 700; }}
        p {{ margin: 10px 0; }}
        ul, ol {{ margin: 10px 0 10px 24px; padding-left: 20px; }}
        li {{ margin: 6px 0; }}
        b, strong {{ color: #ee5253; font-weight: 700; }}
        em {{ color: #5352ed; font-style: normal; font-weight: 600; }}
        blockquote {{ background: #fff8e1; border-left: 5px solid #ffa502;
                     padding: 14px 20px; margin: 16px 0; border-radius: 6px;
                     color: #57606f; }}
        pre {{ background: #2f3542; color: #f1f2f6; padding: 16px 20px;
              border-radius: 8px; font-family: 'Consolas','Courier New',monospace;
              font-size: {f13}px; line-height: 1.7; overflow-x: auto;
              margin: 14px 0; white-space: pre; }}
        code {{ background: #eef1f7; color: #ee5253; padding: 2px 7px;
               border-radius: 4px; font-family: 'Consolas','Courier New',monospace;
               font-size: {f13}px; }}
        table {{ border-collapse: collapse; margin: 16px 0; width: 100%;
                background: white; }}
        th {{ background: #3742fa; color: white; padding: 12px 14px;
             text-align: left; font-weight: 700; border: 1px solid #3742fa;
             font-size: {f15}px; }}
        td {{ padding: 11px 14px; border: 1px solid #e3e7ee;
             vertical-align: top; font-size: {f15}px; }}
        tr:nth-child(even) td {{ background: #f7f9fc; }}
        a {{ color: #3742fa; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        </style>
        """
        return f"<html><head>{css}</head><body>{body}</body></html>"

    def _mark_read(self):
        row = self.chapter_list.currentRow()
        if row < 0:
            return
        cid = str(CHAPTERS[row]["id"])
        self.userdata["chapter_read"][cid] = True
        save_userdata(self.userdata)
        self._refresh_chapter_list()
        self._refresh_home_stats()
        QMessageBox.information(self, "✓ 已标记", f"「{CHAPTERS[row]['title']}」已标记为已读")

    def _start_chapter_practice(self):
        row = self.chapter_list.currentRow()
        if row < 0:
            return
        ch = CHAPTERS[row]
        qs_raw = QUESTIONS.get(ch["id"], [])
        if not qs_raw:
            QMessageBox.warning(self, "提示", "本章暂无题目")
            return
        qs = []
        for i, q in enumerate(qs_raw):
            qq = dict(q)
            qq["_src"] = {"chapter": ch["id"], "idx": i}
            qs.append(qq)
        self._open_quiz(f"📝 {ch['title']} - 章节练习", qs,
                        show_explain=True, time_limit=None,
                        ctx={"type": "chapter", "chapter_id": ch["id"]})

    # ---------- 模拟考试 ----------
    def _build_exam_page(self):
        layout = QVBoxLayout(self.exam_page)
        layout.setContentsMargins(48, 32, 48, 32)
        layout.setSpacing(18)

        title = QLabel("🎯 模拟考试")
        title.setObjectName("title")
        layout.addWidget(title)

        # 规则说明卡
        desc_card = QFrame()
        desc_card.setObjectName("card")
        dl = QVBoxLayout(desc_card)
        dl.setContentsMargins(22, 18, 22, 18)
        rule_title = QLabel("📋 考试规则")
        rule_title.setStyleSheet("font-size:16px;font-weight:700;color:#2f3542;")
        dl.addWidget(rule_title)
        desc = QLabel(
            "• <b>题量</b>：从全部 10 章随机抽 50 题 &nbsp;&nbsp; • <b>时长</b>：90 分钟<br>"
            "• <b>评分</b>：60 分及格 / 85 分良好 / 95 分优秀<br>"
            "• <b>规则</b>：考试期间不显示解析，交卷后查看完整批改<br>"
            "• <b>错题</b>：自动加入错题本，可在错题本页反复重做"
        )
        desc.setTextFormat(Qt.RichText)
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size:14px;color:#57606f;line-height:1.95;")
        dl.addWidget(desc)
        layout.addWidget(desc_card)

        # 历史成绩
        history_label = QLabel("📈 历史考试记录")
        history_label.setStyleSheet("font-size:18px;font-weight:700;color:#2f3542;")
        layout.addWidget(history_label)

        self.exam_history_table = QTableWidget(0, 4)
        self.exam_history_table.setHorizontalHeaderLabels(["📅 日期", "🏆 得分", "📝 题数", "⏱ 用时"])
        self.exam_history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.exam_history_table.verticalHeader().setVisible(False)
        self.exam_history_table.setMaximumHeight(280)
        self.exam_history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.exam_history_table)

        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_quick = QPushButton("📋 快速练习  20 题  不限时")
        btn_quick.setObjectName("secondary")
        btn_quick.setMinimumHeight(56)
        btn_quick.setMinimumWidth(240)
        btn_quick.clicked.connect(self._start_quick_quiz)
        btn_exam = QPushButton("🚀 开始正式模拟考试  50 题 / 90 分钟")
        btn_exam.setObjectName("danger")
        btn_exam.setMinimumHeight(56)
        btn_exam.setMinimumWidth(310)
        btn_exam.clicked.connect(self._start_exam)
        btn_layout.addWidget(btn_quick)
        btn_layout.addWidget(btn_exam)
        layout.addLayout(btn_layout)

        self._refresh_exam_history()

    def _refresh_exam_history(self):
        self.exam_history_table.setRowCount(0)
        if not self.userdata["exam_history"]:
            self.exam_history_table.insertRow(0)
            it = QTableWidgetItem("暂无考试记录，点击下方按钮开始第一次模拟考试")
            it.setTextAlignment(Qt.AlignCenter)
            it.setForeground(QColor("#a4b0be"))
            self.exam_history_table.setItem(0, 0, it)
            self.exam_history_table.setSpan(0, 0, 1, 4)
            return
        for e in reversed(self.userdata["exam_history"]):
            r = self.exam_history_table.rowCount()
            self.exam_history_table.insertRow(r)
            self.exam_history_table.setItem(r, 0, QTableWidgetItem(e["date"]))
            score = e["score"]
            cell = QTableWidgetItem(f"{score} 分")
            if score >= 95:
                cell.setForeground(QColor("#2ed573"))
            elif score >= 85:
                cell.setForeground(QColor("#1e90ff"))
            elif score >= 60:
                cell.setForeground(QColor("#ffa502"))
            else:
                cell.setForeground(QColor("#ff4757"))
            f = cell.font(); f.setBold(True); cell.setFont(f)
            self.exam_history_table.setItem(r, 1, cell)
            self.exam_history_table.setItem(r, 2, QTableWidgetItem(f"{e['total']} 题"))
            dur = e.get("duration", 0)
            self.exam_history_table.setItem(r, 3, QTableWidgetItem(f"{dur//60} 分 {dur%60} 秒"))

    def _build_question_pool(self, n):
        pool = []
        for cid, qs in QUESTIONS.items():
            for i, q in enumerate(qs):
                qq = dict(q)
                qq["_src"] = {"chapter": cid, "idx": i}
                pool.append(qq)
        random.shuffle(pool)
        return pool[:n]

    def _start_exam(self):
        ret = QMessageBox.question(self, "确认开始",
            "开始正式模拟考试？\n\n• 50 题随机抽取\n• 限时 90 分钟\n• 不显示解析\n\n准备好了吗？",
            QMessageBox.Yes | QMessageBox.No)
        if ret != QMessageBox.Yes:
            return
        qs = self._build_question_pool(50)
        if not qs:
            QMessageBox.warning(self, "提示", "题库为空")
            return
        self._open_quiz("🎯 模拟考试", qs, show_explain=False, time_limit=90*60,
                        ctx={"type": "exam"})

    def _start_quick_quiz(self):
        qs = self._build_question_pool(20)
        if not qs:
            QMessageBox.warning(self, "提示", "题库为空")
            return
        self._open_quiz("📋 快速练习（20 题）", qs, show_explain=True, time_limit=None,
                        ctx={"type": "quick"})

    # ---------- 错题本 ----------
    def _build_wrong_page(self):
        layout = QVBoxLayout(self.wrong_page)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(14)

        top = QHBoxLayout()
        title = QLabel("📝 错题本")
        title.setObjectName("title")
        top.addWidget(title)
        self.wrong_count_label = QLabel("")
        self.wrong_count_label.setStyleSheet(
            "background:#ff6b6b;color:white;padding:4px 14px;"
            "border-radius:12px;font-size:13px;font-weight:600;"
        )
        top.addWidget(self.wrong_count_label)
        top.addStretch()
        clear_btn = QPushButton("🗑 清空错题")
        clear_btn.setObjectName("danger")
        clear_btn.clicked.connect(self._clear_wrong_book)
        practice_btn = QPushButton("✏️ 错题重做")
        practice_btn.setObjectName("warn")
        practice_btn.clicked.connect(self._practice_wrong_book)
        top.addWidget(practice_btn)
        top.addWidget(clear_btn)
        layout.addLayout(top)

        self.wrong_browser = QTextBrowser()
        self.wrong_browser.setOpenExternalLinks(False)
        layout.addWidget(self.wrong_browser)

    def _refresh_wrong_book(self):
        wb = self.userdata.get("wrong_book", [])
        if hasattr(self, 'wrong_count_label'):
            self.wrong_count_label.setText(f"共 {len(wb)} 题待消化")

        if not wb:
            self.wrong_browser.setHtml(
                "<div style='text-align:center;padding:80px 40px;color:#a4b0be;'>"
                "<div style='font-size:48px;margin-bottom:14px;'>🎉</div>"
                "<div style='font-size:18px;font-weight:600;color:#57606f;margin-bottom:8px;'>"
                "暂无错题</div>"
                "<div style='font-size:14px;color:#a4b0be;'>"
                "做题答错时会自动收录到这里，加油学习吧～</div>"
                "</div>"
            )
            return

        s = self.font_scale / 100.0
        f15 = max(13, int(15 * s))
        f14 = max(12, int(14 * s))
        f13 = max(11, int(13 * s))

        css = f"""
        <style>
        body {{ font-family:'Microsoft YaHei',sans-serif; color:#2f3542; padding: 4px; }}
        .card {{ border: 1px solid #e3e7ee; border-left: 4px solid #ff6b6b;
                 border-radius: 10px; padding: 18px 20px; margin-bottom: 14px;
                 background: white; }}
        .meta {{ font-size: {f13}px; color: #57606f; margin-bottom: 8px; }}
        .tag {{ display:inline-block; background:#3742fa; color:white;
                padding:2px 10px; border-radius:10px; font-size: 11px; font-weight: 600;
                margin-right: 8px; }}
        .q {{ font-size: {f15}px; font-weight: 600; color: #2f3542;
              margin-bottom: 12px; line-height: 1.7; }}
        .opts {{ margin: 8px 0 12px 0; font-size: {f14}px; line-height: 1.9;
                 color: #57606f; }}
        .my {{ color: #ff4757; font-weight: 600; margin: 4px 0;
               background: #fff0f0; padding: 6px 12px; border-radius: 4px; display: inline-block; }}
        .right {{ color: #2ed573; font-weight: 600; margin: 4px 0;
                  background: #e8f9ee; padding: 6px 12px; border-radius: 4px;
                  display: inline-block; margin-left: 6px; }}
        .explain {{ color: #57606f; background: #fff8e1; padding: 10px 14px;
                    border-radius: 6px; margin-top: 10px; font-size: {f14}px;
                    line-height: 1.75; border-left: 3px solid #ffa502; }}
        </style>
        """
        html = css
        type_name = {"single": "单选", "multi": "多选", "judge": "判断"}
        for i, w in enumerate(wb):
            opts = "".join(f"<div>&nbsp;&nbsp;{chr(65+j)}. {o}</div>"
                           for j, o in enumerate(w["options"]))
            ma = w.get("my_answer")
            if w["type"] == "multi":
                ma_str = "、".join(chr(65+i) for i in ma) if ma else "未作答"
                ca_str = "、".join(chr(65+i) for i in w["correct"])
            else:
                ma_str = chr(65 + ma) if ma is not None else "未作答"
                ca_str = chr(65 + w["correct"])
            tag = type_name.get(w["type"], "")
            html += f'<div class="card">'
            html += f'<div class="meta"><span class="tag">第 {w["chapter"]} 章 · {tag}</span>错题 #{i+1}</div>'
            html += f'<div class="q">{w["q"]}</div>'
            html += f'<div class="opts">{opts}</div>'
            html += f'<div><span class="my">你的答案：{ma_str}</span>'
            html += f'<span class="right">正确答案：{ca_str}</span></div>'
            html += f'<div class="explain">💡 <b>解析：</b>{w["explain"]}</div>'
            html += '</div>'
        self.wrong_browser.setHtml(html)

    def _clear_wrong_book(self):
        if not self.userdata["wrong_book"]:
            QMessageBox.information(self, "提示", "错题本已经是空的了")
            return
        ret = QMessageBox.question(self, "确认清空",
            f"确认清空全部 {len(self.userdata['wrong_book'])} 道错题？\n此操作不可恢复",
            QMessageBox.Yes | QMessageBox.No)
        if ret == QMessageBox.Yes:
            self.userdata["wrong_book"] = []
            save_userdata(self.userdata)
            self._refresh_wrong_book()
            self._refresh_home_stats()
            QMessageBox.information(self, "✓ 完成", "错题本已清空")

    def _practice_wrong_book(self):
        if not self.userdata["wrong_book"]:
            QMessageBox.information(self, "提示", "暂无错题，先去做几道练习吧")
            return
        qs = []
        for w in self.userdata["wrong_book"]:
            qs.append({
                "type": w["type"],
                "q": w["q"],
                "options": w["options"],
                "answer": w["correct"],
                "explain": w["explain"],
                "_src": {"chapter": w["chapter"], "idx": w.get("q_idx", 0)},
                "_from_wrong": True,
            })
        random.shuffle(qs)
        self._open_quiz(f"📝 错题重做（{len(qs)} 题）", qs,
                        show_explain=True, time_limit=None,
                        ctx={"type": "wrong"})

    # ---------- 学习进度 ----------
    def _build_stats_page(self):
        layout = QVBoxLayout(self.stats_page)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(16)
        title = QLabel("📊 学习进度详情")
        title.setObjectName("title")
        layout.addWidget(title)

        # 总览卡
        self.stats_overview = QLabel("")
        self.stats_overview.setStyleSheet(
            "background:white;border:1px solid #e3e7ee;border-radius:10px;"
            "padding:16px 20px;font-size:14px;color:#2f3542;line-height:1.85;"
        )
        self.stats_overview.setTextFormat(Qt.RichText)
        layout.addWidget(self.stats_overview)

        self.stats_table = QTableWidget(0, 5)
        self.stats_table.setHorizontalHeaderLabels(
            ["📚 章节", "📖 已读", "✏️ 练习", "🎯 正确率", "🕐 最近练习"]
        )
        self.stats_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.stats_table.verticalHeader().setVisible(False)
        self.stats_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.stats_table)

    def _refresh_stats(self):
        # 总览
        read_count = sum(1 for v in self.userdata["chapter_read"].values() if v)
        total_done = sum(d.get("total", 0) for d in self.userdata["chapter_done"].values())
        total_correct = sum(d.get("correct", 0) for d in self.userdata["chapter_done"].values())
        avg_pct = int(total_correct / total_done * 100) if total_done else 0
        max_score = max((e["score"] for e in self.userdata["exam_history"]), default=0)
        exam_count = len(self.userdata["exam_history"])

        overview = (
            f"📚 <b>章节进度</b>：{read_count} / 10 章已读 &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"✏️ <b>练习总量</b>：{total_done} 题，平均正确率 <b>{avg_pct}%</b><br>"
            f"🎯 <b>考试记录</b>：共 {exam_count} 次"
            f"{'，最高分 <b>' + str(max_score) + ' 分</b>' if exam_count else ''}"
            f" &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"📝 <b>错题本</b>：{len(self.userdata['wrong_book'])} 题待消化"
        )
        self.stats_overview.setText(overview)

        # 表格
        self.stats_table.setRowCount(0)
        for ch in CHAPTERS:
            cid = str(ch["id"])
            r = self.stats_table.rowCount()
            self.stats_table.insertRow(r)
            self.stats_table.setItem(r, 0, QTableWidgetItem(ch["title"]))
            read = "✓ 已读" if self.userdata["chapter_read"].get(cid) else "○ 未读"
            ri = QTableWidgetItem(read)
            ri.setForeground(QColor("#2ed573" if "✓" in read else "#a4b0be"))
            self.stats_table.setItem(r, 1, ri)
            done = self.userdata["chapter_done"].get(cid, {})
            self.stats_table.setItem(r, 2, QTableWidgetItem(str(done.get("total", 0))))
            if done.get("total"):
                pct = int(done["correct"] / done["total"] * 100)
                cell = QTableWidgetItem(f"{pct}%   ({done['correct']}/{done['total']})")
                if pct >= 80:
                    cell.setForeground(QColor("#2ed573"))
                elif pct >= 60:
                    cell.setForeground(QColor("#ffa502"))
                else:
                    cell.setForeground(QColor("#ff4757"))
                f = cell.font(); f.setBold(True); cell.setFont(f)
                self.stats_table.setItem(r, 3, cell)
            else:
                self.stats_table.setItem(r, 3, QTableWidgetItem("-"))
            self.stats_table.setItem(r, 4, QTableWidgetItem(done.get("last", "-")))

    # ---------- 答题切换 ----------
    def _open_quiz(self, title, questions, show_explain, time_limit, ctx):
        self._quiz_ctx = ctx
        self._quiz_view = QuizView(title, questions, self._on_quiz_finish,
                                   font_scale=self.font_scale,
                                   show_explain=show_explain, time_limit=time_limit)
        self._prev_central = self.centralWidget()
        self.takeCentralWidget()
        self.setCentralWidget(self._quiz_view)
        self._prev_central.setParent(None)
        self._quiz_questions = questions

    def _on_quiz_finish(self, correct, total, wrong_items, duration):
        self.setCentralWidget(self._prev_central)
        self._quiz_view = None

        if correct is None:
            return

        ctx = self._quiz_ctx

        # 收录错题
        if wrong_items:
            for q, my in wrong_items:
                if my is None or (isinstance(my, list) and not my):
                    my = None
                key = (q["_src"]["chapter"], q["_src"]["idx"])
                exists = any(
                    (w.get("chapter") == key[0] and w.get("q_idx") == key[1])
                    for w in self.userdata["wrong_book"]
                )
                if not exists:
                    self.userdata["wrong_book"].append({
                        "chapter": key[0],
                        "q_idx": key[1],
                        "type": q["type"],
                        "q": q["q"],
                        "options": q["options"],
                        "correct": q["answer"],
                        "my_answer": my,
                        "explain": q["explain"],
                    })

        if ctx["type"] == "chapter":
            cid = ctx["chapter_id"]
            done = self.userdata["chapter_done"].setdefault(str(cid), {"correct": 0, "total": 0})
            done["correct"] += correct
            done["total"] += total
            done["last"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        elif ctx["type"] == "exam":
            score = int(round(correct / total * 100))
            self.userdata["exam_history"].append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "score": score,
                "total": total,
                "duration": duration,
            })
        elif ctx["type"] == "wrong":
            answered_q_ids = set()
            for q in self._quiz_questions:
                key = (q["_src"]["chapter"], q["_src"]["idx"])
                answered_q_ids.add(key)
            wrong_keys = set((q["_src"]["chapter"], q["_src"]["idx"]) for q, _ in wrong_items)
            correct_keys = answered_q_ids - wrong_keys
            self.userdata["wrong_book"] = [
                w for w in self.userdata["wrong_book"]
                if (w.get("chapter"), w.get("q_idx")) not in correct_keys
            ]

        save_userdata(self.userdata)
        self._refresh_home_stats()
        self._refresh_chapter_list()
        self._refresh_wrong_book()
        self._refresh_stats()
        self._refresh_exam_history()

        if ctx["type"] == "exam":
            score = int(round(correct / total * 100))
            level = "🏆 优秀" if score >= 95 else "👍 良好" if score >= 85 else \
                    "✓ 及格" if score >= 60 else "✗ 不及格"
            QMessageBox.information(self, "考试结果",
                f"得分：{score} / 100\n"
                f"答对：{correct} / {total}\n"
                f"用时：{duration//60} 分 {duration%60} 秒\n"
                f"等级：{level}\n\n"
                f"答错的题已加入错题本")
        elif ctx["type"] == "wrong":
            removed = total - len(wrong_items)
            QMessageBox.information(self, "重做完成",
                f"答对：{correct} / {total}\n"
                f"正确率：{int(correct/total*100)}%\n\n"
                f"✓ 已从错题本移除 {removed} 道答对的题\n"
                f"剩余错题：{len(self.userdata['wrong_book'])} 题")
        else:
            QMessageBox.information(self, "答题完成",
                f"答对：{correct} / {total}\n"
                f"正确率：{int(correct/total*100)}%\n\n"
                f"答错的题已加入错题本")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow(app)
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
