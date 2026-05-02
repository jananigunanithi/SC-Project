import socket
import threading
import tkinter as tk
from tkinter import simpledialog
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

# ---------- WINDOW ----------
root = tk.Tk()
root.title("🎀 Cute Chat Deluxe")
root.geometry("540x620")
root.minsize(420, 500)

# ---------- THEMES ----------
themes = {
    "Pink": {"bg":"#fff7f2","bubble_me":"#ffc0cb","bubble_other":"#ffe4e9"},
    "Cream": {"bg":"#fffaf0","bubble_me":"#ffd8c2","bubble_other":"#ffeede"},
    "Lavender": {"bg":"#f7f2ff","bubble_me":"#d6c6ff","bubble_other":"#efe7ff"}
}

current_theme = themes["Pink"]

def apply_theme():
    root.configure(bg=current_theme["bg"])
    canvas.configure(bg=current_theme["bg"])
    chat_frame.configure(bg=current_theme["bg"])
    typing_label.configure(bg=current_theme["bg"])

# ---------- USER ----------
username = simpledialog.askstring("Name", "Enter your cute name:", parent=root)
avatar = simpledialog.askstring("Avatar", "Pick an emoji avatar:", parent=root) or "🐰"

# ---------- SCROLL AREA ----------
canvas = tk.Canvas(root, highlightthickness=0)
canvas.grid(row=0, column=0, sticky="nsew")

scroll = tk.Scrollbar(root, command=canvas.yview)
scroll.grid(row=0, column=1, sticky="ns")
canvas.configure(yscrollcommand=scroll.set)

chat_frame = tk.Frame(canvas)
canvas.create_window((0,0), window=chat_frame, anchor="nw")
chat_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

root.rowconfigure(0, weight=1)
root.columnconfigure(0, weight=1)

# ---------- BUBBLE ----------
def add_bubble(text, me=False):
    wrapper = tk.Frame(chat_frame, bg=current_theme["bg"])
    wrapper.pack(fill="both", pady=4, padx=10)

    stamp = datetime.now().strftime("%H:%M")

    bubble = tk.Label(
        wrapper,
        text=f"{text}\n🕒 {stamp}",
        bg=current_theme["bubble_me"] if me else current_theme["bubble_other"],
        fg="#4a2c2a",
        font=("Comic Sans MS", 11),
        padx=12,
        pady=8,
        wraplength=340,
        justify="left"
    )

    bubble.pack(anchor="e" if me else "w")

    canvas.update_idletasks()
    canvas.yview_moveto(1.0)

    if not me:
        root.bell()  # sound notification

# ---------- TYPING DOTS ----------
typing_var = tk.StringVar()
typing_label = tk.Label(root, textvariable=typing_var, font=("Comic Sans MS",10,"italic"))
typing_label.grid(row=1, column=0, sticky="w", padx=12)

def typing_dots(name):
    def animate(i=0):
        dots = "." * (i % 4)
        typing_var.set(f"💬 {name} typing{dots}")
        if typing_var.get():
            root.after(400, animate, i+1)
    animate()

# ---------- RECEIVE ----------
def receive():
    while True:
        try:
            msg = client.recv(1024).decode()

            if msg.startswith("__TYPING__"):
                name = msg.split(":",1)[1]
                typing_dots(name)
                root.after(2000, lambda: typing_var.set(""))
            else:
                add_bubble("💌 " + msg, me=False)

        except:
            break

# ---------- INPUT ----------
bottom = tk.Frame(root)
bottom.grid(row=2, column=0, sticky="ew", pady=8)
bottom.columnconfigure(0, weight=1)

entry = tk.Entry(bottom, font=("Comic Sans MS",12))
entry.grid(row=0, column=0, padx=10, ipady=8, sticky="ew")

# ---------- EMOJI PICKER ----------
emoji_list = ["💗","😊","😂","🥺","😎","🔥","🎀","✨","🌸","💌","👍"]

def add_emoji(e):
    entry.insert(tk.END, e)

def open_emoji():
    win = tk.Toplevel(root)
    win.title("Emoji 🎀")
    for i,e in enumerate(emoji_list):
        tk.Button(win,text=e,font=("Arial",14),
                  command=lambda x=e:add_emoji(x)).grid(row=i//6,column=i%6)

emoji_btn = tk.Button(bottom, text="😊", command=open_emoji)
emoji_btn.grid(row=0,column=1,padx=4)

# ---------- SEND ----------
def send():
    text = entry.get().strip()
    if text:
        client.send(f"{avatar} {username}: {text}".encode())
        add_bubble(f"{avatar} You: {text}", me=True)
        entry.delete(0, tk.END)

send_btn = tk.Button(
    bottom,
    text="Send 💕",
    command=send,
    bg="#ffb6c1",
    fg="white",
    font=("Comic Sans MS",11,"bold"),
    relief="flat",
    padx=16,
    pady=8
)
send_btn.grid(row=0,column=2,padx=6)

entry.bind("<Return>", lambda e: send())
entry.bind("<Key>", lambda e: client.send(f"__TYPING__:{username}".encode()))

# ---------- THEME SWITCHER ----------
def set_theme(name):
    global current_theme
    current_theme = themes[name]
    apply_theme()

menu = tk.Menu(root)
theme_menu = tk.Menu(menu, tearoff=0)
for t in themes:
    theme_menu.add_command(label=t, command=lambda x=t:set_theme(x))
menu.add_cascade(label="Themes 🎨", menu=theme_menu)
root.config(menu=menu)

apply_theme()

threading.Thread(target=receive, daemon=True).start()

root.mainloop()