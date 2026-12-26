import sys
import subprocess
import json
import markdown
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QTextEdit, QLineEdit, QPushButton, QLabel, QComboBox,
                               QMessageBox, QCheckBox, QFileDialog)
from PySide6.QtCore import Qt, QThread, Signal, QSettings
from PySide6.QtGui import QTextCursor
import requests
from urllib.parse import quote_plus

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
SEARCH_API_URL = "https://www.googleapis.com/customsearch/v1"


class ApiWorker(QThread):
    response_received = Signal(str, bool)
    error_occurred = Signal(str)

    def __init__(self, api_key, model, messages):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self.messages = messages

    def run(self):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": self.messages,
            "temperature": 0.3
        }

        try:
            response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            result = response.json()
            content = result['choices'][0]['message']['content']
            self.response_received.emit(content, self.contains_commands(content))
        except Exception as e:
            self.error_occurred.emit(f"API Error: {str(e)}")

    @staticmethod
    def contains_commands(text):
        return "```" in text


class SearchWorker(QThread):
    search_result = Signal(dict)
    search_error = Signal(str)

    def __init__(self, query, api_key, search_engine_id):
        super().__init__()
        self.query = query
        self.api_key = api_key
        self.search_engine_id = search_engine_id

    def run(self):
        try:
            params = {
                "q": self.query,
                "key": self.api_key,
                "cx": self.search_engine_id,
                "num": 3
            }
            response = requests.get(SEARCH_API_URL, params=params, timeout=10)
            response.raise_for_status()
            self.search_result.emit(response.json())
        except Exception as e:
            self.search_error.emit(f"Search Error: {str(e)}")


class ChatWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("DeepSeek", "Assistant")
        self.init_ui()
        self.history = []
        self.current_model = "deepseek-chat"
        self.search_enabled = False

    def init_ui(self):
        self.setWindowTitle("DeepSeek Assistant")
        self.setGeometry(100, 100, 1000, 800)

        main_widget = QWidget()
        layout = QVBoxLayout()

        # 配置区域
        config_layout = QHBoxLayout()

        # API 配置
        api_layout = QVBoxLayout()
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("DeepSeek API Key")
        self.api_key_input.setText(self.settings.value("api_key", ""))
        self.save_key_check = QCheckBox("保存API密钥")
        self.save_key_check.setChecked(True)
        api_layout.addWidget(self.api_key_input)
        api_layout.addWidget(self.save_key_check)

        # 搜索配置
        search_layout = QVBoxLayout()
        self.search_key_input = QLineEdit()
        self.search_key_input.setPlaceholderText("Google API Key")
        self.search_key_input.setText(self.settings.value("search_key", ""))
        self.engine_id_input = QLineEdit()
        self.engine_id_input.setPlaceholderText("搜索引擎ID")
        self.engine_id_input.setText(self.settings.value("engine_id", ""))
        search_layout.addWidget(self.search_key_input)
        search_layout.addWidget(self.engine_id_input)

        config_layout.addLayout(api_layout)
        config_layout.addLayout(search_layout)
        layout.addLayout(config_layout)

        # 模型选择
        model_layout = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.addItems(["deepseek-chat", "deepseek-coder"])
        self.model_combo.setCurrentText(self.settings.value("model", "deepseek-chat"))
        model_layout.addWidget(QLabel("选择模型:"))
        model_layout.addWidget(self.model_combo)
        layout.addLayout(model_layout)

        # 聊天显示
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setAcceptRichText(True)
        self.chat_display.setMarkdown("")
        layout.addWidget(self.chat_display)

        # 输入区域
        input_layout = QVBoxLayout()

        # 搜索控制
        search_control = QHBoxLayout()
        self.search_check = QCheckBox("启用搜索")
        self.search_check.stateChanged.connect(self.toggle_search)
        search_control.addWidget(self.search_check)
        search_control.addStretch()
        input_layout.addLayout(search_control)

        # 输入框和按钮
        message_layout = QHBoxLayout()
        self.user_input = QLineEdit()
        self.send_btn = QPushButton("发送 (Enter)")
        self.send_btn.setShortcut(Qt.Key_Return)
        message_layout.addWidget(self.user_input)
        message_layout.addWidget(self.send_btn)
        input_layout.addLayout(message_layout)

        layout.addLayout(input_layout)

        # 状态栏
        self.status_bar = QLabel()
        layout.addWidget(self.status_bar)

        main_widget.setLayout(layout)
        self.setCentralWidget(main_widget)

        # 连接信号
        self.send_btn.clicked.connect(self.send_message)
        self.model_combo.currentTextChanged.connect(self.update_model)
        self.api_key_input.textChanged.connect(self.save_settings)
        self.search_key_input.textChanged.connect(self.save_settings)
        self.engine_id_input.textChanged.connect(self.save_settings)
        self.model_combo.currentTextChanged.connect(self.save_settings)

    def save_settings(self):
        if self.save_key_check.isChecked():
            self.settings.setValue("api_key", self.api_key_input.text())
        self.settings.setValue("search_key", self.search_key_input.text())
        self.settings.setValue("engine_id", self.engine_id_input.text())
        self.settings.setValue("model", self.model_combo.currentText())

    def toggle_search(self, state):
        self.search_enabled = state == Qt.Checked

    def send_message(self):
        user_text = self.user_input.text().strip()
        if not user_text:
            return

        if not self.api_key_input.text():
            QMessageBox.warning(self, "警告", "请输入DeepSeek API密钥")
            return

        self.user_input.clear()
        self.add_message(f"You: {user_text}", "user")

        # 处理搜索请求
        if self.search_enabled and self.validate_search_config():
            search_query = f"搜索：{user_text}"
            self.add_message(f"System: 正在搜索: {user_text}", "system")
            self.perform_web_search(user_text)
        else:
            self.process_message(user_text)

    def validate_search_config(self):
        if not self.search_key_input.text() or not self.engine_id_input.text():
            QMessageBox.warning(self, "警告", "需要配置Google API密钥和搜索引擎ID")
            return False
        return True

    def perform_web_search(self, query):
        self.search_worker = SearchWorker(
            query,
            self.search_key_input.text(),
            self.engine_id_input.text()
        )
        self.search_worker.search_result.connect(self.handle_search_result)
        self.search_worker.search_error.connect(self.show_error)
        self.search_worker.start()
        self.status_bar.setText("正在执行网络搜索...")

    def handle_search_result(self, result):
        search_info = "网络搜索结果：\n"
        if 'items' in result:
            for idx, item in enumerate(result['items'][:3]):
                search_info += f"{idx + 1}. [{item['title']}]({item['link']})\n{item['snippet']}\n\n"
        else:
            search_info = "未找到相关搜索结果"

        self.add_message(f"System: {search_info}", "system")
        self.process_message(self.history[-1]['content'], search_context=search_info)

    def process_message(self, message, search_context=None):
        self.history.append({"role": "user", "content": message})

        if search_context:
            self.history.append({
                "role": "system",
                "content": f"网络搜索结果：\n{search_context}"
            })

        self.worker = ApiWorker(
            self.api_key_input.text(),
            self.model_combo.currentText(),
            self.history
        )
        self.worker.response_received.connect(self.handle_response)
        self.worker.error_occurred.connect(self.show_error)
        self.worker.start()

        self.status_bar.setText("正在获取DeepSeek响应...")

    def handle_response(self, response, has_commands):
        self.add_message(f"Assistant: {response}", "assistant")
        self.history.append({"role": "assistant", "content": response})

        if has_commands:
            self.handle_possible_commands(response)

        self.status_bar.clear()

    def add_message(self, text, msg_type):
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.End)

        md_text = text.replace("\n", "  \n")  # 保持Markdown换行
        html = markdown.markdown(md_text, extensions=['fenced_code', 'tables'])

        # 添加样式
        if msg_type == "user":
            style = "background: #f0f8ff; padding: 8px; border-radius: 5px;"
        elif msg_type == "assistant":
            style = "background: #f0fff0; padding: 8px; border-radius: 5px;"
        else:
            style = "background: #fff8f0; padding: 8px; border-radius: 5px;"

        formatted = f'<div style="{style} margin-bottom: 10px;">{html}</div>'

        cursor.insertHtml(formatted)
        self.chat_display.ensureCursorVisible()

    # 其他方法保持不变（handle_possible_commands, extract_commands等）


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatWindow()
    window.show()
    sys.exit(app.exec())