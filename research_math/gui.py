"""Standalone Python desktop research menu; no live feed or broker."""
import tkinter as tk
from tkinter import ttk,messagebox
import json
from .run import EXPERIMENTS,serialize

def main():
    root=tk.Tk(); root.title("NORTHSTAR | Mathematical Finance Research"); root.geometry("1000x680")
    root.configure(bg="#101c2c")
    tk.Label(root,text="NORTHSTAR  /  RESEARCH PAPERS",font=("Helvetica",23,"bold"),bg="#101c2c",fg="white").pack(pady=(18,4))
    tk.Label(root,text="Synthetic experiments • No live trading",bg="#101c2c",fg="#90d5d0").pack()
    frame=ttk.Frame(root,padding=16); frame.pack(fill="both",expand=True)
    name=tk.StringVar(value=next(iter(EXPERIMENTS)))
    ttk.Combobox(frame,textvariable=name,values=list(EXPERIMENTS),state="readonly",width=45).pack(anchor="w")
    result=tk.Text(frame,wrap="word",font=("Courier",12)); result.pack(fill="both",expand=True,pady=10)
    def run():
        try:
            s=json.dumps(EXPERIMENTS[name.get()](),default=serialize,indent=2,allow_nan=False)
            result.delete("1.0","end"); result.insert("end",s)
        except Exception as e: messagebox.showerror("Research error",str(e))
    ttk.Button(frame,text="Run experiment",command=run).pack(anchor="w")
    root.mainloop()
if __name__=="__main__":main()
