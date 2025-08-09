import customtkinter as ctk
import tkinter.messagebox as mbox
import sqlite3
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

# Optional: Use an icon image if you have one (put 'icon.png' in same folder)
try:
    from PIL import Image
    ICON_PATH = "icon.png"
    HAS_ICON = True
except ImportError:
    HAS_ICON = False

ctk.set_appearance_mode("Dark")      # Modes: "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue", "green"

# --- DB Setup ---
conn = sqlite3.connect("expenses_modern.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    date TEXT NOT NULL
)
""")
conn.commit()

# --- App Class ---
class ExpenseTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Expense Tracker - Modern Design")
        self.geometry("900x600")
        #if HAS_ICON:
            #self.iconbitmap(ICON_PATH)
        
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=150, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="EXPENSE TRACKER", font=("Segoe UI", 18, "bold"))
        self.logo_label.pack(pady=(30, 10))
        
        # Sidebar Buttons
        self.add_btn = ctk.CTkButton(self.sidebar, text="Add Expense", command=self.show_add_expense, width=120)
        self.view_btn = ctk.CTkButton(self.sidebar, text="View Expenses", command=self.show_expense_table, width=120)
        self.chart_btn = ctk.CTkButton(self.sidebar, text="Charts", command=self.show_charts, width=120)
        self.export_btn = ctk.CTkButton(self.sidebar, text="Export Excel", command=self.export_excel, width=120)
        
        for btn in [self.add_btn, self.view_btn, self.chart_btn, self.export_btn]:
            btn.pack(pady=(8, 2))
        
        self.theme_switch = ctk.CTkSwitch(self.sidebar, text="Dark Mode", command=self.toggle_theme)
        self.theme_switch.select()
        self.theme_switch.pack(pady=30)
        
        # Main Area
        self.container = ctk.CTkFrame(self, corner_radius=20)
        self.container.pack(side="left", fill="both", expand=True, padx=(10, 20), pady=(10, 20))
        
        self.show_add_expense()
    
    # --- Theme ---
    def toggle_theme(self):
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")
    
    # --- Add Expense ---
    def show_add_expense(self):
        self.clear_container()
        frame = ctk.CTkFrame(self.container, corner_radius=15)
        frame.pack(expand=True)
        
        ctk.CTkLabel(frame, text="Add New Expense", font=("Segoe UI", 20, "bold")).grid(row=0, column=0, columnspan=2, pady=(10, 25), sticky="w")

        self.category_entry = ctk.CTkEntry(frame, placeholder_text="Category (e.g. Food, Bills)", width=220, font=("Segoe UI", 14))
        self.category_entry.grid(row=1, column=0, pady=10, padx=15)
        
        self.amount_entry = ctk.CTkEntry(frame, placeholder_text="Amount (₹)", width=150, font=("Segoe UI", 14))
        self.amount_entry.grid(row=1, column=1, pady=10, padx=15)
        
        self.date_entry = ctk.CTkEntry(frame, placeholder_text="Date (YYYY-MM-DD)", width=170, font=("Segoe UI", 14))
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=2, column=0, pady=10, padx=15)
        
        self.add_expense_btn = ctk.CTkButton(frame, text="+ Add Expense", command=self.add_expense, width=130)
        self.add_expense_btn.grid(row=2, column=1, pady=10, padx=15)
    
    def add_expense(self):
        category = self.category_entry.get().strip()
        amount = self.amount_entry.get().strip()
        date = self.date_entry.get().strip()
        if not category or not amount or not date:
            mbox.showwarning("Input Error", "Please fill all fields.")
            return
        try:
            amount = float(amount)
        except ValueError:
            mbox.showwarning("Input Error", "Amount must be number.")
            return
        cur.execute("INSERT INTO expenses (category, amount, date) VALUES (?, ?, ?)", (category, amount, date))
        conn.commit()
        mbox.showinfo("Success", "Expense added!")
        self.category_entry.delete(0,"end")
        self.amount_entry.delete(0,"end")
        self.date_entry.delete(0,"end")
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
    
    # --- View Table ---
    def show_expense_table(self):
        self.clear_container()
        frame = ctk.CTkFrame(self.container, corner_radius=15)
        frame.pack(fill="both", expand=True)
        
        # Header
        ctk.CTkLabel(frame, text="Your Expenses", font=("Segoe UI", 20, "bold")).pack(pady=(10, 5), anchor="w")
        
        # Filter Panel
        filter_frame = ctk.CTkFrame(frame, fg_color="transparent")
        filter_frame.pack(fill="x", pady=4)
        self.filter_category = ctk.CTkEntry(filter_frame, placeholder_text="Category")
        self.filter_category.pack(side="left", padx=5)
        self.filter_month = ctk.CTkEntry(filter_frame, placeholder_text="Month (MM)")
        self.filter_month.pack(side="left", padx=5)
        ctk.CTkButton(filter_frame, text="Filter", command=self.filter_table, width=70).pack(side="left", padx=7)
        ctk.CTkButton(filter_frame, text="Clear", command=self.show_expense_table, width=70).pack(side="left", padx=4)
        
        # Table Heading
        col_names = ["ID", "Category", "Amount", "Date"]
        self.table = ctk.CTkScrollableFrame(frame, orientation="vertical", width=650, height=350, corner_radius=12)
        self.table.pack(pady=8, padx=10)
        
        self.row_widgets = []
        
        # Table
        cur.execute("SELECT * FROM expenses ORDER BY date DESC")
        records = cur.fetchall()
        self.render_table(records)

        # Info Bar: Monthly Total
        selected_month = datetime.now().strftime("%m")
        monthly_total = sum(r[2] for r in records if r[3][5:7] == selected_month)
        self.total_label = ctk.CTkLabel(frame, text=f"Monthly Total: ₹ {monthly_total:.2f}", font=("Segoe UI",14,"bold"))
        self.total_label.pack(pady=8, anchor="e")
    
    def render_table(self, records):
        for w in self.row_widgets:
            w.destroy()
        self.row_widgets.clear()
        # Headers
        header = ctk.CTkFrame(self.table, fg_color="#222", corner_radius=0)
        header.grid(row=0, column=0, sticky="we")
        for ci, t in enumerate(["ID", "Category", "Amount", "Date", "Edit", "Delete"]):
            l = ctk.CTkLabel(header, text=t, font=("Segoe UI", 14, "bold"), width=90)
            l.grid(row=0, column=ci, padx=5, pady=6)
        self.row_widgets.append(header)
        # Data Rows
        for i, row in enumerate(records):
            data_row = ctk.CTkFrame(self.table, fg_color="#333", corner_radius=0)
            data_row.grid(row=i+1, column=0, sticky="we")
            for ci, cell in enumerate(row[:-1]): # ID, Cat, Amt
                l = ctk.CTkLabel(data_row, text=str(cell), font=("Segoe UI", 13), width=90)
                l.grid(row=0, column=ci, padx=5, pady=3)
            l = ctk.CTkLabel(data_row, text=row[3], font=("Segoe UI", 13), width=90)
            l.grid(row=0, column=3, padx=5, pady=3)
            # Edit, Delete buttons
            ctk.CTkButton(data_row, text="✏️", width=35, fg_color="#285bfc", command=lambda rid=row[0]: self.edit_row(rid)).grid(row=0, column=4, padx=4)
            ctk.CTkButton(data_row, text="🗑", width=35, fg_color="#b82430", command=lambda rid=row[0]: self.delete_row(rid)).grid(row=0, column=5, padx=4)
            self.row_widgets.append(data_row)
    
    def filter_table(self):
        filter_cat = self.filter_category.get().strip()
        filter_month = self.filter_month.get().strip()
        query = "SELECT * FROM expenses WHERE 1"
        params = []
        if filter_cat:
            query += " AND category LIKE ?"
            params.append("%" + filter_cat + "%")
        if filter_month and filter_month.isdigit():
            query += " AND strftime('%m', date) = ?"
            params.append(filter_month.zfill(2))
        query += " ORDER BY date DESC"
        cur.execute(query, tuple(params))
        filtered = cur.fetchall()
        self.render_table(filtered)
        # Update monthly total info
        self.total_label.configure(text=f"Filtered Count: {len(filtered)}")
    
    def delete_row(self, rid):
        if mbox.askyesno("Delete", "Delete this expense?"):
            cur.execute("DELETE FROM expenses WHERE id=?", (rid,))
            conn.commit()
            self.show_expense_table()
    
    def edit_row(self, rid):
        # Fetch the expense data
        cur.execute("SELECT category, amount, date FROM expenses WHERE id=?", (rid,))
        rec = cur.fetchone()
        # Pop modal to edit
        edit_win = ctk.CTkToplevel(self)
        edit_win.title("Edit Expense")
        edit_win.geometry("400x220")
        ctk.CTkLabel(edit_win, text="Edit Expense", font=("Segoe UI", 17,"bold")).pack(pady=16)
        e_category = ctk.CTkEntry(edit_win, placeholder_text="Category", font=("Segoe UI", 14))
        e_category.insert(0, rec[0])
        e_category.pack(pady=5)
        e_amount = ctk.CTkEntry(edit_win, placeholder_text="Amount", font=("Segoe UI", 14))
        e_amount.insert(0, rec[1])
        e_amount.pack(pady=5)
        e_date = ctk.CTkEntry(edit_win, placeholder_text="Date", font=("Segoe UI", 14))
        e_date.insert(0, rec[2])
        e_date.pack(pady=5)
        def save_edit():
            category = e_category.get().strip()
            amount = e_amount.get().strip()
            date = e_date.get().strip()
            if not category or not amount or not date:
                mbox.showwarning("Error", "Fill all fields.")
                return
            try:
                amount = float(amount)
            except:
                mbox.showwarning("Error", "Amount must be number.")
                return
            cur.execute("UPDATE expenses SET category=?, amount=?, date=? WHERE id=?", (category, amount, date, rid))
            conn.commit()
            mbox.showinfo("Success", "Expense updated!")
            edit_win.destroy()
            self.show_expense_table()
        ctk.CTkButton(edit_win, text="Save", command=save_edit).pack(pady=10)
    
    # --- Charts ---
    def show_charts(self):
        # Query data
        cur.execute("SELECT category, amount, date FROM expenses")
        rows = cur.fetchall()
        if not rows:
            mbox.showinfo("Empty", "No expenses to chart.")
            return
        df = pd.DataFrame(rows, columns=["Category","Amount","Date"])
        df["Date"] = pd.to_datetime(df["Date"])
        category_sum = df.groupby("Category")["Amount"].sum()
        month_sum = df.groupby(df["Date"].dt.strftime("%Y-%m"))["Amount"].sum()
        fig, ax = plt.subplots(1,2,figsize=(12, 5))
        category_sum.plot(kind="pie", autopct="%1.1f%%", ax=ax[0])
        ax[0].set_title("Expenses by Category")
        ax[0].set_ylabel("")
        month_sum.plot(kind="line", marker="o", ax=ax[1], color="#285bfc")
        ax[1].set_title("Monthly Expense Trend")
        ax[1].set_xlabel("Month")
        ax[1].set_ylabel("Total Amount (₹)")
        plt.tight_layout()
        plt.show()
    
    # --- Export Excel ---
    def export_excel(self):
        cur.execute("SELECT * FROM expenses ORDER BY date DESC")
        rows = cur.fetchall()
        if not rows:
            mbox.showinfo("Empty", "No records to export.")
            return
        df = pd.DataFrame(rows, columns=["ID","Category","Amount","Date"])
        filename = f"expense_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(filename, index=False)
        mbox.showinfo("Exported", f"Exported to {filename}")
    
    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

# --- RUN APP ---
if __name__ == "__main__":
    app = ExpenseTrackerApp()
    app.mainloop()
