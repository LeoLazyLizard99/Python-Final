# Language learning app for Python final.
# By Florian Rabe
# the style was made by Gemini AI, also some of the more complex logic and prompts were made with the help of gemini

from tkinter import *
from tkinter import ttk
from google import genai
from importlib.metadata import version
from getpass import getpass
import os
import json
import sqlite3
import random


API_KEY = os.environ.get("GEMINI_API_KEY") # github would not let me commit with this in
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

#make database file (claude helped)
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "language_results.db")

#dificulty setting
Deficulty_hints = {
     "Easy":"Use very common words and short simple sentences.",
     "Medium":"Use less basic words and longer sentences with some past or future tense.",
     "Hard":"Use challenging words or expressions and complex sentences."
}

class Window():

    def __init__(self):
        self.window = Tk()
        self.window.configure(bg=BG)
        self.window.title("Lenguage learning :3")
        self.window.geometry("760x650")

        #states
        self.session_id = None
        self.lang = ""
        self.words = []
        self.questions = []
        self.user_answers = []
        self.difficulty = "Easy"
        self.topic = ""
        self.flash_index = 0
        self.q_index = 0
        self.correct = 0
        self.attempted = 0
        self.answered = False

        self.setup_database()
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

        Label(self.start_screen, text="Pick or type a topic: ", bg=BG, fg=MUTED, font=FONT_BODY).grid(row=3, column=0, sticky=W, padx=20, pady=(10, 4))

        self.topic_box = ttk.Combobox(self.start_screen, width=19, font=FONT_BODY, values=["food", "travel", "school", "everyday conversations"])
        self.topic_box.grid(row=4, column=0, sticky=W, padx=20, pady=5, ipady=4)

        Label(self.start_screen, text="Difficulty: ", bg=BG, fg=MUTED, font=FONT_BODY).grid(row=5, column=0, sticky=W, padx=20, pady=(10, 4))

        self.difficulty_box = ttk.Combobox(self.start_screen, width=19, font=FONT_BODY, state="readonly", values=["Easy", "Medium", "Hard"])
        self.difficulty_box.current(0)
        self.difficulty_box.grid(row=6, column=0, sticky=W, padx=20, pady=5, ipady=4)

        self.make_button(self.start_screen, "Submit", self.handle_click).grid(row=7, column=0, sticky=W, padx=20, pady=10, ipady=4)

        self.output = Text(self.start_screen, width=75, height=7, wrap=WORD, bg=SURFACE, fg=TEXT, insertbackground=TEXT, relief=FLAT, font=FONT_BODY, padx=14, pady=12, highlightthickness=0)
        self.output.grid(row=8, column=0, columnspan=2, sticky=W, padx=20, pady=(10, 20))

        self.cont_buton = self.make_button(self.start_screen, "Continue", self.goto_main)
        self.cont_buton.grid(row=9,column=0, sticky=W, padx=20, ipady=4)
        self.cont_buton.grid_remove()

    def handle_click(self):
                self.output.delete("1.0","end")
                language = self.text_entery.get().strip()
                topic = self.topic_box.get().strip()

                if not language or not topic:
                     self.output.insert(END, "Language and topic first, then you can continue")
                     self.cont_buton.grid_remove()
                     return

                self.language = language
                self.topic = topic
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
        language = self.text_entery.get().strip()
        topic = self.topic_box.get().strip()
        if not language or not topic:
            self.output.insert(END, "\nPick a language and a topic first")
            return
        self.language = language
        self.topic = topic
        self.difficulty = self.difficulty_box.get()

        self.output.insert(END, "\nLoading words and quiz...")
        self.window.update_idletasks()

        words = self.get_words(self.language, self.topic, self.difficulty)
        questions = self.get_quiz(words) if words else None
        if not questions:
            self.output.insert(END, "\nCouldn't make the lesson, press Continue to try again :(")
            return

        self.words = words
        self.questions = questions
        self.flash_index = 0
        self.session_id = self.save_lesson()

        self.lang_lable.config(text=f"Learning: {self.language.title()} - {self.topic.title()} ({self.difficulty})")
        self.start_screen.pack_forget()
        self.main_screen.pack(fill=BOTH, expand=True)

        self.show_flashcard()
        self.show_sentance()
        self.show_quiz_intro()
        self.show_saved_list()
        self.tabs.select(self.vocab_tab)


    
#main screen

    def goto_start(self):
        self.main_screen.pack_forget()
        self.output.delete("1.0", "end")
        self.cont_buton.grid_remove()
        self.start_screen.pack(fill=BOTH, expand=True)
        self.show_quiz_intro()

    def make_main_screen(self):
        self.main_screen = Frame(self.window, bg=BG)

        top = Frame(self.main_screen, bg=BG)
        top.pack(fill=X, padx=20, pady=(16, 8))

        self.lang_lable = Label(self.main_screen, text="", bg=BG, fg=ACCENT, font=FONT_HEADING)
        self.lang_lable.pack(anchor=W, padx=20, pady=(16, 8))

        self.make_button(top, "New Lesson", self.goto_start, primary=False).pack(side=RIGHT, ipady=2)

        self.tabs = ttk.Notebook(self.main_screen)
        self.tabs.pack(fill=BOTH, expand=True)

        self.vocab_tab = Frame(self.tabs, bg=BG)
        self.sentence_tab = Frame(self.tabs, bg=BG)
        self.quiz_tab = Frame(self.tabs, bg=BG)
        self.progress_tab = Frame(self.tabs, bg=BG)
        self.saved_tab = Frame(self.tabs, bg=BG)

        self.tabs.add(self.vocab_tab, text="Vocabulary")
        self.tabs.add(self.sentence_tab, text="Sentence")
        self.tabs.add(self.quiz_tab, text="Quizzes")
        self.tabs.add(self.progress_tab, text="Proggress")
        self.tabs.add(self.saved_tab, text="Saved")

        self.make_vocab_tab()
        self.make_sentance_tab()
        self.make_quiz_tab()
        self.make_progress_tab()
        self.make_saved_tab()

    def make_text_box(self, parent, height=15):
         frame = Frame(parent, bg=BG)
         scrollbar = ttk.Scrollbar(frame, orient=VERTICAL)
         box = Text(frame, width=40, height=height, wrap=WORD, bg=SURFACE, fg=TEXT, relief=FLAT, font=FONT_BODY, padx=14, pady=12, highlightthickness=0, yscrollcommand=scrollbar.set, state=DISABLED)
         scrollbar.config(command=box.yview)
         scrollbar.pack(side=RIGHT, fill=Y)
         box.pack(side=LEFT, fill=BOTH, expand=True)
         box.tag_config("word", foreground=ACCENT, font=FONT_BOLD)
         box.tag_config("muted", foreground=ACCENT)
         box.tag_config("good", foreground=SUCCESS)
         box.tag_config("bad", foreground=ERROR)
         return frame, box

    def clear_box(self, box):
         box.config(state=NORMAL)
         box.delete("1.0", END)
         box.config(state=DISABLED)

    def add_text(self, box, text, tag=None):
         box.config(state=NORMAL)
         box.insert(END, text, tag)
         box.config(state=DISABLED)
    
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


#sentance tab

    def make_sentance_tab(self):
         Label(self.sentence_tab, text="Words in sentences :3", bg=BG, fg=MUTED, font=FONT_BODY).pack(pady=(12, 4))
         frame, self.sentence_box = self.make_text_box(self.sentence_tab)
         frame.pack(fill=BOTH, expand=True, padx=20, pady=(4, 20))

    def show_sentance(self):
         self.clear_box(self.sentence_box)
         for number, (word, meaning, sentance, sentance_meaning) in enumerate(self.words, start=1):
              self.add_text(self.sentence_box, f"{number}. {word} = {meaning}\n", "word")
              self.add_text(self.sentence_box, f"{sentance}\n")
              self.add_text(self.sentence_box, f"{sentance_meaning}\n\n", "muted")

   
# everything quiz tab related

    def make_quiz_tab(self):
        self.intro_frame = Frame(self.quiz_tab, bg=BG)
        self.quiz_frame = Frame(self.quiz_tab, bg=BG)
        self.results_frame = Frame(self.quiz_tab, bg=BG)

        Label(self.intro_frame, text="Ready for quiz? :3", bg=BG, fg=TEXT, font=FONT_HEADING).pack(pady=(60, 8))
        Label(self.intro_frame, text="Look over the Sentace and Vocab tabs first.\nOnce you start the other tabs will be locked untill you finish", bg=BG, fg=MUTED, font=FONT_BODY).pack(pady=(0, 20))
        self.make_button(self.intro_frame, "Start Quiz :3", self.start_quiz).pack(ipady=4)


        self.number_label = Label(self.quiz_frame, text="", bg=BG, fg=MUTED, font=FONT_BODY)
        self.number_label.pack(pady=(20, 8))

        self.word_label = Label(self.quiz_frame, text="", bg=BG, fg=TEXT, font=FONT_HEADING, wraplength=640)
        self.word_label.pack(pady=(0, 16))

        self.choice = StringVar()
        self.choice_buttons = []
        for i in range(4):
             button = Radiobutton(self.quiz_frame, variable=self.choice, bg=SURFACE, fg=TEXT, selectcolor=BG, activebackground=SURFACE_HOVER, activeforeground=TEXT, font=FONT_BODY, anchor=W, width=40, padx=10, highlightthickness=0)
             button.pack(pady=3,ipady=3)
             self.choice_buttons.append(button)


        self.feedback = Label(self.quiz_frame, text="", bg=BG, fg=MUTED, font=FONT_BODY, wraplength=640)
        self.feedback.pack(pady=10)

        buttons = Frame(self.quiz_frame, bg=BG)
        buttons.pack()

        self.make_button(buttons, "Submit", self.check_answer).pack(side=LEFT, padx=6, ipady=4)
        self.make_button(buttons, "Next", self.next_question, primary=False).pack(side=LEFT, padx=6, ipady=4)
        self.make_button(buttons, "exit Quiz", self.show_quiz_intro, primary=False).pack(side=LEFT, padx=6, ipady=4)

        self.score_label = Label(self.results_frame, text="", bg=BG, fg= ACCENT, font=FONT_HEADING)
        self.score_label.pack(pady=(16, 8))

        self.make_button(self.results_frame, "Try Again :3", self.start_quiz).pack(side=BOTTOM, pady=(4, 16), ipady=4)
        frame, self.results_box = self.make_text_box(self.results_frame, height=10)
        frame.pack(fill=BOTH, expand=True, padx=20, pady=4)

    def start_quiz(self):
         self.set_tabs_locked(True)
         self.intro_frame.pack_forget()
         random.shuffle(self.questions)
         self.q_index = 0
         self.correct = 0
         self.attempted = 0
         self.user_answers = []
         self.results_frame.pack_forget()
         self.quiz_frame.pack(fill=BOTH, expand=True)
         self.update_progress()
         self.show_question()

    def set_tabs_locked(self, locked):
         state = "disabled" if locked else "normal"
         for tab in (self.vocab_tab, self.sentence_tab, self.progress_tab, self.saved_tab):
              self.tabs.tab(tab, state=state)

    def show_quiz_intro(self):
         self.set_tabs_locked(False)
         self.correct = 0
         self.attempted = 0
         self.update_progress()
         self.quiz_frame.pack_forget()
         self.results_frame.pack_forget()
         self.intro_frame.pack(fill=BOTH, expand=True)


    def show_question(self):
         question = self.questions[self.q_index]
         self.number_label.config(text=f"Quesxtion {self.q_index + 1} of {len(self.questions)}")
         self.word_label.config(text=question["question"])
         self.choice.set("")
         choices = random.sample(question["choices"], len(question["choices"]))
         for button, text in zip(self.choice_buttons, choices):
              button.config(text=text, value=text, state=NORMAL)
         self.feedback.config(text="", fg=MUTED)
         self.answered = False

    def check_answer(self):
         if self.answered:
              return
         guess = self.choice.get()
         if not guess:
              self.feedback.config(text="pick an answer first :3", fg=MUTED)
              return

         self.answered = True
         answer = self.questions[self.q_index]["answer"]
         self.user_answers.append(guess)
         self.attempted += 1
         for button in self.choice_buttons:
              button.config(state=DISABLED)

         if guess == answer:
              self.correct += 1
              self.feedback.config(text="Correcto :3", fg=SUCCESS)
         else:
              self.feedback.config(text=f"Incorrect buzzer... the correct answer was {answer}", fg=ERROR)

         self.update_progress()

         if self.attempted == len(self.questions):
              self.save_score()
              self.show_saved_list()
              self.feedback.config(text=self.feedback.cget("text") + "\nPress Next to see your score")

    def next_question(self):
         if not self.answered:
              self.feedback.config(text="submit an answer first :3", fg=MUTED)
              return
         if self.q_index + 1 < len(self.questions):
              self.q_index += 1
              self.show_question()
         else:
              self.show_result()

    def show_result(self):
         self.set_tabs_locked(False)
         self.quiz_frame.pack_forget()
         self.results_frame.pack(fill=BOTH, expand=True)
         self.score_label.config(text=f"Final score: {self.correct} / {len(self.questions)}")
         self.clear_box(self.results_box)
         for number, (question, guess) in enumerate(zip(self.questions, self.user_answers), start=1):
              self.add_text(self.results_box, f"{number}. {question['question']}\n", "word")
              tag = "good" if guess == question["answer"] else "bad"
              self.add_text(self.results_box, f"Your answer: {guess}\n", tag)
              self.add_text(self.results_box, f"Correct answer: {question['answer']}\n\n")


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
         self.stats_label.config(text=f"{self.correct} correct out of {self.answered} attempted :3")


#saved tab

    def make_saved_tab(self):
         Label(self.saved_tab, text="Click a lesson to review it", bg=BG, fg=MUTED, font=FONT_BODY).pack(pady=(12, 4))

         self.saved_list = Listbox(self.saved_tab, height=6, bg=SURFACE, fg=TEXT, selectbackground=ACCENT, selectforeground=BG, relief=FLAT, font=FONT_BODY, highlightthickness=0, exportselection=False)
         self.saved_list.pack(fill=X, padx=20, pady=4)
         self.saved_list.bind("<<ListboxSelect>>", self.show_saved_lesson)

         frame, self.saved_box = self.make_text_box(self.saved_tab, height=10)
         frame.pack(fill=BOTH, expand=True, padx=20, pady=(4, 20))
         self.saved_ids = []

    def show_saved_list(self):
         db = sqlite3.connect(DB_FILE)
         rows = db.execute("SELECT id, language, topic, difficulty, created FROM lessons ORDER BY id DESC").fetchall()
         db.close()

         self.saved_list.delete(0, END)
         self.clear_box(self.saved_box)
         self.saved_ids = []
         for lesson_id, language, topic, difficulty, created in rows:
              self.saved_ids.append(lesson_id)
              self.saved_list.insert(END, f"{created}  {language.title()} - {topic.title()} ({difficulty})")

    def show_saved_lesson(self, event):
         selected = self.saved_list.curselection()
         if not selected:
              return
         lesson_id = self.saved_ids[selected[0]]

         db = sqlite3.connect(DB_FILE)
         scores = db.execute("SELECT score, total, taken FROM scores WHERE lesson_id = ?", (lesson_id,)).fetchall()
         words = db.execute("SELECT word, translation, sentence, sentence_translation FROM words WHERE lesson_id = ?", (lesson_id,)).fetchall()
         db.close()

         self.clear_box(self.saved_box)
         self.add_text(self.saved_box, "Quiz scored \n", "word")
         if not scores:
              self.add_text(self.saved_box, "No finished quiz yet\n", "muted")
         for score, total, taken in scores:
              self.add_text(self.saved_box, f"{taken}: {score} / {total}\n")

         self.add_text(self.saved_box, "\nVocabulary\n")
         for word, meaning, sentance, sentance_meaning in words:
              self.add_text(self.saved_box, f"{word} = {meaning}\n")
              self.add_text(self.saved_box, f"{sentance} ({sentance_meaning})\n\n", "muted")


#setup database
    def setup_database(self):
         db = sqlite3.connect(DB_FILE)
         db.execute("""CREATE TABLE IF NOT EXISTS lessons (
         id INTEGER PRIMARY KEY AUTOINCREMENT,
         language TEXT, topic TEXT, created TEXT)""")

         columns = [row[1] for row in db.execute("PRAGMA table_info(lessons)")]
         if "difficulty" not in columns:
              db.execute("ALTER TABLE lessons ADD COLUMN difficulty TEXT DEFAULT 'Easy'")
         db.execute("""CREATE TABLE IF NOT EXISTS words (
                        lesson_id INTEGER, word TEXT, translation TEXT,
                        sentence TEXT, sentence_translation TEXT)""")
         db.execute("""CREATE TABLE IF NOT EXISTS scores (
                        lesson_id INTEGER, score INTEGER, total INTEGER, taken TEXT)""")
         db.commit()
         db.close()


    def save_lesson(self):
         db = sqlite3.connect(DB_FILE)
         cursor = db.execute("INSERT INTO lessons (language, topic, difficulty, created) VALUES (?, ?, ?, datetime('now', 'localtime'))",(self.language, self.topic, self.difficulty))
         lesson_id = cursor.lastrowid
         for word in self.words:
              db.execute("INSERT INTO words VALUES (?, ?, ?, ?, ?)", (lesson_id, *word))
         db.commit()
         db.close()
         return lesson_id

    def save_score(self):
         db = sqlite3.connect(DB_FILE)
         db.execute("INSERT INTO scores VALUES (?, ?, ?, datetime('now', 'localtime'))",(self.session_id, self.correct, len(self.questions)))
         db.commit()
         db.close()

#ask gemini stuff

    def ask_gemini_json(self, prompt):
         client = genai.Client(api_key=API_KEY)
         response = client.models.generate_content(
              model = "gemini-3.5-flash-lite",
              contents=prompt,
              config={"response_mime_type": "application/json"}
         )
         text = response.text.replace("```json", "").replace("```", "").strip()
         return json.loads(text)


    def get_quiz(self, words):
         word_list = [{"word": w[0], "translation": w[1], "sentance": w[2]} for w in words]
         #made with claude
         prompt = (
            f"Make a multiple choice quiz using only these {self.language} vocabulary words: "
            f"{json.dumps(word_list, ensure_ascii=False)} "
            f"The learner is at {self.difficulty} level, so match that difficulty. "
            "Write 8 questions. 4 ask for the correct English translation of a word. "
            "4 are complete-the-sentence questions: write a sentence in "
            f"{self.language} with the missing word shown as _____, put its English meaning in "
            f"parentheses after it, and make the choices {self.language} words. "
            "Return only a JSON array of objects with the keys "
            '"question" (text that includes the instruction), "choices" (4 different strings, '
            'only one correct) and "answer" (copied exactly from choices).'  
         )

         try:
              questions = []
              for item in self.ask_gemini_json(prompt):
                   question = str(item["question"]).strip()
                   choices = [str(c).strip() for c in item["choices"]]
                   answer = str(item["answer"]).strip()

                   if question and len(set(choices)) == 4 and len(choices) == 4 and answer in choices:
                        questions.append({"question": question, "choices": choices, "answer": answer})
              return questions if len(questions) >= 5 else None
         except Exception as error:
              print("ruh roh questions went wrong for a reason... here you go: ", error)
              return None


    def get_words(self, language, topic, difficulty):
        #prompt was generated using claude
        prompt = (
            f"Give me 10 {difficulty} vocabulary words in {language} about the topic: {topic}. "
            f"{Deficulty_hints[difficulty]} "
            "Return only a JSON array of exactly 10 objects. Each object has four keys: "
            '"word" (the word in that language), "translation" (its English meaning), '
            '"sentence" (a sentence in that language using the word) and '
            '"sentence_translation" (the English translation of that sentence).'
        )

        try:
            words = []
            for item in self.ask_gemini_json(prompt):
                 row = tuple(str(item[key]).strip() for key in ("word", "translation", "sentence","sentence_translation"))
                 if all(row):
                      words.append(row)
            return words[:10] if len(words) >= 10 else None
        except Exception as error:
             print("errrroooorrrr ruh roh.. here it is -> ", error)
             return None



if __name__ == "__main__":

    main_window = Window()