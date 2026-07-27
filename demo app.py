import tkinter as tk
from tkinter import messagebox
import datetime
import sqlite3

# ---------------- Database Connection ----------------
def connect_db():
    return sqlite3.connect("voting_system.db")

# ---------------- Dummy Fingerprint Functions ----------------
def capture_fingerprint():
    # Replace with actual fingerprint capture logic
    return "fingerprint123"

def verify_fingerprint():
    # Replace with actual fingerprint verification logic
    return "fingerprint123"

# ---------------- Voter Enrollment ----------------
def enroll_voter_window(root):
    win = tk.Toplevel(root)
    win.title("Enroll Voter")
    win.geometry("400x400")

    tk.Label(win, text="VOTER REGISTRATION", font=("Arial",16,"bold")).pack(pady=15)

    tk.Label(win, text="Voter Name").pack()
    name = tk.Entry(win)
    name.pack()

    tk.Label(win, text="Age").pack()
    age = tk.Entry(win)
    age.pack()

    def register():
        fingerprint_id = capture_fingerprint()
        if fingerprint_id is None:
            return

        try:
            age_val = int(age.get())
        except ValueError:
            messagebox.showerror("Error", "Age must be a number")
            return

        conn = connect_db()
        cur = conn.cursor()
        try:
            # ✅ Prevent duplicate fingerprint registration
            cur.execute("SELECT * FROM voters WHERE fingerprint_id=?", (fingerprint_id,))
            if cur.fetchone():
                messagebox.showerror("Error", "Fingerprint already registered")
                return

            cur.execute("""
                INSERT INTO voters (fingerprint_id, voter_name, age, has_voted)
                VALUES(?,?,?,0)
            """, (fingerprint_id, name.get(), age_val))
            conn.commit()
            messagebox.showinfo("Success", "Voter Registered")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    tk.Button(win, text="Capture Fingerprint", width=25, height=2, command=register).pack(pady=30)

# ---------------- Voting Panel ----------------
def open_voting_window(root):
    win = tk.Toplevel(root)
    win.title("Voting Panel")
    win.geometry("500x500")

    voter_id = {"id": None}

    tk.Label(win, text="VOTING SYSTEM", font=("Arial",18,"bold")).pack(pady=20)
    status = tk.Label(win, text="Scan Fingerprint")
    status.pack(pady=10)

    def login_voter():
        fid = verify_fingerprint()
        if fid is None:
            return

        conn = connect_db()
        cur = conn.cursor()

        # ✅ Check election status
        cur.execute("SELECT election_status FROM settings WHERE id=1")
        election_status = cur.fetchone()[0]
        if election_status != "OPEN":
            messagebox.showerror("Election Closed", "Voting is not allowed right now")
            conn.close()
            return

        cur.execute("SELECT voter_name, has_voted FROM voters WHERE fingerprint_id=?", (fid,))
        voter = cur.fetchone()
        conn.close()

        if voter is None:
            messagebox.showerror("Error", "Voter not registered")
            return
        if voter[1] == 1:
            messagebox.showwarning("Already Voted", "Vote already submitted")
            return

        voter_id["id"] = fid
        status.config(text="Welcome " + voter[0])
        candidate_frame.pack(pady=20)

    tk.Button(win, text="SCAN FINGERPRINT", width=25, height=2, command=login_voter).pack(pady=20)

    candidate_frame = tk.Frame(win)
    tk.Label(candidate_frame, text="Choose Candidate", font=("Arial",14,"bold")).pack()

    def cast_vote(candidate):
        if voter_id["id"] is None:
            return
        conn = connect_db()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO votes (fingerprint_id, candidate, vote_time)
                VALUES(?,?,?)
            """, (voter_id["id"], candidate, str(datetime.datetime.now())))
            cur.execute("UPDATE voters SET has_voted=1 WHERE fingerprint_id=?", (voter_id["id"],))
            conn.commit()
            messagebox.showinfo("Success", "Vote Cast Successfully")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    # Example candidate buttons
    tk.Button(candidate_frame, text="Candidate A", width=20, command=lambda: cast_vote("Candidate A")).pack(pady=5)
    tk.Button(candidate_frame, text="Candidate B", width=20, command=lambda: cast_vote("Candidate B")).pack(pady=5)

# ---------------- Main Application ----------------
def main_app():
    root = tk.Tk()
    root.title("Fingerprint Voting System")
    root.geometry("600x400")

    tk.Label(root, text="WELCOME TO VOTING SYSTEM", font=("Arial",20,"bold")).pack(pady=40)

    tk.Button(root, text="Enroll Voter", width=25, height=2, command=lambda: enroll_voter_window(root)).pack(pady=20)
    tk.Button(root, text="Open Voting Panel", width=25, height=2, command=lambda: open_voting_window(root)).pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    main_app()
