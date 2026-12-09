# Smart BMI Health Tracker

A desktop application built with Python and Tkinter that calculates Body Mass Index (BMI), saves the results to a database and shows how a person's BMI changes over time.

## Features
- Calculates BMI from weight (kg) and height (m) using weight / height²
- Shows the BMI category with a colour: Underweight, Normal, Overweight or Obese
- Input validation with clear error messages for empty names, invalid numbers and values of zero or below
- Saves each record (name, weight, height, BMI, category, date and time) in a SQLite database
- BMI history table with a record count, and a delete option with a confirmation prompt
- BMI trend chart for any user, drawn with Matplotlib with the category boundaries marked at 18.5, 25 and 30

## BMI categories
| Category    | BMI          |
|-------------|--------------|
| Underweight | below 18.5   |
| Normal      | 18.5 – 24.9  |
| Overweight  | 25.0 – 29.9  |
| Obese       | 30.0 and above |

## Tech stack
Python, Tkinter, SQLite, Matplotlib

## How to run
1. Install Python 3 (Tkinter and SQLite come with it)
2. Install Matplotlib: `pip install matplotlib`
3. Run the app: `python bmi_calculator.py`
4. Enter a name, weight in kg and height in metres (for example 1.65), then click **Calculate BMI**
5. Click **Save Record** to store the result, and **View BMI Trend** to see the chart for that name

The database file `bmi_database.db` is created automatically the first time you run the app.
