# Text in triple quotes at the top of a file describes it (a "docstring").
"""Christmas Trivia - a small quiz game built with Tkinter."""

# Lines starting with # are comments. Python ignores them.

# ============================================================
# 1. IMPORTS: borrow code that comes with Python
# ============================================================
# "random" picks things by chance (shuffling, random numbers).
import random
# "tkinter" makes windows and buttons. "as tk" gives it a shorter name.
import tkinter as tk
import time
import math

# ============================================================
# 2. DATA AND SETTINGS
# ============================================================
# Names in CAPITALS are settings that stay the same while the game runs.
# How many questions are asked in one game.
QUESTIONS_PER_GAME = 10
TIME_LIMIT = 10
SCORE_MULTIPLIER = 5
TARGET_PERCENT = .6
MAX_SCORE = TIME_LIMIT * SCORE_MULTIPLIER * QUESTIONS_PER_GAME
TARGET_SCORE = int(TARGET_PERCENT * MAX_SCORE)
# QUESTIONS is a list, written between [ ].
# Each item is a tuple, written between ( ), holding three things:
#   1. the question (text in quotes is called a "string")
#   2. the correct answer
#   3. a list of three wrong answers
# Commas separate the items.
QUESTIONS = [
    # Question about Christmas trees
    ("Which country is credited with starting the modern Christmas tree tradition?",
     "Germany", ["France", "Italy", "Spain"]),
    # Question about A Christmas Carol
    ("What is Scrooge's first name in 'A Christmas Carol'?",
     "Ebenezer", ["Ezekiel", "Edmund", "Elijah"]),
    # About the game
    ("Who do you need to save the Christmas town from?",
     "Krampus", ["Evil Santa Claus", "Mrs. Claus", "All the Naughty Children"]),
    # REPLACE
    ("Which reindeer is NOT named in 'A Visit from St. Nicholas'?",
     "Rudolph", ["Comet", "Cupid", "Vixen"]),
    # Question about a kissing tradition
    ("What do people traditionally kiss under at Christmas?",
     "Mistletoe", ["Holly", "Ivy", "A wreath"]),
    # Question about Frosty the Snowman
    ("In the song, what is Frosty the Snowman's nose made of?",
     "A button", ["A carrot", "A lump of coal", "A pine cone"]),
    # REPLACE
    ("Which country sends London its Trafalgar Square Christmas tree each year?",
     "Norway", ["Canada", "Sweden", "Finland"]),
    # REPLACE
    ("Who wrote 'Jingle Bells'?",
     "James Lord Pierpont", ["Irving Berlin", "Franz Gruber", "Mel Torme"]),
    # Question about Home Alone
    ("In 'Home Alone', which city does the family fly to?",
     "Paris", ["London", "Rome", "Madrid"]),
    # Question about Christmas food in Japan
    ("Which fast food is a popular Christmas meal in Japan?",
     "Fried chicken", ["Pizza", "Hamburgers", "Tacos"]),
    # REPLACE
    ("Which red-leafed Christmas plant is native to Mexico?",
     "Poinsettia", ["Amaryllis", "Holly", "Christmas rose"]),
    # Question about Silent Night
    ("In which language is 'Silent Night' originally written?",
     "German", ["English", "Latin", "French"]),
# This ] closes the list of questions.
]


# Window size in pixels (the dots on your screen).
WIDTH, HEIGHT = 640, 600

# Colours written as hex codes: #RRGGBB (amounts of red, green, blue).
RED, DARK_RED = "#b3001b", "#7a0012"
GREEN, DARK_GREEN = "#146b3a", "#0b3d20"
GOLD, CREAM, WHITE = "#f8b229", "#fff8e7", "#ffffff"


# ============================================================
# 3. THE GAME
# ============================================================
# A class is a blueprint that groups data and functions together.
class TriviaGame:
    # "def" creates a function: a named set of instructions.
    # __init__ is special: it runs automatically when the game is created.
    # "self" means this game. "root" is the main window.
    def __init__(self, root):
        # Remember the window so other functions can use it.
        self.root = root
        # Text shown in the window's title bar.
        root.title("Christmas Trivia")
        # Set the size. An f-string puts values inside {}: "640x600".
        root.geometry(f"{WIDTH}x{HEIGHT}")
        # Stop the player resizing the width or height.
        root.resizable(False, False)
        # Background colour ("bg" is short for background).
        root.configure(bg=DARK_GREEN)

        # Draw the banner at the top.
        self.build_header()

        # A Label shows text. "fg" (foreground) is the text colour.
        # This one will show the question number and score.
        self.status = tk.Label(root, bg=DARK_GREEN, fg=GOLD,
                               font=("Helvetica", 13, "bold"))
        # pack() places it in the window, below the previous item.
        # pady adds space above (12) and below (4).
        self.status.pack(pady=(12, 4))


        # the timer
        self.timer_label = tk.Label(root, bg=DARK_GREEN, fg=WHITE,
                            font=("Helvetica", 14, "bold"))
        self.timer_label.pack()
        self.timer_id = None 

        # Label for the question. wraplength starts a new line when
        # the text is wider than 560 pixels. height is in text lines.
        self.question = tk.Label(root, bg=DARK_GREEN, fg=WHITE,
                                 font=("Helvetica", 17, "bold"),
                                 wraplength=560, height=3)
        # padx adds space on the left and right.
        self.question.pack(padx=20)

        # The answer "buttons" are Labels, because macOS ignores
        # colours on real tk buttons.
        # Start with an empty list to hold them.
        self.options = []
        # A loop: repeat the indented lines with i = 0, 1, 2, 3.
        for i in range(4):
            # Make one answer box. cursor="hand2" shows a pointing hand.
            label = tk.Label(root, font=("Helvetica", 14), width=38,
                             pady=9, cursor="hand2")
            # Show it, with a small gap.
            label.pack(pady=4)
            # "<Button-1>" means a left click. lambda makes a tiny
            # function to run on click. n=i saves this box's number.
            label.bind("<Button-1>", lambda event, n=i: self.choose(n))
            # Add the box to the list.
            self.options.append(label)
            # Make keys 1-4 work too. str() turns a number into text.
            root.bind(str(i + 1), lambda event, n=i: self.choose(n))

        # Label for "Correct!" or "Not quite".
        self.feedback = tk.Label(root, bg=DARK_GREEN, fg=CREAM,
                                 font=("Helvetica", 13))
        # Place it under the answers.
        self.feedback.pack(pady=6)

        # The Next button. It isn't packed yet, so it's invisible.
        self.next_button = tk.Label(root, bg=GOLD, fg=DARK_GREEN,
                                    font=("Helvetica", 14, "bold"),
                                    padx=24, pady=8, cursor="hand2")
        # Clicking it runs advance().
        self.next_button.bind("<Button-1>", lambda event: self.advance())
        # Pressing Enter ("<Return>") does the same.
        root.bind("<Return>", lambda event: self.advance())

        # Setup is done, so begin the first game.
        self.show_intro()

    def show_intro(self):
        self.intro = tk.Frame(self.root, bg=DARK_GREEN)
        # start at y=90, just below the banner, and fill the rest
        self.intro.place(x=0, y=90, relwidth=1, height=HEIGHT - 90)


        tk.Label(self.intro,
                text=f"Press Enter to continue. \nYou need {TARGET_SCORE} out of {MAX_SCORE} to win!",
                bg=DARK_GREEN, fg=WHITE, font=("Helvetica", 14)).pack(pady=10)

        start = tk.Label(self.intro, text="Start game", bg=GOLD, fg=DARK_GREEN,
                        font=("Helvetica", 16, "bold"), padx=30, pady=10,
                        cursor="hand2")

        

        start.pack(pady=30)
        start.bind("<Button-1>", lambda event: self.begin())

    def begin(self):
        self.intro.destroy()  # remove the intro and everything in it
        self.intro = None     # remember that it's gone
        self.start_game()

    # ---------- snowy header ----------
    # Draws the red banner.
    def build_header(self):
        # A Canvas is an area you can draw on.
        # highlightthickness=0 removes its thin border.
        self.canvas = tk.Canvas(self.root, width=WIDTH, height=90,
                                bg=RED, highlightthickness=0)
        # Show the canvas.
        self.canvas.pack()
        # A list to remember every snowflake.
        self.flakes = []
        # Repeat 45 times. "_" means we don't need the counter.
        for _ in range(45):
            # Pick a random position: x goes across, y goes down.
            x, y = random.randint(0, WIDTH), random.randint(0, 90)
            # Pick a random size from 2 to 5 pixels.
            size = random.randint(2, 5)
            # Draw a circle inside the box from (x, y) to the far corner.
            flake = self.canvas.create_oval(x, y, x + size, y + size,
                                            fill=WHITE, outline="")
            # Save the flake and its speed. Bigger ones fall faster.
            self.flakes.append((flake, size / 3))
        # Write the title in the middle, on top of the snow.
        self.canvas.create_text(WIDTH / 2, 45, text="🎄 Christmas Trivia 🎄",
                                fill=WHITE, font=("Helvetica", 26, "bold"))
        # Start the snow moving.
        self.snow()

    # Moves the snow one small step.
    def snow(self):
        # Go through the flakes one at a time.
        for flake, speed in self.flakes:
            # Move it 0 pixels across and "speed" pixels down.
            self.canvas.move(flake, 0, speed)
            # coords(...)[1] is the flake's top edge. Is it off the bottom?
            if self.canvas.coords(flake)[1] > 90:
                # Yes: move it back up above the top.
                self.canvas.move(flake, 0, -95)
        # Run snow() again after 40 milliseconds. This makes animation.
        self.root.after(40, self.snow)

    # ---------- game logic ----------
    # Sets up a new game.
    def start_game(self):
        # min() takes the smaller number, so we never ask for
        # more questions than exist. len() counts items.
        count = min(QUESTIONS_PER_GAME, len(QUESTIONS))
        # Pick that many different questions at random.
        self.round = random.sample(QUESTIONS, count)
        # Which question we're on. Counting starts at 0.
        self.index = 0
        # Nobody has scored yet.
        self.score = 0
        self.correct = 0
        # Show the first question.
        self.show_question()

    # Puts the current question on screen.
    def show_question(self):
        # Split the question into its three parts.
        text, self.answer, wrong = self.round[self.index]
        # Join right and wrong answers, then shuffle all 4.
        self.choices = random.sample([self.answer] + wrong, 4)
        # True/False values. The player hasn't answered yet...
        self.answered = False
        # ...and the game isn't over.
        self.finished = False

        # config() changes a label. index + 1 so we show 1, not 0.
        self.status.config(
            text=f"Question {self.index + 1} of {len(self.round)}    "
                 f"Score: {self.score}")
        # Show the question.
        self.question.config(text=text)
        # zip() pairs the first box with the first answer, and so on.
        for label, choice in zip(self.options, self.choices):
            # Write the answer and reset the colours.
            label.config(text=choice, bg=CREAM, fg=DARK_GREEN)
            # Show the box again (it's hidden after a game ends).
            label.pack(pady=4, before=self.feedback)
        # Clear the old message.
        self.feedback.config(text="")
        # Hide the Next button.
        self.next_button.pack_forget()
        self.deadline = time.monotonic() + TIME_LIMIT
        return self.update_timer()


    def update_timer(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            self.timer_label.config(text="⏰ 0")
            self.time_up()
            return 0
        self.timer_label.config(text=f"⏰ {int(remaining) + 1}")
        self.timer_id = self.root.after(200, self.update_timer)  # check again in 0.2s
        return remaining

    def stop_timer(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def time_up(self):
        self.answered = True
        self.feedback.config(text=f"Time's up! It was {self.answer}.")
        self.finish_question()
    # Runs when answer number n (0 to 3) is picked.
    def choose(self, n):
        if self.intro is not None:
            return
        # If already answered, or the game is over...
        if self.answered or self.finished:
            # ...leave the function and do nothing.
            return
        # Record that they've answered.
        self.answered = True

        # == asks "are these equal?"
        if self.choices[n] == self.answer:
            # Right: add 1 to the score.
            remaining = self.deadline - time.monotonic()
            seconds_left = max(0, math.ceil(remaining))
            points = SCORE_MULTIPLIER * seconds_left
            self.score += points
            self.correct += 1
            self.feedback.config(text=f"Correct! +{points} points 🎅")
        # Otherwise the answer was wrong.
        else:
            # Turn their choice red and show the right answer.
            self.options[n].config(bg=DARK_RED, fg=WHITE)
            self.feedback.config(text=f"Not quite. It was {self.answer}.")
        self.finish_question()

       


    def finish_question(self):
        self.stop_timer()
         # index() finds where the right answer is. Turn that box green.
        self.options[self.choices.index(self.answer)].config(bg=GREEN, fg=WHITE)
        # Update the score shown.
        self.status.config(
            text=f"Question {self.index + 1} of {len(self.round)}    "
                 f"Score: {self.score}")

        # Is this the last question? "last" is True or False.
        last = self.index == len(self.round) - 1
        # Choose the button's wording to match.
        self.next_button.config(text="See results" if last else "Next question")
        # Show the button.
        self.next_button.pack(pady=4)
    
    # Runs when Next is clicked or Enter is pressed.
    def advance(self):
        if self.intro is not None:
            self.begin()
            return
        # On the results screen: play again.
        if self.finished:
            self.start_game()
        # "elif" means "otherwise, if". Only move on after an answer.
        elif self.answered:
            # Go to the next question number.
            self.index += 1
            # Any questions left?
            if self.index < len(self.round):
                return self.show_question()
            # None left.
            else:
                self.show_results()
                return None

    # Shows the end screen.
    def show_results(self):
        # The game is over.
        self.finished = True
        # Number of questions in this game.
        total = len(self.round)
        # All correct?
        if self.score >= TARGET_SCORE:
            message = "Nice job! Here's your hint: There are five digits to the code. The sum of the digits is 21, and none of them repeat."
        # At least 60% correct?
        else:
            message = f"Try again! You need {TARGET_SCORE} points."

        # Show the final text.
        self.status.config(text="Game over")
        self.question.config(text=f"{self.correct} out of {total} correct\n{self.score} points")
        # Hide all four answer boxes.
        for label in self.options:
            label.pack_forget()
        # Show the message.
        self.feedback.config(text=message)
        # Reuse the Next button as "Play again".
        self.next_button.config(text="Play again")
        self.next_button.pack(pady=4)


# ============================================================
# 4. START THE PROGRAM
# ============================================================
# True only when you run this file, not when another file imports it.
if __name__ == "__main__":
    # Create the main window.
    window = tk.Tk()
    # Build the game inside it.
    TriviaGame(window)
    # Keep the window open, waiting for clicks and key presses.
    window.mainloop()