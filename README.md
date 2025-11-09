CSV Address Matcher Setup Guide
This guide will help you install the necessary dependencies and run the CSV Address Matcher application, which uses a graphical user interface (GUI) to match addresses between two lists.
1. Prerequisites
You must have Python 3 installed on your system (version 3.7 or newer is recommended).
This application requires two libraries:
pandas: For efficient CSV reading and data manipulation.
tkinter: For the GUI (this is usually bundled with standard Python 3 installations on macOS and Windows).
2. Installation
You can install the required dependency (pandas) using the pip package manager.
Step 2.1: Save the Files
Save the Python code (e.g., csv_matcher_gui.py) and the generated requirements.txt file into the same folder.
Ensure you are using the correct version of the Python script (the one currently displayed in the editor).
Step 2.2: Install Dependencies
Open your Terminal (macOS/Linux) or Command Prompt/PowerShell (Windows).
Navigate to the folder where you saved the files:
cd /path/to/your/project/folder


Install the required libraries listed in requirements.txt:
pip install -r requirements.txt

(Note: If pip doesn't work, try pip3 install -r requirements.txt)
3. Running the Program
From the same terminal window, run the application:
python csv_matcher_gui.py

(Note: If python doesn't work, try python3 csv_matcher_gui.py)
4. Usage Instructions
Select Master List: Click the Browse button next to "1. Master List CSV." This file must contain a column named 'Mailing Address'.
Select SkipTrace List: Click the Browse button next to "2. SkipTrace List CSV." This file must contain a column named 'Input Mailing Address' or 'Mailing Address'.
Run Matcher: Click the "🚀 Run Matcher and Save Files" button.
Check Results: A confirmation message will pop up. All three output CSV files will be saved in a new folder named output in the same directory as the script.
Output Files Generated:
output/master_list_output.csv (Original Master data + "Matched" column)
output/skiptrace_list_output.csv (Original SkipTrace data + "Matched" column)
output/matched_records.csv (Only matched addresses, including line numbers from both original files)
