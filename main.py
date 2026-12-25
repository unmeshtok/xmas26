"""Christmas Trivia - a small quiz game built with Tkinter."""

import random
import tkinter as tk

# Each entry: (question, correct answer, [three wrong answers])
# Add your own questions by copying a line and editing it.
QUESTIONS = [
    ("Which country is credited with starting the modern Christmas tree tradition?",
     "Germany", ["France", "Italy", "Spain"]),
    ("What is Scrooge's first name in 'A Christmas Carol'?",
     "Ebenezer", ["Ezekiel", "Edmund", "Elijah"]),
    ("How many reindeer pull the sleigh in 'A Visit from St. Nicholas'?",
     "8", ["6", "9", "12"]),
    ("Which reindeer is NOT named in 'A Visit from St. Nicholas'?",
     "Rudolph", ["Comet", "Cupid", "Vixen"]),
    ("What do people traditionally kiss under at Christmas?",
     "Mistletoe", ["Holly", "Ivy", "A wreath"]),
    ("In the song, what is Frosty the Snowman's nose made of?",
     "A button", ["A carrot", "A lump of coal", "A pine cone"]),
    ("Which country sends London its Trafalgar Square Christmas tree each year?",
     "Norway", ["Canada", "Sweden", "Finland"]),
    ("Who wrote 'Jingle Bells'?",
     "James Lord Pierpont", ["Irving Berlin", "Franz Gruber", "Mel Torme"]),
    ("In 'Home Alone', which city does the family fly to?",
     "Paris", ["London", "Rome", "Madrid"]),
    ("Which fast food is a popular Christmas meal in Japan?",
     "Fried chicken", ["Pizza", "Hamburgers", "Tacos"]),
    ("Which red-leafed Christmas plant is native to Mexico?",
     "Poinsettia", ["Amaryllis", "Holly", "Christmas rose"]),
    ("In which language is 'Silent Night' originally written?",
     "German", ["English", "Latin", "French"]),
]

QUESTIONS_PER_GAME = 10
WIDTH, HEIGHT = 640, 600

RED, DARK_RED = "#b3001b", "#7a0012"
GREEN, DARK_GREEN = "#146b3a", "#0b3d20"
GOLD, CREAM, WHITE = "#f8b229", "#fff8e7", "#ffffff"


class TriviaGame:
    def __init__(self, root):
        self.root = root
        root.title("Christmas Trivia")
        root.geometry(f"{WIDTH}x{HEIGHT}")
        root.resizable(False, False)
        root.configure(bg=DARK_GREEN)

        self.build_header()

        self.status = tk.Label(root, bg=DARK_GREEN, fg=GOLD,
                               font=("Helvetica", 13, "bold"))
        self.status.pack(pady=(12, 4))

        self.question = tk.Label(root, bg=DARK_GREEN, fg=WHITE,
                                 font=("Helvetica", 17, "bold"),
                                 wraplength=560, height=3)
        self.question.pack(padx=20)

        # Labels act as buttons because macOS ignores colours on tk.Button
        self.options = []
        for i in range(4):
            label = tk.Label(root, font=("Helvetica", 14), width=38,
                             pady=9, cursor="hand2")
            label.pack(pady=4)
            label.bind("<Button-1>", lambda event, n=i: self.choose(n))
            self.options.append(label)
            root.bind(str(i + 1), lambda event, n=i: self.choose(n))

        self.feedback = tk.Label(root, bg=DARK_GREEN, fg=CREAM,
                                 font=("Helvetica", 13))
        self.feedback.pack(pady=6)

        self.next_button = tk.Label(root, bg=GOLD, fg=DARK_GREEN,
                                    font=("Helvetica", 14, "bold"),
                                    padx=24, pady=8, cursor="hand2")
        self.next_button.bind("<Button-1>", lambda event: self.advance())
        root.bind("<Return>", lambda event: self.advance())

        self.start_game()

    # ---------- snowy header ----------
    def build_header(self):
        self.canvas = tk.Canvas(self.root, width=WIDTH, height=90,
                                bg=RED, highlightthickness=0)
        self.canvas.pack()
        self.flakes = []
        for _ in range(45):
            x, y = random.randint(0, WIDTH), random.randint(0, 90)
            size = random.randint(2, 5)
            flake = self.canvas.create_oval(x, y, x + size, y + size,
                                            fill=WHITE, outline="")
            self.flakes.append((flake, size / 3))
        self.canvas.create_text(WIDTH / 2, 45, text="🎄 Christmas Trivia 🎄",
                                fill=WHITE, font=("Helvetica", 26, "bold"))
        self.snow()

    def snow(self):
        for flake, speed in self.flakes:
            self.canvas.move(flake, 0, speed)
            if self.canvas.coords(flake)[1] > 90:
                self.canvas.move(flake, 0, -95)
        self.root.after(40, self.snow)

    # ---------- game logic ----------
    def start_game(self):
        count = min(QUESTIONS_PER_GAME, len(QUESTIONS))
        self.round = random.sample(QUESTIONS, count)
        self.index = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        text, self.answer, wrong = self.round[self.index]
        self.choices = random.sample([self.answer] + wrong, 4)
        self.answered = False
        self.finished = False

        self.status.config(
            text=f"Question {self.index + 1} of {len(self.round)}    "
                 f"Score: {self.score}")
        self.question.config(text=text)
        for label, choice in zip(self.options, self.choices):
            label.config(text=choice, bg=CREAM, fg=DARK_GREEN)
            label.pack(pady=4, before=self.feedback)
        self.feedback.config(text="")
        self.next_button.pack_forget()

    def choose(self, n):
        if self.answered or self.finished:
            return
        self.answered = True

        if self.choices[n] == self.answer:
            self.score += 1
            self.feedback.config(text="Correct! Ho ho ho! 🎅")
        else:
            self.options[n].config(bg=DARK_RED, fg=WHITE)
            self.feedback.config(text=f"Not quite. It was {self.answer}.")

        self.options[self.choices.index(self.answer)].config(bg=GREEN, fg=WHITE)
        self.status.config(
            text=f"Question {self.index + 1} of {len(self.round)}    "
                 f"Score: {self.score}")

        last = self.index == len(self.round) - 1
        self.next_button.config(text="See results" if last else "Next question")
        self.next_button.pack(pady=4)

    def advance(self):
        if self.finished:
            self.start_game()
        elif self.answered:
            self.index += 1
            if self.index < len(self.round):
                self.show_question()
            else:
                self.show_results()

    def show_results(self):
        self.finished = True
        total = len(self.round)
        if self.score == total:
            message = "Perfect! You're top of the Nice List! 🌟"
        elif self.score >= total * 0.6:
            message = "Great job! Santa is impressed. 🎁"
        else:
            message = "Time to watch more Christmas movies! ❄"

        self.status.config(text="Game over")
        self.question.config(text=f"You scored {self.score} out of {total}")
        for label in self.options:
            label.pack_forget()
        self.feedback.config(text=message)
        self.next_button.config(text="Play again")
        self.next_button.pack(pady=4)


if __name__ == "__main__":
    window = tk.Tk()
    TriviaGame(window)
    window.mainloop()
