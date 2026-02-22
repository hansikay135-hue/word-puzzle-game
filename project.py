import tkinter as tk
import random
import os
from tkinter import messagebox


GRADIENT_TOP = "#00aaff"
GRADIENT_BOTTOM = "#00ff8f"
TEXT_COLOR = "white"
LB_CARD_COLOR = "white"
LB_TEXT_COLOR = "#00aaff"

GO_CARD_BG = "white"
GO_RED = "#ff3333"
GO_GREEN = "#00aa44"
GO_PURPLE = "#7c4dff"
GO_BLACK = "#1a1a1a"

class WordPuzzle:
    def __init__(self, word_to_guess):
        self.word = word_to_guess.lower()
        self.guessed = []
        self.wrong_letters = []
        self.chances = 6
        self.all_tried = []

    def display_word(self):
        return " ".join([c if c in self.guessed else "_" for c in self.word])

    def is_already_used(self, letter):
        return letter in self.all_tried

    def guess(self, letter):
        self.all_tried.append(letter)
        if letter in self.word:
            if letter not in self.guessed:
                self.guessed.append(letter)
        else:
            if letter not in self.wrong_letters:
                self.wrong_letters.append(letter)
                self.chances -= 1

    def won(self):
        return all(c in self.guessed for c in self.word)

    def lost(self):
        return self.chances == 0

def load_all_words():
    try:
        with open("words.txt", "r") as file:
            words = file.read().split()
            if not words:
                return create_default_word_file()
            return words
    except FileNotFoundError:
        return create_default_word_file()

def create_default_word_file():
    try:
        print("words.txt not found. Creating it with default words.")
        default_words = "python java coding puzzle logic computer algorithm network database server"
        with open("words.txt", "w") as f:
            f.write(default_words)
        return default_words.split()
    except IOError:
        return []


game = None
username = ""
score = 0
time_left = 120
timer_id = None
current_screen = "start"
root = None
session_word_list = []
all_words_master_list = load_all_words()

class GradientCanvas(tk.Canvas):
    def __init__(self, parent, color1=GRADIENT_TOP, color2=GRADIENT_BOTTOM, **kwargs):
        super().__init__(parent, highlightthickness=0, **kwargs)
        self.color1 = color1
        self.color2 = color2
        self.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        self.delete("gradient")
        width = self.winfo_width()
        height = self.winfo_height()
        if height < 10: return
        r1, g1, b1 = self.winfo_rgb(self.color1)
        r2, g2, b2 = self.winfo_rgb(self.color2)
        r1, g1, b1 = r1 >> 8, g1 >> 8, b1 >> 8
        r2, g2, b2 = r2 >> 8, g2 >> 8, b2 >> 8
        limit = height
        step = 2 if height > 800 else 1
        for i in range(0, limit, step):
            r = int(r1 + (r2 - r1) * (i / limit))
            g = int(g1 + (g2 - g1) * (i / limit))
            b = int(b1 + (b2 - b1) * (i / limit))
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.create_line(0, i, width, i, fill=color, tags=("gradient",), width=step)
        self.tag_lower("gradient")

def draw_glow_text(canvas, text, y_pos, font_size=80):
    w = root.winfo_screenwidth()
    center_x = w // 2
    canvas.create_text(center_x+3, y_pos+3, text=text, font=("Impact", font_size), fill="#005f99")
    canvas.create_text(center_x, y_pos, text=text, font=("Impact", font_size), fill="white")

def nav_buttons_in_canvas(canvas, show_back=False, back_cmd=None):
    h = root.winfo_screenheight()
    w = root.winfo_screenwidth()
    
    btn_exit = tk.Button(root, text="❌ EXIT", 
                         font=("Arial", 16, "bold"),
                         bg="#ff4d4d", fg="white", bd=0, 
                         padx=25, pady=10,
                         activebackground="#ff6666", activeforeground="white",
                         cursor="hand2",
                         command=root.destroy)
    canvas.create_window(80, h - 120, window=btn_exit, anchor="nw")

    if show_back and back_cmd:
        btn_back = tk.Button(root, text="⬅ BACK", 
                             font=("Arial", 16, "bold"),
                             bg="white", fg="#333", bd=0, 
                             padx=25, pady=10,
                             cursor="hand2",
                             command=back_cmd)
        canvas.create_window(w - 80, h - 120, window=btn_back, anchor="ne")

def save_score():
    if username.strip() == "": return
    with open("leaderboard.txt", "a") as f:
        f.write(username + "," + str(score) + "\n")

# CHANGED: Show ALL scores, not just top 10
def get_leaderboard():
    if not os.path.exists("leaderboard.txt"): return []
    data = []
    with open("leaderboard.txt", "r") as f:
        for line in f:
            if "," in line:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    try:
                        data.append((parts[0], int(parts[1])))
                    except ValueError: pass
    data.sort(key=lambda x: x[1], reverse=True)
    return data  # CHANGED: Return ALL entries, not data[:10]

def get_new_word():
    global session_word_list, all_words_master_list
    if not session_word_list:
        print("Word list exhausted. Refilling for the session.")
        session_word_list = all_words_master_list[:]
    chosen_word = random.choice(session_word_list)
    session_word_list.remove(chosen_word)
    return chosen_word


def start_timer():
    global time_left
    stop_timer()          
    time_left = 120      
    update_timer()

def update_timer():
    global time_left, timer_id
    if 'timer_text_id' in globals() and current_screen == "game":
        mins = time_left // 60
        secs = time_left % 60
        game_canvas.itemconfigure(timer_text_id, text=f"Time Left: {mins}:{secs:02d}")

    if time_left > 0:
        time_left -= 1
        timer_id = root.after(1000, update_timer)
    else:
        if current_screen == "game":
            show_game_over()

def stop_timer():
    global timer_id
    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None    


def validate_name():
    if name_entry.get().strip() == "":
        messagebox.showwarning("Name Required", "Please enter your name!")
    else:
        show_screen("instruction")

def start_game_logic():
    global game, score, username, session_word_list
    username = name_entry.get().strip()
    if not all_words_master_list:
        messagebox.showerror("Error", "Word list is empty. Cannot start game.")
        return
    session_word_list = []
    first_word = get_new_word()
    game = WordPuzzle(first_word)
    score = 0
    show_screen("game")
    update_game_ui()
    start_timer()          
    guess_entry.focus_set()

def check_guess(event=None):
    global score
    guess = guess_entry.get()
    guess_entry.delete(0, tk.END)
    if len(guess) == 0:
        return
    if len(guess) > 1:
        messagebox.showwarning("Invalid Input", "Please enter only a single character.")
        return
    if not guess.islower() and guess.isalpha():
        messagebox.showwarning("Invalid Input", "Please use only small letters.")
        return
    if not guess.isalpha():
        messagebox.showwarning("Invalid Input", "Numbers or symbols are not allowed.")
        return
    letter = guess

    if game.is_already_used(letter):
        messagebox.showinfo("Already Used", f"Letter '{letter}' is already used! Try a different letter.")
        return

    game.guess(letter)
    update_game_ui()
    if game.won():
        stop_timer()      
        score += 10
        next_word()
    elif game.lost():
        stop_timer()
        show_game_over()


def next_word():
    global game
    new_word = get_new_word()
    game = WordPuzzle(new_word)
    update_game_ui()
    start_timer()          


def update_game_ui():
    game_canvas.itemconfigure(score_text_id, text=f"Score: {score}")
    game_canvas.itemconfigure(word_text_id, text=game.display_word())
    game_canvas.itemconfigure(wrong_text_id, text="Wrong: " + " ".join(game.wrong_letters))
    
    # CHANGED: Show just the number, not 6/6
    game_canvas.itemconfigure(chances_text_id, text=f"Chances Left: {game.chances}")

def show_game_over():
    save_score()
    update_game_over_card()
    show_screen("over")

def update_game_over_card():
    for widget in go_card_frame.winfo_children():
        widget.destroy()
    tk.Label(go_card_frame, text="Game Over", font=("Arial", 28, "bold"),
             bg=GO_CARD_BG, fg=GO_RED).pack(pady=(20, 15))
    info_frame = tk.Frame(go_card_frame, bg="#f8f9fa", padx=15, pady=15)
    info_frame.pack(fill="x", padx=30, pady=5)
    accent = tk.Frame(info_frame, bg=GO_PURPLE, width=4)
    accent.pack(side="left", fill="y", padx=(0, 10))
    content_frame = tk.Frame(info_frame, bg="#f8f9fa")
    content_frame.pack(side="left", fill="both", expand=True)

    wrong_count = len(game.wrong_letters) if game else 0
    input_frame = tk.Frame(content_frame, bg="#f8f9fa")
    input_frame.pack(fill="x", pady=2)
    tk.Label(input_frame, text="Wrong Letters: ", font=("Arial", 11),
             bg="#f8f9fa", fg="#666").pack(side="left")
    tk.Label(input_frame, text=str(wrong_count), font=("Arial", 11, "bold"),
             bg="#f8f9fa", fg=GO_RED).pack(side="left")

    seq_frame = tk.Frame(content_frame, bg="#f8f9fa")
    seq_frame.pack(fill="x", pady=2)
    tk.Label(seq_frame, text="Correct Word: ", font=("Arial", 11),
             bg="#f8f9fa", fg="#666").pack(side="left")
    tk.Label(seq_frame, text=game.word if game else "", font=("Arial", 11, "bold"),
             bg="#f8f9fa", fg=GO_GREEN).pack(side="left")

    tk.Label(go_card_frame, text=f"Final Score: {score}", font=("Arial", 24, "bold"),
             bg=GO_CARD_BG, fg="#333").pack(pady=(20, 15))

    btn_frame = tk.Frame(go_card_frame, bg=GO_CARD_BG)
    btn_frame.pack(fill="x", padx=30, pady=(5, 25))
    btn_retry = tk.Button(btn_frame, text="Retry", font=("Arial", 12, "bold"),
                          bg=GO_PURPLE, fg="white", bd=0, padx=30, pady=12,
                          activebackground="#9c6bff", activeforeground="white",
                          cursor="hand2", command=lambda: show_screen("name"))
    btn_retry.pack(side="left", expand=True, fill="x", padx=(0, 8))
    btn_leaderboard = tk.Button(btn_frame, text="Leaderboard", font=("Arial", 12, "bold"),
                                bg=GO_BLACK, fg="white", bd=0, padx=30, pady=12,
                                activebackground="#333333", activeforeground="white",
                                cursor="hand2", command=lambda: show_screen("leaderboard"))
    btn_leaderboard.pack(side="right", expand=True, fill="x", padx=(8, 0))

def handle_global_enter(event):
    if current_screen == "start":
        show_screen("name")
    elif current_screen == "name":
        validate_name()
    elif current_screen == "instruction":
        start_game_logic()
    elif current_screen == "game":
        check_guess()
    elif current_screen == "over":
        show_screen("leaderboard")
    elif current_screen == "leaderboard":
        show_screen("name")

def show_screen(name):
    global current_screen
    current_screen = name
    for widget in root.winfo_children():
        if isinstance(widget, GradientCanvas):
            widget.pack_forget()
    if name == "start": start_canvas.pack(fill="both", expand=True)
    elif name == "name":
        name_canvas.pack(fill="both", expand=True)
        name_entry.focus_set()
    elif name == "instruction":
        instruct_canvas.pack(fill="both", expand=True)
    elif name == "game":
        game_canvas.pack(fill="both", expand=True)
        guess_entry.focus_set()
    elif name == "over":
        over_canvas.pack(fill="both", expand=True)
    elif name == "leaderboard":
        refresh_leaderboard()
        lb_canvas.pack(fill="both", expand=True)

root = tk.Tk()
root.title("WORD PUZZLE GAME")
root.state("zoomed")
w = root.winfo_screenwidth()
h = root.winfo_screenheight()
center_x = w // 2

root.bind("<Return>", handle_global_enter)


# ==========================================
# 1. START SCREEN
# ==========================================
start_canvas = GradientCanvas(root)
draw_glow_text(start_canvas, "WORD PUZZLE", h//3 - 50)
draw_glow_text(start_canvas, "GAME", h//3 + 60)
start_btn = tk.Button(root, text="PLAY NOW", font=("Arial", 20, "bold"), bg="white", fg="#00aaff", bd=0, padx=30, pady=10, activebackground="#e0e0e0", cursor="hand2", command=lambda: show_screen("name"))
start_canvas.create_window(center_x, h//2 + 100, window=start_btn)
nav_buttons_in_canvas(start_canvas)

# ==========================================
# 2. NAME ENTRY SCREEN
# ==========================================
name_canvas = GradientCanvas(root)
draw_glow_text(name_canvas, "PLAYER PROFILE", h//4, font_size=60)
name_canvas.create_text(center_x, h//2 - 60, text="Enter Your Name:", font=("Arial", 18), fill="white")
name_entry = tk.Entry(root, font=("Arial", 24), bg="white", fg="#333", bd=0, justify="center")
name_canvas.create_window(center_x, h//2, window=name_entry, width=400, height=50)
btn_cont = tk.Button(root, text="CONTINUE", font=("Arial", 16, "bold"), bg="#333", fg="white", bd=0, padx=20, pady=10, cursor="hand2", command=validate_name)
name_canvas.create_window(center_x, h//2 + 80, window=btn_cont)
nav_buttons_in_canvas(name_canvas, show_back=True, back_cmd=lambda: show_screen("start"))

# ==========================================
# 3. INSTRUCTION SCREEN - FIXED ALIGNMENT
# ==========================================
instruct_canvas = GradientCanvas(root)
draw_glow_text(instruct_canvas, "HOW TO PLAY", h//5, font_size=60)

# FIXED: Left-aligned rules with proper spacing
rules_text = (
    "1.  System picks a random word.\n\n"
    "2.  You have 6 chances to guess.\n\n"
    "3.  Guess one letter at a time.\n\n"
    "4.  Wrong guesses reduce chances.\n\n"
    "5.  Correct word = +10 Points.\n\n"
    "6.  You get 2 minutes per word."   
)
instruct_canvas.create_text(center_x, h//2 + 10, text=rules_text, 
                            font=("Consolas", 18, "bold"), 
                            fill="white", justify="left")

btn_start = tk.Button(root, text="START GAME", font=("Arial", 18, "bold"), bg="white", fg="#005533", bd=0, padx=30, pady=10, cursor="hand2", command=start_game_logic)
instruct_canvas.create_window(center_x, h//2 + 230, window=btn_start)
nav_buttons_in_canvas(instruct_canvas, show_back=True, back_cmd=lambda: show_screen("name"))


# ==========================================
# 4. GAME SCREEN
# ==========================================
game_canvas = GradientCanvas(root)

score_text_id = game_canvas.create_text(
    center_x, h//6, 
    text="Score: 0", 
    font=("Georgia", 32, "bold italic"),
    fill="white"
)

timer_text_id = game_canvas.create_text(
    center_x, h//6 + 55, 
    text="Time Left: 2:00", 
    font=("Trebuchet MS", 22, "bold"),
    fill="#e0ffe0"
)

word_text_id = game_canvas.create_text(
    center_x, h//3 + 10, 
    text="_ _ _ _ _", 
    font=("Lucida Console", 65, "bold"),
    fill="white"
)

wrong_text_id = game_canvas.create_text(
    center_x, h//2 - 10, 
    text="Wrong: ", 
    font=("Verdana", 22, "bold italic"),
    fill="#ffcccc"
)

# CHANGED: Just show number, not 6/6
chances_text_id = game_canvas.create_text(
    center_x, h//2 + 40, 
    text="Chances Left: 6", 
    font=("Trebuchet MS", 20, "bold"),
    fill="#ffffff"
)

guess_entry = tk.Entry(root, font=("Georgia", 28, "bold"), width=4, 
                       justify="center", bg="white", fg="#333", bd=2, relief="flat")
game_canvas.create_window(center_x - 80, h//2 + 130, window=guess_entry)

btn_enter = tk.Button(root, text="GUESS", font=("Arial", 14, "bold"), 
                      bg="#333", fg="white", bd=0, padx=30, pady=12, 
                      cursor="hand2", activebackground="#555",
                      command=check_guess)
game_canvas.create_window(center_x + 80, h//2 + 130, window=btn_enter)

nav_buttons_in_canvas(game_canvas, show_back=True, back_cmd=lambda: show_screen("name"))


# ==========================================
# 5. GAME OVER SCREEN
# ==========================================
over_canvas = GradientCanvas(root)
go_card_frame = tk.Frame(root, bg=GO_CARD_BG, padx=0, pady=0)
go_card_frame.configure(highlightbackground="#dddddd", highlightthickness=1)
over_canvas.create_window(center_x, h//2, window=go_card_frame, width=400)
btn_back_go = tk.Button(root, text="⬅ BACK", font=("Arial", 14, "bold"),
                        bg=GO_BLACK, fg="white", bd=0, padx=20, pady=8,
                        activebackground="#333333", activeforeground="white",
                        cursor="hand2", command=lambda: show_screen("name"))
over_canvas.create_window(40, 40, window=btn_back_go, anchor="nw")


# ==========================================
# 6. LEADERBOARD SCREEN - SCROLLABLE, ALL SCORES
# ==========================================
lb_canvas = GradientCanvas(root)
draw_glow_text(lb_canvas, "LEADERBOARD", h//6, font_size=60)

# CHANGED: Create a frame that holds scrollable content
lb_outer_frame = tk.Frame(root, bg=LB_CARD_COLOR)
lb_outer_frame.configure(highlightbackground="#dddddd", highlightthickness=1)
lb_canvas.create_window(center_x, h//2 + 50, window=lb_outer_frame, width=500, height=450)

def refresh_leaderboard():
    # Clear everything inside outer frame
    for w_widget in lb_outer_frame.winfo_children(): 
        w_widget.destroy()
    
    # Title
    tk.Label(lb_outer_frame, text="All Players by Highest Marks", 
             font=("Arial", 13, "bold"), bg=LB_CARD_COLOR, fg="gray").pack(pady=(15, 10))
    
    # Header row
    h_frame = tk.Frame(lb_outer_frame, bg=LB_CARD_COLOR)
    h_frame.pack(fill="x", padx=20, pady=5)
    tk.Label(h_frame, text="RANK", width=8, anchor="w", 
             font=("Arial", 10, "bold"), bg=LB_CARD_COLOR, fg=LB_TEXT_COLOR).pack(side="left")
    tk.Label(h_frame, text="PLAYER NAME", width=18, anchor="w", 
             font=("Arial", 10, "bold"), bg=LB_CARD_COLOR, fg=LB_TEXT_COLOR).pack(side="left")
    tk.Label(h_frame, text="MARKS", width=8, anchor="e", 
             font=("Arial", 10, "bold"), bg=LB_CARD_COLOR, fg=LB_TEXT_COLOR).pack(side="right")
    
    # Separator line
    tk.Frame(lb_outer_frame, bg=LB_TEXT_COLOR, height=2).pack(fill="x", padx=20, pady=5)
    
    # CHANGED: Scrollable area for ALL scores
    scroll_frame = tk.Frame(lb_outer_frame, bg=LB_CARD_COLOR)
    scroll_frame.pack(fill="both", expand=True, padx=5)
    
    # Create canvas + scrollbar for scrolling
    scroll_canvas = tk.Canvas(scroll_frame, bg=LB_CARD_COLOR, highlightthickness=0, height=250)
    scrollbar = tk.Scrollbar(scroll_frame, orient="vertical", command=scroll_canvas.yview)
    scrollable_inner = tk.Frame(scroll_canvas, bg=LB_CARD_COLOR)
    
    scrollable_inner.bind("<Configure>", 
        lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all")))
    
    scroll_canvas.create_window((0, 0), window=scrollable_inner, anchor="nw", width=450)
    scroll_canvas.configure(yscrollcommand=scrollbar.set)
    
    # Enable mouse wheel scrolling
    def on_mousewheel(event):
        scroll_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    scroll_canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    scroll_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    # CHANGED: Load ALL data, not just top 10
    data = get_leaderboard()
    
    if not data:
        tk.Label(scrollable_inner, text="No scores available yet", 
                 bg=LB_CARD_COLOR, fg="gray", 
                 font=("Arial", 12), pady=30).pack()
    else:
        for i, (p_name, p_score) in enumerate(data):
            # Highlight top 3
            if i == 0:
                row_bg = "#fff9e6"  # Gold tint
                rank_text = "🥇 1"
            elif i == 1:
                row_bg = "#f0f0f0"  # Silver tint
                rank_text = "🥈 2"
            elif i == 2:
                row_bg = "#fff0e6"  # Bronze tint
                rank_text = "🥉 3"
            else:
                row_bg = LB_CARD_COLOR
                rank_text = str(i + 1)
            
            row = tk.Frame(scrollable_inner, bg=row_bg)
            row.pack(fill="x", pady=2, padx=10)
            
            tk.Label(row, text=rank_text, width=8, anchor="w", 
                     font=("Arial", 11), bg=row_bg, fg="gray").pack(side="left")
            tk.Label(row, text=p_name, width=18, anchor="w", 
                     font=("Arial", 11), bg=row_bg, fg="#333").pack(side="left")
            tk.Label(row, text=str(p_score), width=8, anchor="e", 
                     font=("Arial", 11, "bold"), bg=row_bg, fg="#333").pack(side="right")
            
            if i < len(data) - 1:
                tk.Frame(scrollable_inner, bg="#e8e8e8", height=1).pack(fill="x", padx=10)
    
    # Play Again button at bottom
    tk.Button(lb_outer_frame, text="PLAY AGAIN", font=("Arial", 12, "bold"), 
              bg=LB_TEXT_COLOR, fg="white", bd=0, padx=20, pady=10, 
              cursor="hand2", command=lambda: show_screen("name")).pack(fill="x", padx=20, pady=(10, 15))

nav_buttons_in_canvas(lb_canvas, show_back=True, back_cmd=lambda: show_screen("over"))

show_screen("start")
root.mainloop()
