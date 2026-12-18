import os
import json
import threading
from pathlib import Path

import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty


KV = """
<RenanRoot>:
    orientation: "vertical"
    spacing: "8dp"
    padding: "12dp"

    canvas.before:
        Color:
            rgba: 0.055, 0.065, 0.085, 1
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: "55dp"

        Label:
            text: "[b]RENAN AI[/b] [color=00D9A6]V3[/color]"
            markup: True
            font_size: "22sp"
            halign: "left"

        Button:
            text: "SETTINGS"
            size_hint_x: None
            width: "100dp"
            on_release: root.show_settings()

    Label:
        text: "ANDROID INTELLIGENT ASSISTANT"
        size_hint_y: None
        height: "25dp"
        color: 0, 0.85, 0.65, 1
        font_size: "11sp"

    ScrollView:
        id: chat_scroll

        GridLayout:
            id: chat_area
            cols: 1
            spacing: "8dp"
            size_hint_y: None
            height: self.minimum_height
            padding: "4dp"

    Label:
        id: status
        text: root.status
        size_hint_y: None
        height: "25dp"
        color: 0, 0.85, 0.65, 1
        font_size: "12sp"

    BoxLayout:
        size_hint_y: None
        height: "55dp"
        spacing: "6dp"

        TextInput:
            id: message
            hint_text: "Message RENAN..."
            multiline: False
            on_text_validate: root.send_message()

        Button:
            text: "SEND"
            size_hint_x: None
            width: "80dp"
            on_release: root.send_message()
"""


class RenanRoot(BoxLayout):
    status = StringProperty("READY")

    def add_message(self, title, content):
        from kivy.uix.label import Label

        label = Label(
            text=f"[b]{title}[/b]\\n{content}",
            markup=True,
            size_hint_y=None,
            halign="left",
            valign="middle",
            padding=("10dp", "10dp")
        )

        label.bind(
            width=lambda obj, value:
            setattr(obj, "text_size", (value, None))
        )

        label.bind(
            texture_size=lambda obj, value:
            setattr(obj, "height", value[1] + 20)
        )

        self.ids.chat_area.add_widget(label)

        Clock.schedule_once(
            lambda dt: setattr(
                self.ids.chat_scroll,
                "scroll_y",
                0
            ),
            0.1
        )

    def send_message(self):
        message = self.ids.message.text.strip()

        if not message:
            return

        self.ids.message.text = ""
        self.add_message("YOU", message)

        app = App.get_running_app()

        self.status = "RENAN IS THINKING..."

        threading.Thread(
            target=app.ask_ai,
            args=(message,),
            daemon=True
        ).start()

    def show_settings(self):
        App.get_running_app().show_settings()


class RenanApp(App):

    def build(self):
        self.title = "RENAN AI V3"

        self.api_base = "https://llm.sufy.com/v1"
        self.model = "deepseek-v4-pro-0813"
        self.api_key = ""

        self.history = []

        self.data_dir = Path(self.user_data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.settings_file = self.data_dir / "settings.json"
        self.history_file = self.data_dir / "history.json"

        self.load_settings()
        self.load_history()

        Builder.load_string(KV)

        self.root_widget = RenanRoot()

        self.root_widget.add_message(
            "RENAN AI V3",
            "Android application initialized. Configure your API key in SETTINGS to begin."
        )

        return self.root_widget

    def load_settings(self):
        if self.settings_file.exists():
            try:
                data = json.loads(
                    self.settings_file.read_text()
                )

                self.api_base = data.get(
                    "api_base",
                    self.api_base
                )

                self.model = data.get(
                    "model",
                    self.model
                )

                self.api_key = data.get(
                    "api_key",
                    ""
                )

            except Exception:
                pass

    def save_settings(self):
        data = {
            "api_base": self.api_base,
            "model": self.model,
            "api_key": self.api_key
        }

        self.settings_file.write_text(
            json.dumps(data, indent=2)
        )

    def load_history(self):
        if self.history_file.exists():
            try:
                self.history = json.loads(
                    self.history_file.read_text()
                )
            except Exception:
                self.history = []

    def save_history(self):
        self.history_file.write_text(
            json.dumps(self.history, indent=2)
        )

    def show_settings(self):
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.textinput import TextInput
        from kivy.uix.button import Button
        from kivy.uix.label import Label

        layout = BoxLayout(
            orientation="vertical",
            spacing=8,
            padding=10
        )

        api_input = TextInput(
            text=self.api_base,
            hint_text="API Base URL",
            multiline=False,
            size_hint_y=None,
            height="45dp"
        )

        model_input = TextInput(
            text=self.model,
            hint_text="Model",
            multiline=False,
            size_hint_y=None,
            height="45dp"
        )

        key_input = TextInput(
            text=self.api_key,
            hint_text="API Key",
            password=True,
            multiline=False,
            size_hint_y=None,
            height="45dp"
        )

        save_button = Button(
            text="SAVE SETTINGS",
            size_hint_y=None,
            height="48dp"
        )

        layout.add_widget(Label(text="API CONFIGURATION"))
        layout.add_widget(api_input)
        layout.add_widget(model_input)
        layout.add_widget(key_input)
        layout.add_widget(save_button)

        popup = Popup(
            title="RENAN SETTINGS",
            content=layout,
            size_hint=(0.92, 0.65)
        )

        def save(_):
            self.api_base = api_input.text.strip().rstrip("/")
            self.model = model_input.text.strip()
            self.api_key = key_input.text.strip()

            self.save_settings()

            popup.dismiss()

            self.root_widget.status = "SETTINGS SAVED"

        save_button.bind(on_release=save)

        popup.open()

    def ask_ai(self, user_message):

        if not self.api_key:
            Clock.schedule_once(
                lambda dt: self.root_widget.add_message(
                    "RENAN",
                    "API key missing. Open SETTINGS and configure your API key."
                )
            )

            Clock.schedule_once(
                lambda dt: setattr(
                    self.root_widget,
                    "status",
                    "API KEY REQUIRED"
                )
            )
            return

        self.history.append({
            "role": "user",
            "content": user_message
        })

        messages = [
            {
                "role": "system",
                "content": (
                    "You are RENAN AI V3, a helpful technical assistant. "
                    "Provide practical explanations and safe, authorized "
                    "technical guidance. Never expose secrets."
                )
            }
        ] + self.history[-30:]

        try:
            response = requests.post(
                self.api_base + "/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 2048
                },
                timeout=90
            )

            response.raise_for_status()

            data = response.json()

            answer = data["choices"][0]["message"]["content"]

            self.history.append({
                "role": "assistant",
                "content": answer
            })

            self.save_history()

            Clock.schedule_once(
                lambda dt: self.root_widget.add_message(
                    "RENAN",
                    answer
                )
            )

            Clock.schedule_once(
                lambda dt: setattr(
                    self.root_widget,
                    "status",
                    "ONLINE"
                )
            )

        except Exception as error:

            error_text = str(error)

            Clock.schedule_once(
                lambda dt: self.root_widget.add_message(
                    "ERROR",
                    error_text
                )
            )

            Clock.schedule_once(
                lambda dt: setattr(
                    self.root_widget,
                    "status",
                    "REQUEST FAILED"
                )
            )


if __name__ == "__main__":
    RenanApp().run()
