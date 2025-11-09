import pandas as pd
import sys
import os

# --- Core Data Processing Logic (Same as before) ---

def match_and_save_csv(master_file_path, skiptrace_file_path):
    """
    Reads the two CSV files, performs the matching, and saves the three output files.
    """
    try:
        # Check if files exist
        if not os.path.exists(master_file_path) or not os.path.exists(skiptrace_file_path):
            print("Error: One or both files not found.")
            return False

        # Load the CSV files
        master_df = pd.read_csv(master_file_path)
        skiptrace_df = pd.read_csv(skiptrace_file_path)

        # --- Define Address Column Names ---
        MASTER_ADDR_COL = "Mailing Address"
        SKIP_ADDR_COL = None 
        
        # Check for the address column in the SkipTrace list
        if "Input Mailing Address" in skiptrace_df.columns:
            SKIP_ADDR_COL = "Input Mailing Address"
        elif "Mailing Address" in skiptrace_df.columns:
            SKIP_ADDR_COL = "Mailing Address"
        else:
             raise ValueError("SkipTrace list must contain a column named 'Input Mailing Address' or 'Mailing Address'.")

        # --- Get the list of unique addresses from each dataframe ---
        master_addresses = set(master_df[MASTER_ADDR_COL].astype(str).str.strip().str.upper())
        skiptrace_addresses = set(skiptrace_df[SKIP_ADDR_COL].astype(str).str.strip().str.upper())

        # --- 2. Create "Matched" Column in both DataFrames ---
        master_df["Matched"] = master_df[MASTER_ADDR_COL].astype(str).str.strip().str.upper().apply(
            lambda x: "YES" if x in skiptrace_addresses else "NO"
        )

        skiptrace_df["Matched"] = skiptrace_df[SKIP_ADDR_COL].astype(str).str.strip().str.upper().apply(
            lambda x: "YES" if x in master_addresses else "NO"
        )

        # --- 3. Create the Matched Entries CSV (using merge) ---
        
        # Add line numbers and a clean key column for merging
        master_df['Master_Key'] = master_df[MASTER_ADDR_COL].astype(str).str.strip().str.upper()
        master_df['Master List Line'] = master_df.index + 2 
        
        skiptrace_df['SkipTrace_Key'] = skiptrace_df[SKIP_ADDR_COL].astype(str).str.strip().str.upper()
        skiptrace_df['SkipTrace List Line'] = skiptrace_df.index + 2 

        # Perform an inner merge to get only the matched rows
        merged_df = pd.merge(
            master_df[[MASTER_ADDR_COL, 'Master List Line', 'Master_Key']],
            skiptrace_df[[SKIP_ADDR_COL, 'SkipTrace List Line', 'SkipTrace_Key']],
            left_on='Master_Key',
            right_on='SkipTrace_Key',
            how='inner'
        )

        # Final matched output dataframe
        matched_output_df = merged_df[[MASTER_ADDR_COL, 'Master List Line', 'SkipTrace List Line']].drop_duplicates()
        matched_output_df.rename(columns={MASTER_ADDR_COL: "Mailing Address"}, inplace=True)
        
        # --- Save the Output Files ---
        
        master_df.drop(columns=['Master_Key', 'Master List Line'], errors='ignore', inplace=True)
        skiptrace_df.drop(columns=['SkipTrace_Key', 'SkipTrace List Line'], errors='ignore', inplace=True)
        
        master_df.to_csv("master_list_output.csv", index=False)
        skiptrace_df.to_csv("skiptrace_list_output.csv", index=False)
        matched_output_df.to_csv("matched_records.csv", index=False)

        print("\n✅ Success! Matching complete.")
        print("Output files saved in the current directory:")
        print(" - master_list_output.csv")
        print(" - skiptrace_list_output.csv")
        print(" - matched_records.csv")
        return True

    except ValueError as e:
        print(f"\n❌ Error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        return False

# --- Command-Line Execution ---

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("\nUsage: python cli_matcher.py <master_file.csv> <skiptrace_file.csv>")
        print("Example: python cli_matcher.py /Users/me/master.csv /Users/me/skip.csv")
    else:
        master_path = sys.argv[1]
        skiptrace_path = sys.argv[2]
        match_and_save_csv(master_path, skiptrace_path)