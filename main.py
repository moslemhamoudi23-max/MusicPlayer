
import os
import random
from functools import partial
from kivy.lang import Builder
from kivymd.app import MDApp
from kivy.core.audio import SoundLoader
from kivy.clock import Clock
from kivymd.uix.list import OneLineRightIconListItem, IconRightWidget
from kivy.properties import StringProperty, BooleanProperty

# --- Path Configuration ---
DOWNLOAD_PATH = "/storage/emulated/0/Download"

KV = '''
MDScreen:
    md_bg_color: 0.02, 0.02, 0.02, 1

    MDBoxLayout:
        orientation: "vertical"
        padding: "15dp"
        spacing: "15dp"

        MDAnchorLayout:
            anchor_x: "center"
            size_hint_y: None
            height: "170dp"
            FitImage:
                id: cover
                source: "/storage/emulated/0/Download/Music_cover.jpg"
                size_hint: 0.75, 1
                radius: [15,]

        MDLabel:
            id: title
            text: "Select a Track"
            halign: "center"
            font_style: "H5"  # Larger song name
            theme_text_color: "Custom"
            text_color: 0, 1, 0, 1
            size_hint_y: None
            height: "45dp"

        MDLabel:
            id: time_status
            text: "00:00 / 00:00"
            halign: "center"
            font_style: "Button"
            theme_text_color: "Custom"
            text_color: 0.6, 0.6, 0.6, 1
            size_hint_y: None
            height: "20dp"

        MDAnchorLayout:
            anchor_x: "center"
            size_hint_y: None
            height: "120dp"
            MDBoxLayout:
                adaptive_width: True
                spacing: "20dp"

                MDIconButton:
                    icon: "shuffle"
                    theme_text_color: "Custom"
                    text_color: (0, 1, 0, 1) if app.shuffle_enabled else (0.4, 0.4, 0.4, 1)
                    user_font_size: "35sp"
                    on_release: app.shuffle_enabled = not app.shuffle_enabled

                MDIconButton:
                    icon: "skip-previous"
                    theme_text_color: "Custom"
                    text_color: 0, 1, 0, 1
                    user_font_size: "65sp"
                    on_release: app.prev_song()

                MDIconButton:
                    id: play_btn
                    icon: "play-circle"
                    user_font_size: "115sp"
                    theme_text_color: "Custom"
                    text_color: 0, 1, 0, 1
                    on_release: app.toggle_play()

                MDIconButton:
                    icon: "skip-next"
                    theme_text_color: "Custom"
                    text_color: 0, 1, 0, 1
                    user_font_size: "65sp"
                    on_release: app.next_song()

                MDIconButton:
                    icon: "repeat"
                    theme_text_color: "Custom"
                    text_color: (0, 1, 0, 1) if app.loop_enabled else (0.4, 0.4, 0.4, 1)
                    user_font_size: "35sp"
                    on_release: app.loop_enabled = not app.loop_enabled

        MDBoxLayout:
            adaptive_height: True
            MDIcon:
                icon: "volume-high"
                theme_text_color: "Custom"
                text_color: 0, 1, 0, 1
                pos_hint: {"center_y": .5}
            MDSlider:
                id: volume_slider
                min: 0
                max: 1
                value: 0.7
                color: 0, 1, 0, 1
                hint: False
                on_value: app.update_volume(self.value)

        MDTextField:
            id: search_field
            hint_text: "Search library..."
            mode: "round"
            line_color_focus: 0, 1, 0, 1
            on_text: app.refresh_ui(self.text)

        MDBoxLayout:
            adaptive_height: True
            spacing: "15dp"
            pos_hint: {"center_x": .5}
            MDRaisedButton:
                text: "All"
                md_bg_color: (0, 1, 0, 1) if app.current_mode == "all" else (0.15, 0.15, 0.15, 1)
                on_release: app.show_mode("all")
            MDRaisedButton:
                text: "Favs"
                md_bg_color: (0, 1, 0, 1) if app.current_mode == "fav" else (0.15, 0.15, 0.15, 1)
                on_release: app.show_mode("fav")

        ScrollView:
            MDList:
                id: playlist_container
'''

class UltraNeonPlayer(MDApp):
    current_mode = StringProperty("all")
    loop_enabled = BooleanProperty(False)
    shuffle_enabled = BooleanProperty(False)

    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.songs, self.favorites, self.index, self.sound = [], set(), 0, None
        return Builder.load_string(KV)

    def on_start(self):
        if os.path.exists(DOWNLOAD_PATH):
            self.songs = sorted([f for f in os.listdir(DOWNLOAD_PATH) if f.lower().endswith((".mp3", ".wav"))])
            self.refresh_ui()

    def show_mode(self, mode):
        self.current_mode = mode
        self.refresh_ui(self.root.ids.search_field.text)

    def refresh_ui(self, search_text=""):
        container = self.root.ids.playlist_container
        container.clear_widgets()
        base_list = self.songs if self.current_mode == "all" else list(self.favorites)
        display_list = [s for s in base_list if search_text.lower() in s.lower()]
        for s in display_list:
            is_fav = s in self.favorites
            item = OneLineRightIconListItem(text=s, theme_text_color="Custom", text_color=(1,1,1,1), on_release=partial(self.play_by_name, s))
            icon = IconRightWidget(icon="heart" if is_fav else "heart-outline", theme_text_color="Custom", text_color=(0,1,0,1) if is_fav else (0.4,0.4,0.4,1))
            icon.bind(on_release=lambda x, song=s: self.toggle_favorite(song))
            item.add_widget(icon)
            container.add_widget(item)

    def toggle_favorite(self, song_name):
        if song_name in self.favorites: self.favorites.remove(song_name)
        else: self.favorites.add(song_name)
        self.refresh_ui(self.root.ids.search_field.text)

    def play_by_name(self, name, *args):
        if name in self.songs:
            self.index = self.songs.index(name)
            self.play_current()

    def play_current(self):
        if self.sound: self.sound.stop(); self.sound.unload()
        try:
            path = os.path.join(DOWNLOAD_PATH, self.songs[self.index])
            self.sound = SoundLoader.load(path)
            if self.sound:
                self.sound.volume = self.root.ids.volume_slider.value
                self.sound.play()
                self.root.ids.title.text = self.songs[self.index]
                self.root.ids.play_btn.icon = "pause-circle"
                Clock.unschedule(self.update_status)
                Clock.schedule_interval(self.update_status, 1)
        except: pass

    def toggle_play(self):
        if self.sound:
            if self.sound.state == "play":
                self.sound.stop(); self.root.ids.play_btn.icon = "play-circle"
            else:
                self.sound.play(); self.root.ids.play_btn.icon = "pause-circle"
        elif self.songs: self.play_current()

    def update_volume(self, value):
        if self.sound: self.sound.volume = value

    def next_song(self):
        if self.songs:
            if self.shuffle_enabled: self.index = random.randint(0, len(self.songs) - 1)
            else: self.index = (self.index + 1) % len(self.songs)
            self.play_current()

    def prev_song(self):
        if self.songs:
            self.index = (self.index - 1) % len(self.songs)
            self.play_current()

    def update_status(self, dt):
        if self.sound and self.sound.state == "play":
            curr_m, curr_s = divmod(int(self.sound.get_pos()), 60)
            total_m, total_s = divmod(int(self.sound.length), 60)
            self.root.ids.time_status.text = f"{curr_m:02}:{curr_s:02} / {total_m:02}:{total_s:02}"
            if self.sound.get_pos() >= self.sound.length - 1:
                if self.loop_enabled: self.play_current()
                else: self.next_song()

    # Essential for APK background play
    def on_pause(self): return True
    def on_resume(self): pass

if __name__ == "__main__":
    UltraNeonPlayer().run()