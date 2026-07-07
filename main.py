# main.py
import pandas as pd
import time
import csv

from job_processing import get_jobs
from llm_agent import call_llm


get_jobs()  # create a dataset with raw job data

df = pd.read_csv("job_data.csv")

formated_df = "formated_df.csv"

with open(formated_df, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow(["Title Job", "Level", "Location", "Salary", "Work Hours", "Pros", "Cons", "Link"])

    for count, (index, row) in enumerate(df.iterrows()):
        descr = row["Raw Description"]
        link = row["Link"]

        data = call_llm(descr)

        title = data.get("title")
        level = data.get("level")
        location = data.get("location")
        salary = data.get("salary")
        hours = data.get("work_hours")
        pros = data.get("pros")
        cons = data.get("cons")

        writer.writerow([title, level, location, salary, hours, pros, cons, link])

        print(f"Оброблено через LLM: {title}")
        time.sleep(1)

        if count > 0 and count % 14 == 0:
            print("Reached the limit. Waiting for 60 seconds...")
            time.sleep(60)
