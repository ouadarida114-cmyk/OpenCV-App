from kivy.app import App
from kivy.clock import Clock
from kivy.utils import platform
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, Line
from camera4kivy import Preview


class GuideOverlay(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.enabled = False
        self.bind(pos=self.redraw, size=self.redraw)

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()

        if not self.enabled:
            return

        x, y = self.pos
        w, h = self.size

        with self.canvas:
            Color(1, 0.85, 0, 0.95)

            lines = [
                (0.05, 0.10, 0.95, 0.90),
                (0.05, 0.90, 0.95, 0.10),
                (0.20, 0.00, 0.80, 1.00),
                (0.00, 0.35, 1.00, 0.65),
                (0.00, 0.65, 1.00, 0.35),
                (0.35, 0.00, 0.65, 1.00),
            ]

            for x1, y1, x2, y2 in lines:
                Line(
                    points=[
                        x + x1 * w, y + y1 * h,
                        x + x2 * w, y + y2 * h
                    ],
                    width=1.5
                )


class PoolAssistant(App):

    def build(self):
        self.camera_running = False

        root = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=8
        )

        root.add_widget(
            Label(
                text="REDA WXW",
                font_size=25,
                size_hint=(1, 0.10)
            )
        )

        self.status = Label(
            text="Camera waiting...",
            size_hint=(1, 0.08)
        )
        root.add_widget(self.status)

        self.preview_area = FloatLayout(size_hint=(1, 0.67))

        self.preview = Preview(aspect_ratio="16:9")
        self.preview.size_hint = (1, 1)
        self.preview.pos_hint = {"x": 0, "y": 0}
        self.preview_area.add_widget(self.preview)

        self.grid = GuideOverlay()
        self.grid.size_hint = (1, 1)
        self.grid.pos_hint = {"x": 0, "y": 0}
        self.preview_area.add_widget(self.grid)

        root.add_widget(self.preview_area)

        buttons = BoxLayout(
            orientation="horizontal",
            size_hint=(1, 0.15),
            spacing=8
        )

        start_button = Button(text="START GRID")
        start_button.bind(on_press=self.start_grid)
        buttons.add_widget(start_button)

        stop_button = Button(text="STOP GRID")
        stop_button.bind(on_press=self.stop_grid)
        buttons.add_widget(stop_button)

        root.add_widget(buttons)

        return root

    def on_start(self):
        Clock.schedule_once(self.request_camera, 0.5)

    def request_camera(self, dt):
        if platform == "android":
            from android.permissions import (
                Permission,
                check_permission,
                request_permissions
            )

            if check_permission(Permission.CAMERA):
                self.start_camera()
            else:
                request_permissions(
                    [Permission.CAMERA],
                    self.permission_result
                )
        else:
            self.start_camera()

    def permission_result(self, permissions, grants):
        from android.permissions import Permission, check_permission

        if check_permission(Permission.CAMERA):
            Clock.schedule_once(lambda dt: self.start_camera(), 0)
        else:
            self.status.text = "Camera permission denied"

    def start_camera(self):
        if self.camera_running:
            return

        try:
            self.preview.connect_camera()
            self.camera_running = True
            self.status.text = "Camera connected"
        except Exception as error:
            self.status.text = "Camera error: " + str(error)

    def start_grid(self, instance):
        self.grid.set_enabled(True)
        self.status.text = "Grid ON"

    def stop_grid(self, instance):
        self.grid.set_enabled(False)
        self.status.text = "Grid OFF"

    def stop_camera(self):
        if self.camera_running:
            self.preview.disconnect_camera()
            self.camera_running = False

    def on_pause(self):
        self.stop_camera()
        return True

    def on_resume(self):
        Clock.schedule_once(self.request_camera, 0.5)

    def on_stop(self):
        self.stop_camera()


PoolAssistant().run()
