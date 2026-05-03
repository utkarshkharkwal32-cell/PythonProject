import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from pymongo import MongoClient
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

client=MongoClient("mongodb://localhost:27017/")
db=client["taskmatrix_db"]
collection=db["tasks"]

def calculate_urgency(deadline):
    today=datetime.now()
    deadline_date=datetime.strptime(deadline,"%d/%m/%Y")
    days_left=(deadline_date-today).days

    if days_left<=3:
        return "High"
    else:
        return "Low"

def assign_quadrant(importance,urgency):
    if importance>=3 and urgency=="High":
        return "Q1"
    elif importance>=3 and urgency=="Low":
        return "Q2"
    elif importance<3 and urgency=="High":
        return "Q3"
    else:
        return "Q4"

def add_task():
    task=task_entry.get()
    deadline=deadline_entry.get()
    importance=importance_entry.get()

    if not task or not deadline or not importance:
        messagebox.showerror("Error","All fields required!")
        return

    try:
        importance=int(importance)
        if importance<1 or importance>5:
            messagebox.showerror("Error","Importance must be 1-5")
            return

        try:
            datetime.strptime(deadline,"%d/%m/%Y")
        except ValueError:
            messagebox.showerror("Error","Use DD/MM/YYYY format!")
            return

        urgency=calculate_urgency(deadline)
        quadrant=assign_quadrant(importance,urgency)

        collection.insert_one({
            "task":task,
            "deadline":deadline,
            "importance":importance,
            "urgency":urgency,
            "quadrant":quadrant
        })

        messagebox.showinfo("Success","Task added to "+quadrant)
        display_tasks()

    except Exception as e:
        messagebox.showerror("Error",str(e))

def delete_task():
    task=task_entry.get()
    deadline=deadline_entry.get()

    if not task or not deadline:
        messagebox.showerror("Error","Enter task and deadline to delete!")
        return

    result=collection.delete_one({
        "task":task,
        "deadline":deadline
    })

    if result.deleted_count==0:
        messagebox.showinfo("Info","Task not found")
    else:
        messagebox.showinfo("Success","Task deleted")
        display_tasks()

def display_tasks():
    q1_box.delete("1.0",tk.END)
    q2_box.delete("1.0",tk.END)
    q3_box.delete("1.0",tk.END)
    q4_box.delete("1.0",tk.END)

    data=list(collection.find({},{"_id":0}))
    if not data:
        return

    df=pd.DataFrame(data)

    for _,row in df.iterrows():
        text=row["task"]+" (Due: "+row["deadline"]+")\n"

        if row["quadrant"]=="Q1":
            q1_box.insert(tk.END,text)
        elif row["quadrant"]=="Q2":
            q2_box.insert(tk.END,text)
        elif row["quadrant"]=="Q3":
            q3_box.insert(tk.END,text)
        else:
            q4_box.insert(tk.END,text)

def show_chart():
    data=list(collection.find({},{"_id":0}))
    if not data:
        messagebox.showerror("Error","No tasks available")
        return

    df=pd.DataFrame(data)
    counts=df["quadrant"].value_counts()

    # NumPy usage (percentage calculation)
    values=np.array(counts)
    total=np.sum(values)
    percentages=(values/total)*100

    labels=counts.index

    plt.figure()
    plt.bar(labels,values)

    # Show percentages on bars
    for i,val in enumerate(values):
        plt.text(i,val,str(round(percentages[i],2))+"%",ha='center')

    plt.title("Task Distribution by Quadrant")
    plt.xlabel("Quadrants")
    plt.ylabel("Number of Tasks")
    plt.show()

root=tk.Tk()
root.title("TaskMatrix")

tk.Label(root,text="Task").grid(row=0,column=0)
task_entry=tk.Entry(root)
task_entry.grid(row=0,column=1)

tk.Label(root,text="Deadline (DD/MM/YYYY)").grid(row=1,column=0)
deadline_entry=tk.Entry(root)
deadline_entry.grid(row=1,column=1)

tk.Label(root,text="Importance (1-5)").grid(row=2,column=0)
importance_entry=tk.Entry(root)
importance_entry.grid(row=2,column=1)

tk.Button(root,text="Add Task",command=add_task).grid(row=3,column=0)
tk.Button(root,text="Delete Task",command=delete_task).grid(row=3,column=1)

tk.Label(root,text="Q1: Urgent & Important").grid(row=4,column=0)
tk.Label(root,text="Q2: Important, Not Urgent").grid(row=4,column=1)
tk.Label(root,text="Q3: Urgent, Not Important").grid(row=6,column=0)
tk.Label(root,text="Q4: Not Urgent, Not Important").grid(row=6,column=1)

q1_box=tk.Text(root,height=10,width=30)
q1_box.grid(row=5,column=0)

q2_box=tk.Text(root,height=10,width=30)
q2_box.grid(row=5,column=1)

q3_box=tk.Text(root,height=10,width=30)
q3_box.grid(row=7,column=0)

q4_box=tk.Text(root,height=10,width=30)
q4_box.grid(row=7,column=1)

tk.Button(root,text="Refresh",command=display_tasks).grid(row=8,column=0,columnspan=2)
tk.Button(root,text="Show Chart",command=show_chart).grid(row=9,column=0,columnspan=2)

root.mainloop()