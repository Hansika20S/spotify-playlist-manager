import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random
import os

"""
===========================================
🎧 DSA Mini Project: Spotify Playlist Manager
Created by: Hansika Sachdev
Concepts Used:
- Linked List (Playlist)
- Queue (Play Queue)
- Stack (History)
- Tkinter GUI
Now includes Song Categories: Sad, Party, Romantic, Chill
===========================================
"""

# ===============================
# 🎵 BACKEND (DSA STRUCTURES)
# ===============================

class Song:
    def __init__(self, song_id, name, artist, duration):
        self.song_id = song_id
        self.name = name
        self.artist = artist
        self.duration = duration
        self.next = None

    def __str__(self):
        return f"{self.name} by {self.artist} ({self.duration} min)"


class Playlist:
    def __init__(self):
        self.head = None

    def add_song(self, song_id, name, artist, duration):
        new_song = Song(song_id, name, artist, duration)
        if not self.head:
            self.head = new_song
            return
        temp = self.head
        while temp.next:
            temp = temp.next
        temp.next = new_song

    def delete_song(self, name):
        prev = None
        temp = self.head
        while temp:
            if temp.name.lower() == name.lower():
                if prev:
                    prev.next = temp.next
                else:
                    self.head = temp.next
                return True
            prev = temp
            temp = temp.next
        return False

    def find_song(self, name):
        temp = self.head
        while temp:
            if temp.name.lower() == name.lower():
                return temp
            temp = temp.next
        return None

    def display(self):
        songs = []
        temp = self.head
        while temp:
            songs.append(str(temp))
            temp = temp.next
        return songs


class PlayQueue:
    def __init__(self):
        self.queue = []

    def enqueue(self, song):
        self.queue.append(song)

    def dequeue(self):
        if self.is_empty():
            return None
        return self.queue.pop(0)

    def is_empty(self):
        return len(self.queue) == 0


class History:
    def __init__(self):
        self.stack = []

    def push(self, song):
        self.stack.append(song)

    def is_empty(self):
        return len(self.stack) == 0


# ===============================
# 🎧 FRONTEND: SPOTIFY COLOR THEME
# ===============================

class SpotifyManagerApp:
    def __init__(self, root):
        self.categories = {
            "Sad Songs": Playlist(),
            "Party Songs": Playlist(),
            "Romantic Songs": Playlist(),
            "Chill Songs": Playlist()
        }
        self.current_category = "Sad Songs"
        self.playlist = self.categories[self.current_category]
        self.queue = PlayQueue()
        self.history = History()
        self.current_song = None

        # --- Window Setup ---
        self.root = root
        self.root.title("🎵 Spotify Playlist Manager")
        self.root.geometry("700x780")
        self.root.resizable(False, False)
        self.root.configure(bg="#121212")

        # --- Spotify Colors ---
        self.bg_dark = "#121212"
        self.bg_card = "#181818"
        self.accent_green = "#1DB954"
        self.hover_green = "#1ED760"
        self.text_main = "#FFFFFF"
        self.text_dim = "#B3B3B3"

        # Load default songs into each category
        self.load_category_songs()

        # Title
        tk.Label(root, text="Spotify Playlist Manager", bg=self.bg_dark, fg=self.accent_green,
                 font=("Arial Black", 20, "bold")).place(x=150, y=10)

        # --- Category Selector ---
        tk.Label(root, text="Select Playlist Category:", bg=self.bg_dark, fg=self.text_main,
                 font=("Arial", 12, "bold")).place(x=100, y=60)
        self.category_combo = ttk.Combobox(root, values=list(self.categories.keys()), state="readonly",
                                           font=("Arial", 11))
        self.category_combo.place(x=300, y=60, width=280)
        self.category_combo.set(self.current_category)
        self.category_combo.bind("<<ComboboxSelected>>", self.change_category)

        # --- Playlist Frame ---
        self.make_frame("📂 Playlist", 60, 100, 580, 180)
        self.playlist_box = self.make_listbox(80, 130, 540, 120)
        self.refresh_playlist_box()

        # Playlist Buttons
        self.make_button("📥 Add to Queue", self.add_to_queue, 80, 300)
        self.make_button("➕ Add New Song", self.add_new_song, 260, 300)
        self.make_button("🗑 Delete Song", self.delete_song, 440, 300)

        # --- Queue Frame ---
        self.make_frame("⏯ Play Queue", 60, 350, 580, 150)
        self.queue_box = self.make_listbox(80, 380, 540, 110)

        # Queue Buttons
        self.make_button("▶ Play Next", self.play_next, 80, 540)
        self.make_button("⏸ Pause", self.pause_song, 260, 540)
        self.make_button("🎲 Shuffle", self.shuffle_queue, 440, 540)

        # --- Now Playing ---
        self.now_playing_label = tk.Label(root, text="🎧 Now Playing: None", bg=self.bg_dark,
                                          fg=self.text_dim, font=("Arial", 13, "italic"))
        self.now_playing_label.place(x=200, y=590)

        # --- History Frame ---
        self.make_frame("📀 History", 60, 630, 580, 120)
        self.history_box = self.make_listbox(80, 660, 540, 80)

        # Replay and Save Buttons
        self.make_button("🔁 Replay Last", self.replay_last, 80, 740)
        self.make_button("💾 Save Playlist", self.save_playlist, 440, 740)

    # --- UI HELPERS ---
    def make_frame(self, title, x, y, w, h):
        frame = tk.LabelFrame(self.root, text=title, bg=self.bg_card, fg=self.accent_green,
                              font=("Arial", 13, "bold"), bd=3, relief="ridge")
        frame.place(x=x, y=y, width=w, height=h)
        return frame

    def make_listbox(self, x, y, w, h):
        box = tk.Listbox(self.root, width=60, height=6, font=("Arial", 11),
                         bg=self.bg_dark, fg=self.text_main,
                         selectbackground=self.accent_green, selectforeground="black",
                         relief="flat", highlightthickness=1, highlightcolor=self.accent_green)
        box.place(x=x, y=y, width=w, height=h)
        return box

    def make_button(self, text, command, x, y):
        btn = tk.Button(self.root, text=text, command=command, bg=self.accent_green, fg="black",
                        font=("Arial", 11, "bold"), bd=0, activebackground=self.hover_green,
                        activeforeground="black", cursor="hand2", relief="flat")
        btn.place(x=x, y=y, width=160, height=35)
        btn.bind("<Enter>", lambda e: btn.config(bg=self.hover_green))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.accent_green))
        return btn

    # ===============================
    # 🎶 LOGIC FUNCTIONS
    # ===============================

    def load_category_songs(self):
        self.categories["Sad Songs"].add_song(1, "Someone Like You", "Adele", 5)
        self.categories["Sad Songs"].add_song(2, "Let Her Go", "Passenger", 4)
        self.categories["Sad Songs"].add_song(3, "Stay", "Rihanna", 4)

        self.categories["Party Songs"].add_song(1, "Levitating", "Dua Lipa", 3)
        self.categories["Party Songs"].add_song(2, "Shape of You", "Ed Sheeran", 4)
        self.categories["Party Songs"].add_song(3, "Blinding Lights", "The Weeknd", 3)

        self.categories["Romantic Songs"].add_song(1, "Perfect", "Ed Sheeran", 4)
        self.categories["Romantic Songs"].add_song(2, "Senorita", "Shawn Mendes & Camila Cabello", 4)
        self.categories["Romantic Songs"].add_song(3, "All of Me", "John Legend", 5)

        self.categories["Chill Songs"].add_song(1, "Sunflower", "Post Malone", 3)
        self.categories["Chill Songs"].add_song(2, "Memories", "Maroon 5", 4)
        self.categories["Chill Songs"].add_song(3, "Count on Me", "Bruno Mars", 3)

    def change_category(self, event=None):
        self.current_category = self.category_combo.get()
        self.playlist = self.categories[self.current_category]
        self.refresh_playlist_box()

    def refresh_playlist_box(self):
        self.playlist_box.delete(0, tk.END)
        for song in self.playlist.display():
            self.playlist_box.insert(tk.END, song)

    def add_to_queue(self):
        selected = self.playlist_box.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Select a song from playlist first!")
            return
        song_text = self.playlist_box.get(selected[0])
        song_name = song_text.split(" by ")[0]
        song = self.playlist.find_song(song_name)
        if song:
            self.queue.enqueue(song)
            self.queue_box.insert(tk.END, str(song))
        else:
            messagebox.showerror("Error", "Song not found in playlist!")

    def play_next(self):
        song = self.queue.dequeue()
        if song:
            self.queue_box.delete(0)
            self.history.push(song)
            self.history_box.insert(0, str(song))
            self.current_song = song
            self.now_playing_label.config(text=f"🎧 Now Playing: {song.name} by {song.artist}",
                                          fg=self.accent_green)
        else:
            messagebox.showinfo("Info", "Queue is empty!")

    def pause_song(self):
        if self.current_song:
            messagebox.showinfo("Paused", f"⏸ Paused: {self.current_song.name}")
        else:
            messagebox.showinfo("Info", "No song is currently playing!")

    def add_new_song(self):
        name = simpledialog.askstring("Song Name", "Enter song name:")
        artist = simpledialog.askstring("Artist", "Enter artist name:")
        try:
            duration = int(simpledialog.askstring("Duration", "Enter duration (min):"))
        except (TypeError, ValueError):
            messagebox.showwarning("Warning", "Enter a valid number for duration!")
            return

        if not name or not artist:
            messagebox.showwarning("Warning", "All fields are required!")
            return

        song_id = len(self.playlist.display()) + 1
        self.playlist.add_song(song_id, name, artist, duration)
        self.refresh_playlist_box()
        messagebox.showinfo("Added", f"🎵 {name} added to {self.current_category} playlist!")

    def delete_song(self):
        selected = self.playlist_box.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Select a song to delete!")
            return
        song_text = self.playlist_box.get(selected[0])
        song_name = song_text.split(" by ")[0]
        if self.playlist.delete_song(song_name):
            self.refresh_playlist_box()
            messagebox.showinfo("Deleted", f"🗑 {song_name} removed from playlist.")
        else:
            messagebox.showerror("Error", "Song not found!")

    def shuffle_queue(self):
        if len(self.queue.queue) > 1:
            random.shuffle(self.queue.queue)
            self.queue_box.delete(0, tk.END)
            for song in self.queue.queue:
                self.queue_box.insert(tk.END, str(song))
            messagebox.showinfo("Shuffled", "🎲 Queue shuffled!")
        else:
            messagebox.showinfo("Info", "Not enough songs to shuffle!")

    def replay_last(self):
        if not self.history.is_empty():
            last_song = self.history.stack[-1]
            messagebox.showinfo("Replay", f"🔁 Replaying {last_song}")
            self.now_playing_label.config(text=f"🎧 Now Playing: {last_song.name} by {last_song.artist}",
                                          fg=self.accent_green)
        else:
            messagebox.showinfo("Info", "No song in history!")

    def save_playlist(self):
        with open("playlist_categories.txt", "w") as f:
            for category, plist in self.categories.items():
                f.write(f"[{category}]\n")
                for song in plist.display():
                    f.write(song + "\n")
                f.write("\n")
        messagebox.showinfo("Saved", "💾 All playlists saved successfully!")


# ===============================
# 🚀 RUN THE APP
# ===============================
if __name__ == "__main__":
    root = tk.Tk()
    app = SpotifyManagerApp(root)
    root.mainloop()
