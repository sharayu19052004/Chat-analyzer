import re

import pandas as pd


def preprocess(data):
   
    pattern = pattern = r'(\d{2}/\d{2}/\d{4},\s\d{1,2}:\d{2}\s(?:am|pm))\s-\s([^:]+):\s(.*?)(?=\n\d{2}/\d{2}/\d{4},|\Z)'

    matches = re.findall(pattern, data, flags=re.DOTALL)

    # Convert to DataFrame
    df = pd.DataFrame(matches, columns=['datetime', 'sender', 'message'])

    # Convert datetime column
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d/%m/%Y, %I:%M %p')


    df['day_name']=df['datetime'].dt.day_name()
    df['only_date']=df['datetime'].dt.date
    df['year']=df['datetime'].dt.year
    df['month']=df['datetime'].dt.month_name()
    df['month']=df['datetime'].dt.month
    df['day']=df['datetime'].dt.day
    df['hour']=df['datetime'].dt.hour
    df['minute']=df['datetime'].dt.minute

   

    return df