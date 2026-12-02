from tkinter import *
from google import genai
from importlib.metadata import version
from getpass import getpass
import os

# ---------- Theme ----------
BG = "#1E1E2E"
SURFACE = "#2A2A3C"
SURFACE_HOVER = "#34344A"
ACCENT = "#4FD1C5"
ACCENT_HOVER = "#3BB5AA"
TEXT = "#E6E6F0"
MUTED = "#8B8BA3"

FONT_BODY = ("Segoe UI", 12)
FONT_BOLD = ("Segoe UI", 11, "bold")

class Window():

    def __init__(self):
        self.window = Tk()
        self.window.configure(bg=BG)

        self.window.title("Vocabulary Quest")
        self.my_label = Label(self.window, text="Enter language: ", bg=BG, fg=MUTED,
        font=FONT_BODY).grid(row=1, column=0, sticky=W, padx=20, pady=(20, 4))

        self.text_entry = Entry(self.window, width=20, bg=SURFACE, fg=TEXT,insertbackground=TEXT, relief=FLAT, font=FONT_BODY,highlightthickness=2, highlightbackground=SURFACE_HOVER,highlightcolor=ACCENT)
        self.text_entry.grid(row=2, column=0, sticky=W, padx=20, pady=4, ipady=6)

        self.submit_button = Button(self.window, text="SUBMIT", width=8, command=self.handle_click,bg=ACCENT, fg=BG, activebackground=ACCENT_HOVER,activeforeground=BG, relief=FLAT, bd=0, cursor="hand2",font=FONT_BOLD)
        self.submit_button.grid(row=3, column=0, sticky=W, padx=20, pady=10, ipady=4)
        self.submit_button.bind("<Enter>", lambda e: self.submit_button.config(bg=ACCENT_HOVER))
        self.submit_button.bind("<Leave>", lambda e: self.submit_button.config(bg=ACCENT))

        self.output = Text(self.window, width=75, height=7, wrap=WORD, bg=SURFACE, fg=TEXT,insertbackground=TEXT, relief=FLAT, font=FONT_BODY,padx=14, pady=12, highlightthickness=0)
        self.output.grid(row=7, column=0, columnspan=2, sticky=W, padx=20, pady=(10, 20))
        self.window.mainloop()

    def handle_click(self):
        self.output.delete("1.0","end")


        print("Gemini library:", version("google-genai"))
        print("Google Auth:", version("google-auth"))

        key = "AQ.Ab8RN6LzHvqELNLjP3c0xhDjdZoCwAfTh7u8CV4Q86s2MuafRQ"
        client = genai.Client(api_key=key)
        print("Connection successful!")

        response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"tell me some really short history about this language: {self.text_entry.get()}. make it about one sentance"
        )
        self.output.insert(END, f"""You entered: {self.text_entry.get()}
 
{response.text} 
""")

if __name__ == "__main__":

    main_window = Window()
