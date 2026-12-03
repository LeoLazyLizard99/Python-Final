from tkinter import *
from tkinter import ttk
from google import genai
from importlib.metadata import version
from getpass import getpass
import os
import json


API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
     raise SystemExit("no key :(")

# ---------- Theme ---------- made by claude ai
BG = "#1E1E2E"
SURFACE = "#2A2A3C"
SURFACE_HOVER = "#34344A"
ACCENT = "#4FD1C5"
ACCENT_HOVER = "#2C8A82"
TEXT = "#E6E6F0"
MUTED = "#8B8BA3"
SUCCESS = "#4ADE80"
ERROR = "#F87171"

FONT_BODY = ("Segoe UI", 12)
FONT_BOLD = ("Segoe UI", 11, "bold")
FONT_HEADING = ("Segoe UI", 16, "bold")
FONT_BIG = ("Segoe UI", 32, "bold")

class Window():

    def __init__(self):
        self.window = Tk()
        self.window.configure(bg=BG)
        self.window.title("Lenguage learning :3")
        self.window.geometry("700x520")

        #states
        self.lang = ""
        self.words = []
        self.flash_index = 0
        self.q_index = 0
        self.correct = 0
        self.attempted = 0
        self.answered = False

        self.setup_style()

        self.make_start_screen()
        self.make_main_screen()

        self.start_screen.pack(fill=BOTH, expand=True)

        self.window.mainloop()

#claude made the style
    def setup_style(self):
                style = ttk.Style()
                style.theme_use("clam")   # default theme ignores most color settings
                style.configure("TNotebook", background=BG, borderwidth=0)
                style.configure("TNotebook.Tab", background=SURFACE, foreground=MUTED,
                                padding=(18, 8), font=FONT_BOLD, borderwidth=0)
                style.map("TNotebook.Tab",
                        background=[("selected", SURFACE_HOVER)],
                        foreground=[("selected", ACCENT)])
                style.configure("Accent.Horizontal.TProgressbar", troughcolor=SURFACE,
                                background=ACCENT, borderwidth=0, thickness=14)

    def make_entery(self, parent, width=20):
        return Entry(parent, width=width, bg=SURFACE, fg=TEXT, insertbackground=TEXT, relief=FLAT, font=FONT_BODY, highlightthickness=2, highlightbackground=SURFACE_HOVER, highlightcolor=ACCENT)

    def make_button(self, parent, text, command, primary=True):
        base = ACCENT if primary else SURFACE_HOVER
        hover = ACCENT_HOVER if primary else "#40405A"
        fg = BG if primary else TEXT
        button = Button(parent, text=text, command=command, width=12, bg=base, fg=fg, activebackground=hover, activeforeground=fg, relief=FLAT, bd=0, cursor="hand2", font=FONT_BOLD)
        button.bind("<Enter>", lambda e: button.config(bg=hover))
        button.bind("<Leave>", lambda e: button.config(bg=base))

        return button


#start screen
    def make_start_screen(self):
        self.start_screen = Frame(self.window, bg=BG)

        Label(self.start_screen, text="Enter Language to learn: ", bg=BG, fg=MUTED, font=FONT_BODY).grid(row=1, column=0, sticky=W, padx=20, pady=(20, 4))

        self.text_entery = self.make_entery(self.start_screen)
        self.text_entery.grid(row=2, column=0, sticky=W, padx=20, pady=5, ipady=6)

        self.make_button(self.start_screen, "Submit", self.handle_click).grid(row=3, column=0, sticky=W, padx=20, pady=10, ipady=4)

        self.output = Text(self.start_screen, width=75, height=7, wrap=WORD, bg=SURFACE, fg=TEXT, insertbackground=TEXT, relief=FLAT, font=FONT_BODY, padx=14, pady=12, highlightthickness=0)
        self.output.grid(row=7, column=0, columnspan=2, sticky=W, padx=20, pady=(10, 20))

        self.cont_buton = self.make_button(self.start_screen, "Continue", self.goto_main)
        self.cont_buton.grid(row=8,column=0, sticky=W, padx=20, ipady=4)
        self.cont_buton.grid_remove()

    def handle_click(self):
                self.output.delete("1.0","end")
                language = self.text_entery.get().strip()

                if not language:
                     self.output.insert(END, "Language first, then you can continue")
                     self.cont_buton.grid_remove()
                     return

                self.language = language
                try:
                     client = genai.Client(api_key=API_KEY)
                     response = client.models.generate_content(
                          model="gemini-3.5-flash-lite",
                          contents=f"tell me some really short history about this language: {language}. make it about one sentance"
                          )
                     self.output.insert(END,f"You entered: {language}\n\n{response.text}\n")
                except Exception as error:
                     self.output.insert(END, f"there was an error :(")

                self.cont_buton.grid()
        
    def goto_main(self):
        self.output.insert(END, "\nLoading words...")
        #self.next_button.config
        self.window.update_idletasks()

        words = self.get_words(self.language)
        label = f"Learning: {self.language.title()}"
        self.words = words
        self.flash_index = 0
        self.q_index = 0

        self.update_progress()

        self.lang_lable.config(text=label)
        self.start_screen.pack_forget()
        self.main_screen.pack(fill=BOTH, expand=True)

        self.show_flashcard()
        self.show_question()


    
#main screen
    def make_main_screen(self):
        self.main_screen = Frame(self.window, bg=BG)

        self.lang_lable = Label(self.main_screen, text="", bg=BG, fg=ACCENT, font=FONT_HEADING)
        self.lang_lable.pack(anchor=W, padx=20, pady=(16, 8))

        self.tabs = ttk.Notebook(self.main_screen)
        self.tabs.pack(fill=BOTH, expand=True)

        self.vocab_tab = Frame(self.tabs, bg=BG)
        self.quiz_tab = Frame(self.tabs, bg=BG)
        self.progress_tab = Frame(self.tabs, bg=BG)

        self.tabs.add(self.vocab_tab, text="Vocabulary")
        self.tabs.add(self.quiz_tab, text="Quizzes")
        self.tabs.add(self.progress_tab, text="Proggress")

        self.make_vocab_tab()
        self.make_quiz_tab()
        self.make_progress_tab()
        
#vocab tab
    def make_vocab_tab(self):
        Label(self.vocab_tab, text="It's vocab practice time :3 !", bg=BG, fg=MUTED, font=FONT_BIG).pack(pady=(40, 4))

        self.flash_word = Label(self.vocab_tab, text="",bg=BG, fg=ACCENT, font=FONT_HEADING)
        self.flash_word.pack(pady=(0, 20))

        self.flash_answer = Label(self.vocab_tab, text="", bg=BG, fg=ACCENT, font=FONT_HEADING)
        self.flash_answer.pack(pady=(0, 20))

        buttons = Frame(self.vocab_tab, bg=BG)
        buttons.pack(pady=10)

        self.make_button(buttons, "Show Answer", self.answer_show).pack(side=LEFT, padx=6, ipady=4)
        self.make_button(buttons, "Next Word", self.next_flashcard, primary=False).pack(side=LEFT, padx=6, ipady=4)

    def show_flashcard(self):
        self.flash_word.config(text=self.words[self.flash_index][0])
        self.flash_answer.config(text="")

    def answer_show(self):
        self.flash_answer.config(text=self.words[self.flash_index][1])

    def next_flashcard(self):
        self.flash_index = (self.flash_index + 1) % len(self.words)
        self.show_flashcard()

   
# everything quiz tab related

    def make_quiz_tab(self):
        Label(self.quiz_tab, text="Translate the word", bg=BG, fg=MUTED, font=FONT_BODY).pack(pady=(40, 4))

        self.word_label = Label(self.quiz_tab, text="", bg=BG, fg=TEXT, font=FONT_BIG)
        self.word_label.pack(pady=(0, 20))

        self.answer_entry = self.make_entery(self.quiz_tab, width=28)
        self.answer_entry.pack(pady=(0, 20))
        self.answer_entry.bind("<Return>", lambda e: self.check_answer())

        self.feedback = Label(self.quiz_tab, text="", bg=BG, fg=MUTED, font=FONT_BODY)
        self.feedback.pack(pady=(0, 15))

        buttons = Frame(self.quiz_tab, bg=BG)
        buttons.pack()

        self.make_button(buttons, "Check", self.check_answer).pack(side=LEFT, padx=6, ipady=4)
        self.make_button(buttons, "Next", self.next_question, primary=False).pack(side=LEFT, padx=6, pady=4)


    def show_question(self):
         self.word_label.config(text=self.words[self.q_index][0])
         self.answer_entry.delete(0,END)
         self.answer_entry.config(highlightbackground=SURFACE_HOVER)
         self.feedback.config(text="")
         self.answered = False

    def check_answer(self):
         if self.answered:
              return
         self.answered = True
         guess = self.answer_entry.get().strip().lower()
         answer = self.words[self.q_index][1]
         self.attempted += 1

         if guess == answer:
             self.correct += 1
             self.answer_entry.config(highlightbackground=SUCCESS)
             self.feedback.config(text=f"yup :3", fg=SUCCESS)
         else:
              self.answer_entry.config(highlightbackground=ERROR)
              self.feedback.config(text=f"Nope, that not right. it was {answer} :3", fg=ERROR)

         self.update_progress()

    def next_question(self):
         self.q_index = (self.q_index + 1) % len(self.words)
         self.show_question()
         self.answer_entry.focus()


#a proggress tab

    def make_progress_tab(self):
        Label(self.progress_tab, text="Your Progress :3", bg=BG, fg=TEXT, font=FONT_HEADING).pack(pady=(0, 20))

        self.accuracy_label = Label(self.progress_tab, text="0%", bg=BG, fg=ACCENT, font=FONT_BIG)
        self.accuracy_label.pack()

        Label(self.progress_tab, text="accuracy", bg=BG, fg=MUTED, font=FONT_BODY).pack(pady=(0, 20))


        self.progress_bar = ttk.Progressbar(self.progress_tab, length=280, maximum=100, style="Accent.Horizontal.TProgressbar")
        self.progress_bar.pack(pady=10)
    

        self.stats_label = Label(self.progress_tab, text="", bg=BG, fg=MUTED, font=FONT_BODY)
        self.stats_label.pack(pady=10)

    def update_progress(self):
         accuracy = (self.correct / self.attempted * 100) if self.attempted else 0
         self.accuracy_label.config(text=f"{accuracy:.0f}%")
         self.progress_bar["value"] = accuracy
         self.stats_label.config(
              text=f"{self.correct} correct out of {self.answered} attempted :3"
              )


    def get_words(self, language):
        #prompt was generated using claude
        prompt = (
            f"Give me 10 common beginner vocabulary words in {language}. "
            "Return only a JSON array of exactly 10 objects. Each object has two keys: "
            '"word" (the word in that language) and "translation" (its English meaning). '
            "The translation must be one common English word or short phrase, "
            "all lowercase, with no punctuation or parentheses."
        )

        try:
            client = genai.Client(api_key=API_KEY)
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            text = response.text.replace("'''json", "").replace("```", "").strip()   #claude helped with this part

            data = json.loads(text)

            words = []

            for item in data:
                word = str(item["word"]).strip()
                meaning = str(item["translation"]).strip().lower()
                if word and meaning:
                    words.append((word, meaning))
            return words[:10] if len(words) >= 3 else None
        except Exception as error:
            print("could not generate words for reason: ", error)
            return None


   
    

    

if __name__ == "__main__":

    main_window = Window()
