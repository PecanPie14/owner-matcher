import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import sys

# --- 1. Core Data Processing Logic ---

def match_and_save_csv(master_file_path, skiptrace_file_path):
    """
    Reads the two CSV files, performs the matching, and saves the three output files.
    """
    try:
        # Load the CSV files
        master_df = pd.read_csv(master_file_path)
        skiptrace_df = pd.read_csv(skiptrace_file_path)

        # --- Define Address Column Names ---
        MASTER_ADDR_COL = "Mailing Address"
        SKIP_ADDR_COL = None 
        
        # Check for the address column in the Master list
        if MASTER_ADDR_COL not in master_df.columns:
            raise ValueError(f"Master list must contain a column named '{MASTER_ADDR_COL}'.")
        
        # Check for the address column in the SkipTrace list
        if "Input Mailing Address" in skiptrace_df.columns:
            SKIP_ADDR_COL = "Input Mailing Address"
        elif "Mailing Address" in skiptrace_df.columns:
            SKIP_ADDR_COL = "Mailing Address"
        else:
             raise ValueError("SkipTrace list must contain a column named 'Input Mailing Address' or 'Mailing Address'.")

        # --- Get the list of unique addresses from each dataframe (cleaned for matching) ---
        
        # Create a cleaned, uppercase version of the address columns for accurate matching
        master_df['Master_Key'] = master_df[MASTER_ADDR_COL].astype(str).str.strip().str.upper()
        skiptrace_df['SkipTrace_Key'] = skiptrace_df[SKIP_ADDR_COL].astype(str).str.strip().str.upper()
        
        master_addresses = set(master_df['Master_Key'])
        skiptrace_addresses = set(skiptrace_df['SkipTrace_Key'])

        # --- 2. Create "Matched" Column in both DataFrames ---
        
        # Determine if a master address key exists in the skiptrace addresses
        master_df["Matched"] = master_df['Master_Key'].apply(
            lambda x: "YES" if x in skiptrace_addresses else "NO"
        )

        # Determine if a skiptrace address key exists in the master addresses
        skiptrace_df["Matched"] = skiptrace_df['SkipTrace_Key'].apply(
            lambda x: "YES" if x in master_addresses else "NO"
        )

        # --- 3. Create the Matched Entries CSV (using merge) ---
        
        # Add original line numbers (index + 2 for 0-index and header row)
        master_df['Master List Line'] = master_df.index + 2 
        skiptrace_df['SkipTrace List Line'] = skiptrace_df.index + 2 

        # Perform an inner merge to join rows that share a cleaned address key
        merged_df = pd.merge(
            master_df[[MASTER_ADDR_COL, 'Master List Line', 'Master_Key']],
            skiptrace_df[[SKIP_ADDR_COL, 'SkipTrace List Line', 'SkipTrace_Key']],
            left_on='Master_Key',
            right_on='SkipTrace_Key',
            how='inner'
        )

        # Final matched output dataframe with three required columns
        matched_output_df = merged_df[[MASTER_ADDR_COL, 'Master List Line', 'SkipTrace List Line']].drop_duplicates()
        matched_output_df.rename(columns={MASTER_ADDR_COL: "Mailing Address"}, inplace=True)
        
        # --- Save the Output Files ---
        
        OUTPUT_DIR = "output"
        # Create the output directory if it doesn't exist
        os.makedirs(OUTPUT_DIR, exist_ok=True) 

        # Clean up temporary columns before saving the primary outputs
        master_df.drop(columns=['Master_Key'], errors='ignore', inplace=True)
        skiptrace_df.drop(columns=['SkipTrace_Key'], errors='ignore', inplace=True)
        
        # Remove line number column from primary outputs
        master_df.drop(columns=['Master List Line'], errors='ignore', inplace=True)
        skiptrace_df.drop(columns=['SkipTrace List Line'], errors='ignore', inplace=True)
        
        # Save all three files inside the output directory
        master_df.to_csv(os.path.join(OUTPUT_DIR, "master_list_output.csv"), index=False)
        skiptrace_df.to_csv(os.path.join(OUTPUT_DIR, "skiptrace_list_output.csv"), index=False)
        matched_output_df.to_csv(os.path.join(OUTPUT_DIR, "matched_records.csv"), index=False)

        return True

    except ValueError as e:
        messagebox.showerror("Error", str(e))
        return False
    except Exception as e:
        # Print the error to console for easier debugging
        print(f"An unexpected error occurred: {e}")
        messagebox.showerror("An Unexpected Error Occurred", "The files could not be processed. Check the console for details.")
        return False

# --- 2. GUI Setup with Tkinter ---

class CSVMatcherApp:
    def __init__(self, master):
        self.master = master
        master.title("CSV Address Matcher 📄")
        master.geometry("500x350")
        master.config(padx=20, pady=20)

        self.master_path = tk.StringVar()
        self.skiptrace_path = tk.StringVar()

        # Title
        tk.Label(master, text="Address List Matcher", font=('Helvetica', 16, 'bold'), fg='#1E88E5').pack(pady=(0, 20))
        tk.Label(master, text="Select your two CSV files below.", font=('Helvetica', 10)).pack(pady=(0, 10))

        # --- Master List Selection ---
        
        tk.Label(master, text="1. Master List CSV (Column: 'Mailing Address'):", font=('Helvetica', 10, 'bold')).pack(anchor='w', pady=(10, 0))
        
        master_frame = tk.Frame(master)
        master_frame.pack(fill='x', pady=5)
        # Entry box to display selected file path
        tk.Entry(master_frame, textvariable=self.master_path, width=40, relief=tk.GROOVE).pack(side='left', fill='x', expand=True, padx=(0, 5))
        # THE BROWSE BUTTON (Fixed display by removing custom colors)
        tk.Button(master_frame, text="Browse", command=lambda: self.select_file(self.master_path), 
                  relief=tk.RAISED).pack(side='right')

        # --- SkipTrace List Selection ---
        
        tk.Label(master, text="2. SkipTrace List CSV (Column: 'Input Mailing Address' or 'Mailing Address'):", font=('Helvetica', 10, 'bold')).pack(anchor='w', pady=(15, 0))

        skiptrace_frame = tk.Frame(master)
        skiptrace_frame.pack(fill='x', pady=5)
        # Entry box to display selected file path
        tk.Entry(skiptrace_frame, textvariable=self.skiptrace_path, width=40, relief=tk.GROOVE).pack(side='left', fill='x', expand=True, padx=(0, 5))
        # THE BROWSE BUTTON (Fixed display by removing custom colors)
        tk.Button(skiptrace_frame, text="Browse", command=lambda: self.select_file(self.skiptrace_path), 
                  relief=tk.RAISED).pack(side='right')
        
        # --- Run Button ---
        
        # FIX APPLIED: Removed custom bg/fg colors (was bg='#4CAF50', fg='white') to ensure text renders immediately on macOS.
        tk.Button(master, text="🚀 Run Matcher and Save Files", command=self.run_matcher, 
                  font=('Helvetica', 12, 'bold'), 
                  relief=tk.RAISED, padx=10, pady=5).pack(pady=30, fill='x')

    def select_file(self, path_var):
        """Opens a file dialog (Finder) and sets the selected path."""
        # This is the function that opens the macOS Finder window
        filepath = filedialog.askopenfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if filepath:
            path_var.set(filepath)

    def run_matcher(self):
        """Validates paths and calls the matching function."""
        master_path = self.master_path.get()
        skiptrace_path = self.skiptrace_path.get()

        if not master_path or not skiptrace_path:
            messagebox.showerror("Error", "Please select both the Master List and the SkipTrace List CSV files by clicking 'Browse'.")
            return

        # Call the core logic
        if match_and_save_csv(master_path, skiptrace_path):
            messagebox.showinfo(
                "Success!", 
                "Matching complete! \n\nOutput files saved in the new 'output' directory:\n"
                "1. output/master_list_output.csv\n"
                "2. output/skiptrace_list_output.csv\n"
                "3. output/matched_records.csv"
            )

# --- 3. Main Execution ---

if __name__ == "__main__":
    root = tk.Tk()
    # If on macOS, make the window appear over other apps
    if sys.platform == "darwin":
        # Force the Tk app to be the frontmost application
        root.lift()
        root.attributes('-topmost', True)
        root.after_idle(root.attributes, '-topmost', False)
        
    app = CSVMatcherApp(root)
    root.mainloop()