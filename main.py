from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button

class PoolAssistant(App):
    def build(self):
        layout = BoxLayout(orientation="vertical", padding=25, spacing=20)
        layout.add_widget(Label(text="POOL PRACTICE ASSISTANT", font_size=22))
        layout.add_widget(Label(text="Visual practice mode - OpenCV: Ready", font_size=18))
        btn = Button(text="START PRACTICE", size_hint=(1, 0.25))
        btn.bind(on_press=lambda x: setattr(btn, "text", "Practice mode started"))
        layout.add_widget(btn)
        return layout

PoolAssistant().run()
